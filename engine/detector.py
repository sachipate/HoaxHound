def extract_assertion(line):
    line=line.strip()
    start=line.find('(')
    end=line.rfind(')')

    if start!=-1 and end>start:
        assertion_type=line[:start]
        arguments=line[start+1:end]

        if assertion_type in {"assertTrue", "assertFalse"}:
            return assertion_type, arguments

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

            if removed[0]!=added[0] and removed[1]==added[1]:
                findings.append({
                    "rule": "assertion_reversal",
                    "severity": "high",
                    "old_line": removed_line["line_number"],
                    "new_line": added_line["line_number"],
                    "message": f"{removed[0]} changed to {added[0]}"
                })

    return findings

removed_lines = [
    {
        "line_number": 18,
        "content": 'assertFalse(loginService.login("admin", "wrong"));'
    }
]

added_lines = [
    {
        "line_number": 18,
        "content": 'assertTrue(loginService.login("admin", "wrong"));'
    }
]

print(detect_assertion_reversal(added_lines, removed_lines))