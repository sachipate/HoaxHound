from engine.git_utils import get_diff
from engine.diff_parser import parse_diff

diff=get_diff(
        "sample-repos/login-demo",
        "trusted-baseline",
        "HEAD"
    )

if diff is not None:
    changes=parse_diff(diff)

    for filename, file_changes in changes.items():
        print(f"\nFile: {filename}")

        print("Added lines:")
        for line in file_changes["added"]:
            print(line)

        print("Removed lines:")
        for line in file_changes["removed"]:
            print(line)