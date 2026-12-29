import subprocess
from engine.diff_parser import parse_diff

result = subprocess.run(
    ["git", "diff", "trusted-baseline-exception", "--"],
    cwd="sample-repos/login-demo",
    capture_output=True,
    text=True,
    check=True
)

changes = parse_diff(result.stdout)

filename = "src/main/java/com/hoaxhound/LoginService.java"

assert filename in changes

file_changes = changes[filename]

assert len(file_changes["hunks"]) > 0
assert len(file_changes["context"]) > 0

assert any(
    line["content"].strip() == "throw e;"
    for line in file_changes["removed"]
)

assert any(
    "catch (" in line["content"]
    for line in file_changes["context"]
)

from pprint import pprint

pprint(file_changes)

print("Real Git-diff integration test passed!")