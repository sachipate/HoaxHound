from pathlib import PurePosixPath

def classify_file(filename):

    path = PurePosixPath(filename)

    if path.name.startswith("test_") or path.name.endswith("_test.py") or path.name.endswith("Test.java"):
        file="test"
    elif path.suffix in {".java", ".py"}:
        file="source"
    elif path.suffix==".xml" or path.suffix==".json":
        file="config"
    elif path.suffix==".md":
        file="documentation"
    else:
        file="other"
    return file