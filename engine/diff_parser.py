def parse_diff(diff):
    changes = {}
    current_file = None

    for line in diff.splitlines():
        if line.startswith("diff --git"):
            parts=line.split(" ")
            filename=parts[3].removeprefix("b/")
            current_file=filename

            changes[current_file] = {
                "added": [],
                "removed": []
            }

        elif current_file is not None:
            if line.startswith('+') and not line.startswith('+++'):
                changes[current_file]["added"].append(line)
            elif line.startswith('-') and not line.startswith('---'):
                changes[current_file]["removed"].append(line)

    return changes