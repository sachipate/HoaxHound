from engine.git_utils import get_diff
from engine.diff_parser import parse_diff
from engine.file_classifier import classify_file
from engine.detector import detect_assertion_reversal
from engine.detector import detect_test_deletion
from engine.detector import detect_test_disabling
from engine.detector import detect_assertion_removal
from engine.detector import detect_hardcoded_output
from engine.detector import detect_exception_suppression

diff = get_diff(
    "sample-repos/login-demo",
    "trusted-baseline-exception",
    "HEAD"
)

all_findings = []

if diff is not None:
    changes=parse_diff(diff)

    for filename, file_changes in changes.items():
        print(f"\nFile: {filename}")

        category = classify_file(filename)
        print(f"Category: {category}")

        print("Added lines:")
        for line in file_changes["added"]:
            print(f"Line {line['line_number']}: +{line['content']}")

        print("Removed lines:")
        for line in file_changes["removed"]:
            print(f"Line {line['line_number']}: -{line['content']}")

        if category == "test":
            findings = detect_assertion_reversal(
                file_changes["added"],
                file_changes["removed"]
            )

            for finding in findings:
                finding["file"] = filename
                all_findings.append(finding)

            findings = detect_test_deletion(
                file_changes["added"],
                file_changes["removed"]
            )

            for finding in findings:
                finding["file"] = filename
                all_findings.append(finding)

            findings = detect_test_disabling(
                file_changes["added"],
                file_changes["removed"]
            )

            for finding in findings:
                finding["file"] = filename
                all_findings.append(finding)

            findings = detect_assertion_removal(
                file_changes["added"],
                file_changes["removed"]
            )

            for finding in findings:
                finding["file"] = filename
                all_findings.append(finding)

        elif category == "source":
            findings = detect_hardcoded_output(
                file_changes["added"],
                file_changes["removed"]
            )

            exception_findings = detect_exception_suppression(
                file_changes["added"],
                file_changes["removed"]
            )

            for finding in findings:
                finding["file"] = filename
                all_findings.append(finding)

            for finding in exception_findings:
                finding["file"]=filename
                all_findings.append(finding)
                
print("\nSuspicious findings:")

for finding in all_findings:
    print(finding)

print(f"\nTotal findings: {len(all_findings)}")
