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

diff = """diff --git a/Test.java b/Test.java
@@ -10,3 +10,3 @@
 line one
-old line
+new line
 line three
"""

result = parse_diff(diff)["Test.java"]

assert result["hunks"] == [
    {
        "old_start": 10,
        "old_count": 3,
        "new_start": 10,
        "new_count": 3
    }
]

print("Explicit hunk counts passed!")

diff = """diff --git a/Test.java b/Test.java
@@ -5 +5 @@
-old line
+new line
"""

result = parse_diff(diff)["Test.java"]

assert result["hunks"] == [
    {
        "old_start": 5,
        "old_count": 1,
        "new_start": 5,
        "new_count": 1
    }
]

assert result["added"][0]["line_number"] == 5
assert result["removed"][0]["line_number"] == 5

print("Omitted hunk counts passed!")

diff = """diff --git a/Test.java b/Test.java
@@ -0,0 +1,2 @@
+first line
+second line
"""

result = parse_diff(diff)["Test.java"]

assert result["hunks"] == [
    {
        "old_start": 0,
        "old_count": 0,
        "new_start": 1,
        "new_count": 2
    }
]

assert result["removed"] == []
assert len(result["added"]) == 2

print("Zero hunk counts passed!")

diff = """diff --git a/Test.java b/Test.java
@@ -5 +5 @@
-old first
+new first
@@ -20 +20 @@
-old second
+new second
"""

result = parse_diff(diff)["Test.java"]

assert len(result["hunks"]) == 2
assert result["hunks"][0]["old_start"] == 5
assert result["hunks"][1]["old_start"] == 20

assert result["added"][0]["line_number"] == 5
assert result["added"][1]["line_number"] == 20

assert result["removed"][1]["line_number"] == 20

print("Multiple hunks passed!")

diff = """diff --git a/Test.java b/Test.java
@@ -10,4 +10,5 @@
 first
+inserted
 second
-removed
 third
+last
"""

result = parse_diff(diff)["Test.java"]

assert result["context"] == [
    {"old_line_number": 10, "new_line_number": 10, "content": "first"},
    {"old_line_number": 11, "new_line_number": 12, "content": "second"},
    {"old_line_number": 13, "new_line_number": 13, "content": "third"}
]

assert result["added"] == [
    {"line_number": 11, "content": "inserted"},
    {"line_number": 14, "content": "last"}
]

assert result["removed"] == [
    {"line_number": 12, "content": "removed"}
]

print("Context offset test passed!")

diff = """diff --git a/First.java b/First.java
@@ -5 +5 @@
-old first
+new first
diff --git a/target/Report.xml b/target/Report.xml
@@ -1 +1 @@
-old report
+new report
diff --git a/Second.java b/Second.java
@@ -20 +20 @@
-old second
+new second
"""

result = parse_diff(diff)

assert set(result.keys()) == {"First.java", "Second.java"}

assert result["First.java"]["hunks"][0]["old_start"] == 5
assert result["Second.java"]["hunks"][0]["old_start"] == 20

assert result["First.java"]["added"][0]["content"] == "new first"
assert result["Second.java"]["added"][0]["content"] == "new second"

print("Multiple files and ignored directories test passed!")