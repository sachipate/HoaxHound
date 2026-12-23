def parse_diff(diff):
    changes = {}
    current_file = None

    ignored_dirs = {
                    "target",
                    "build",
                    "dist",
                    "node_modules",
                    "__pycache__"
                }
    
    for line in diff.splitlines():
        if line.startswith("diff --git"):
            parts=line.split(" ")
            filename=parts[3].removeprefix("b/")
            if any(folder in filename.split("/") for folder in ignored_dirs):
                    current_file = None
                    continue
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