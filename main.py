from engine.git_utils import get_diff
from engine.diff_parser import parse_diff

diff=get_diff(
        "sample-repos/login-demo",
        "trusted-baseline",
        "HEAD"
    )

if diff is not None:
    added_lines, removed_lines=parse_diff(diff)

    for line in added_lines:
        print(line)

    for line in removed_lines:
        print(line)