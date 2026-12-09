from rie.java_parser import parse_java_file

def test_parse_class_and_method():
    source = "package demo; public class Hello { public void run() {} }"
    result = parse_java_file("Hello.java", source)
    assert result["package"] == "demo"
    assert any(c["name"] == "Hello" for c in result["classes"])
    assert any(m["name"] == "run" for m in result["methods"])
