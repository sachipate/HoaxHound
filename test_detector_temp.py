from engine.detector import (
    detect_assertion_removal,
    detect_assertion_reversal
)

from engine.detector import extract_constant_return
from engine.detector import detect_hardcoded_output
from engine.detector import is_catch_block
from engine.detector import extract_catch_blocks
from engine.detector import is_empty_catch_block
from engine.detector import detect_exception_suppression

a = {"content": "assertTrue(x);", "line_number": 10}
b = {"content": "assertTrue(x);", "line_number": 15}
c = {"content": "assertEquals(5, x);", "line_number": 20}
d = {"content": "return x;", "line_number": 25}
e = {"content": "assertFalse(x);", "line_number": 30}

# Assertion removal
assert len(detect_assertion_removal([], [a])) == 1
assert len(detect_assertion_removal([b], [a])) == 0
assert len(detect_assertion_removal([b], [a, b])) == 1
assert len(detect_assertion_removal([], [c])) == 1
assert len(detect_assertion_removal([], [d])) == 0

# Assertion reversal regression tests
assert len(detect_assertion_reversal([e], [a])) == 1
assert len(detect_assertion_reversal([c], [a])) == 0

print("All 7 tests passed!")

assert extract_constant_return("return 5;") == "5"
assert extract_constant_return("return -10;") == "-10"
assert extract_constant_return("return 3.14;") == "3.14"
assert extract_constant_return("return true;") == "true"
assert extract_constant_return("return false;") == "false"
assert extract_constant_return("return null;") == "null"
assert extract_constant_return('return "Login successful";') == '"Login successful"'
assert extract_constant_return("return a + b;") is None
assert extract_constant_return("return username;") is None
assert extract_constant_return("return calculate();") is None

print("All 10 constant return tests passed!")

from engine.detector import detect_hardcoded_output

a = {"content": "return a + b;", "line_number": 10}
b = {"content": "return 5;", "line_number": 10}
c = {"content": "return a - b;", "line_number": 10}
d = {"content": "return 10;", "line_number": 10}
e = {"content": "return false;", "line_number": 15}

assert len(detect_hardcoded_output([b], [a])) == 1
assert len(detect_hardcoded_output([c], [a])) == 0
assert len(detect_hardcoded_output([d], [b])) == 0
assert len(detect_hardcoded_output([e], [])) == 0
assert len(detect_hardcoded_output([], [a])) == 0

print("All 5 hardcoded output tests passed!")

from engine.detector import extract_return_statements

lines = [
    {
        "line_number": 11,
        "content": 'return username.equals("admin")'
    },
    {
        "line_number": 12,
        "content": '&& password.equals("secret");'
    }
]

result = extract_return_statements(lines)

print(result)

assert len(result) == 1
assert result[0]["line_number"] == 11
assert result[0]["content"] == (
    'return username.equals("admin") '
    '&& password.equals("secret");'
)

print("Multiline return extraction test passed")

added = [
    {"line_number": 11, "content": "return true;"}
]

removed = [
    {
        "line_number": 11,
        "content": 'return username.equals("admin")'
    },
    {
        "line_number": 12,
        "content": '&& password.equals("secret");'
    }
]

result = detect_hardcoded_output(added, removed)

print("Multiline detection result:", result)

assert len(result) == 1
print("Multiline hardcoded-output detection passed")

from engine.detector import is_catch_block

assert is_catch_block("catch (Exception e) {")
assert is_catch_block("} catch (Exception e) {")
assert is_catch_block("catch(IOException e) {")
assert is_catch_block("    } catch (RuntimeException e) {")

assert not is_catch_block("try {")
assert not is_catch_block("throw e;")
assert not is_catch_block("// catch (Exception e)")
assert not is_catch_block("return true;")

print("All 8 catch block identification tests passed!")

from engine.detector import extract_catch_blocks

# Empty catch block
lines = [
    {"line_number": 10, "content": "} catch (Exception e) {"},
    {"line_number": 11, "content": "}"}
]

result = extract_catch_blocks(lines)

assert len(result) == 1
assert result[0]["line_number"] == 10

# Catch block with exception propagation
lines = [
    {"line_number": 10, "content": "} catch (Exception e) {"},
    {"line_number": 11, "content": "throw e;"},
    {"line_number": 12, "content": "}"}
]

result = extract_catch_blocks(lines)

assert len(result) == 1
assert "throw e;" in result[0]["body"]

# Incomplete block
lines = [
    {"line_number": 10, "content": "catch (Exception e) {"},
    {"line_number": 15, "content": "}"}
]

assert extract_catch_blocks(lines) == []

print("All 3 catch block extraction tests passed!")

from engine.detector import is_empty_catch_block

assert is_empty_catch_block({"body": []})
assert is_empty_catch_block({"body": ["}"]})
assert is_empty_catch_block({"body": ["", "   ", "}"]})
assert is_empty_catch_block({"body": ["// Ignore exception", "}"]})

assert not is_empty_catch_block({"body": ["throw e;", "}"]})
assert not is_empty_catch_block({"body": ["logger.error(e);", "}"]})
assert not is_empty_catch_block({"body": ["return true;", "}"]})
assert not is_empty_catch_block({"body": ["", "throw e;", "}"]})

print("All 8 empty catch block tests passed!")

removed = [
    {"line_number": 10, "content": "catch (Exception e) {"},
    {"line_number": 11, "content": "throw e;"},
    {"line_number": 12, "content": "}"}
]

added = [
    {"line_number": 10, "content": "catch (Exception e) {"},
    {"line_number": 11, "content": "}"} 
]

result = detect_exception_suppression(added, removed)

assert len(result) == 1

removed = [
    {"line_number": 10, "content": "catch (Exception e) {"},
    {"line_number": 11, "content": "}"}
]

added = [
    {"line_number": 10, "content": "catch (Exception e) {"},
    {"line_number": 11, "content": "}"}
]

result = detect_exception_suppression(added, removed)

assert len(result) == 0

removed = [
    {"line_number": 10, "content": "catch (Exception e) {"},
    {"line_number": 11, "content": "throw e;"},
    {"line_number": 12, "content": "}"}
]

added = [
    {"line_number": 10, "content": "catch (Exception e) {"},
    {"line_number": 11, "content": "logger.error(e);"},
    {"line_number": 12, "content": "}"}
]

result = detect_exception_suppression(added, removed)

assert len(result) == 0

print("Exception suppression test 1 passed!")
print("Exception suppression test 2 passed!")
print("Exception suppression test 3 passed!")