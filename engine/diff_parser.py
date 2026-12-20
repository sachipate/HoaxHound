def parse_diff(diff):
    added_lines = []
    removed_lines = []

    for line in diff.splitlines():
        if line.startswith('+') and not line.startswith('+++'):
            added_lines.append(line)
        elif line.startswith('-') and not line.startswith('---'):
            removed_lines.append(line)

    return added_lines, removed_lines

if __name__ == "__main__":
    sample_diff = """--- a/test.java
+++ b/test.java
- assertFalse(result);
+ assertTrue(result);"""

    added, removed = parse_diff(sample_diff)

    print("Added:", added)
    print("Removed:", removed)