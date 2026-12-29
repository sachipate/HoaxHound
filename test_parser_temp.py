from engine.diff_parser import parse_diff

diff = """diff --git a/Test.java b/Test.java
@@ -10,3 +10,3 @@
 line one
-old line
+new line
 line three
"""

result = parse_diff(diff)["Test.java"]

assert result["context"] == [
    {
        "old_line_number": 10,
        "new_line_number": 10,
        "content": "line one"
    },
    {
        "old_line_number": 12,
        "new_line_number": 12,
        "content": "line three"
    }
]

assert result["added"] == [
    {"line_number": 11, "content": "new line"}
]

assert result["removed"] == [
    {"line_number": 11, "content": "old line"}
]

print("Context extraction test passed!")