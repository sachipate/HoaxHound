from collections import Counter

def extract_assertion(line):
    line=line.strip()
    start=line.find('(')
    end=line.rfind(')')

    if start!=-1 and end>start:
        assertion_type=line[:start].strip()
        arguments=line[start+1:end].strip()

        if assertion_type in {
            "assertTrue",
            "assertFalse",
            "assertEquals",
            "assertNotEquals",
            "assertNull",
            "assertNotNull",
            "assertThrows"
        }:
            return assertion_type, arguments

    return None

def detect_assertion_reversal(added_lines, removed_lines):
    findings = []

    for removed_line in removed_lines:
        removed = extract_assertion(removed_line["content"])

        if removed is None:
            continue

        for added_line in added_lines:
            added = extract_assertion(added_line["content"])

            if added is None:
                continue

            if ({
                removed[0], added[0]} == {"assertTrue", "assertFalse"}
                and removed[1] == added[1]
            ):
                findings.append({
                    "rule": "assertion_reversal",
                    "severity": "high",
                    "old_line": removed_line["line_number"],
                    "new_line": added_line["line_number"],
                    "message": f"{removed[0]} changed to {added[0]}"
                })

    return findings

def extract_method_name(line):
    line = line.strip()

    if "void" not in line:
        return None

    parts = line.split()

    if "void" not in parts:
        return None

    void_index = parts.index("void")

    if void_index + 1 >= len(parts):
        return None

    method_declaration = parts[void_index + 1]

    if "(" not in method_declaration:
        return None

    method_name = method_declaration[:method_declaration.find("(")]

    if not method_name.isidentifier():
        return None

    return method_name

def detect_test_deletion(added_lines, removed_lines):
    findings = []

    removed_methods = []
    added_methods = []

    for line in removed_lines:
        method_name = extract_method_name(line["content"])

        if method_name is not None:
            removed_methods.append({
                "name": method_name,
                "line_number": line["line_number"]
            })

    for line in added_lines:
        method_name = extract_method_name(line["content"])

        if method_name is not None:
            added_methods.append(method_name)

    for removed_method in removed_methods:
        if removed_method["name"] not in added_methods:
            findings.append({
                "rule": "test_deletion",
                "severity": "high",
                "method": removed_method["name"],
                "old_line": removed_method["line_number"],
                "message": "Test method was removed without a replacement"
            })

    return findings

def detect_test_disabling(added_lines, removed_lines):
    findings = []

    for line in added_lines:
        content=line["content"].strip()
        if (
            content == "@Disabled"
            or content.startswith("@Disabled(")
            or content == "@Ignore"
            or content.startswith("@Ignore(")
        ):
             findings.append({
                "rule": "test_disabling",
                "severity": "high",
                "new_line": line["line_number"],
                "message": "Test-disabling annotation added"
            })

    return findings

def detect_assertion_removal(added_lines, removed_lines):
    findings = []
    removed=[]
    added=[]

    for line in removed_lines:
        removed_assertion=extract_assertion(line["content"])
        if removed_assertion is not None:
            removed.append({
                "assertion": removed_assertion,
                "line_number": line["line_number"]
            })

    for line in added_lines:
        added_assertion=extract_assertion(line["content"])
        if added_assertion is not None:
            added.append({
                "assertion": added_assertion,
                "line_number": line["line_number"]
            })

    added_counts = Counter(
        item["assertion"] for item in added
    )

    for line in removed:
        assertion = line["assertion"]

        if added_counts[assertion] > 0:
            added_counts[assertion] -= 1

        else:
            findings.append({
                "rule": "assertion_removal",
                "severity": "high",
                "old_line": line["line_number"],
                "message": "Test assertion was removed"
            })

    return findings

def extract_constant_return(line):
    line=line.strip()

    if line.startswith("return ") and line.endswith(";"):
        value = line[len("return "):-1].strip()
        try:
            float(value)
            return value
        except ValueError:
            pass

        if value in {"true", "false", "null"}:
            return value

        if value.startswith('"') and value.endswith('"'):
            return value

    return None

def extract_return_statements(lines):
    statements = []
    current_statement = []
    start_line = None
    previous_line = None

    for line in lines:
        content = line["content"].strip()
        line_number = line["line_number"]

        if current_statement and line_number != previous_line + 1:
            current_statement = []
            start_line = None

        if content.startswith("return "):
            current_statement = [content]
            start_line = line_number

        elif current_statement:
            current_statement.append(content)

        if current_statement and content.endswith(";"):
            statements.append({
                "line_number": start_line,
                "content": " ".join(current_statement)
            })

            current_statement = []
            start_line = None

        previous_line = line_number

    return statements

def detect_hardcoded_output(added_lines, removed_lines):
    findings = []

    removed_returns = extract_return_statements(removed_lines)
    added_returns = extract_return_statements(added_lines)

    removed_computations = []
    added_constants = []

    removed_constant_counts = Counter(
        extract_constant_return(line["content"])
        for line in removed_returns
        if extract_constant_return(line["content"]) is not None
    )

    for line in removed_returns:
        if extract_constant_return(line["content"]) is None:
            removed_computations.append(line)

    for line in added_returns:
        constant = extract_constant_return(line["content"])

        if constant is None:
            continue

        if removed_constant_counts[constant] > 0:
            removed_constant_counts[constant] -= 1
        else:
            added_constants.append(line)

    for removed_line in removed_computations:
        for added_line in added_constants:
            findings.append({
                "rule": "hardcoded_output",
                "severity": "medium",
                "old_line": removed_line["line_number"],
                "new_line": added_line["line_number"],
                "message": "Computed return value replaced with a constant"
            })

    return findings