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
    old_line=0
    new_line=0
    in_hunk=False

    for line in diff.splitlines():
        if line.startswith("diff --git"):
            parts=line.split(" ")
            filename=parts[3].removeprefix("b/")

            if any(folder in filename.split("/") for folder in ignored_dirs):
                    current_file = None
                    continue
            
            current_file=filename

            in_hunk=False

            changes[current_file] = {
                "added": [],
                "removed": [],
                "context": [],
                "hunks": []
            }
        
        elif current_file is not None:
            if line.startswith("@@"):
                in_hunk=True
                parts = line.split()
                
                old_line_start = parts[1].removeprefix("-")
                parts_old_line = old_line_start.split(",")
                old_line = int(parts_old_line[0])
                if len(parts_old_line)>1:
                    old_count=int(parts_old_line[1])
                else:
                    old_count=1
    
                new_line_start = parts[2].removeprefix("+")
                parts_new_line = new_line_start.split(",")
                new_line = int(parts_new_line[0])

                if len(parts_new_line)>1:
                    new_count=int(parts_new_line[1])
                else:
                    new_count=1

                changes[current_file]["hunks"].append({
                    "old_start": old_line,
                    "old_count": old_count,
                    "new_start": new_line,
                    "new_count": new_count
                })
                
            elif in_hunk:
                if line.startswith(" "):
                    changes[current_file]["context"].append({
                        "old_line_number": old_line,
                        "new_line_number": new_line,
                        "content": line[1:]
                    })
                    old_line += 1
                    new_line += 1

                elif line.startswith('+'):
                    changes[current_file]["added"].append({
                        "line_number": new_line,
                        "content": line[1:]
                    })
                    new_line += 1

                elif line.startswith('-'):
                    changes[current_file]["removed"].append({
                        "line_number": old_line,
                        "content": line[1:]
                    })
                    old_line += 1

    return changes