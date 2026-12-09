from pathlib import Path
from tree_sitter import Language, Parser
import tree_sitter_java

JAVA = Language(tree_sitter_java.language())

def _text(node, source: bytes) -> str:
    return source[node.start_byte:node.end_byte].decode("utf-8", errors="replace")

def _walk(node):
    yield node
    for child in node.children:
        yield from _walk(child)

def parse_java_file(path: str, content: str) -> dict:
    source = content.encode("utf-8")
    parser = Parser(JAVA)
    tree = parser.parse(source)
    root = tree.root_node
    result = {
        "path": path, "package": None, "imports": [], "classes": [],
        "methods": [], "annotations": [], "parse_has_errors": root.has_error
    }
    for node in _walk(root):
        typ = node.type
        if typ == "package_declaration":
            result["package"] = _text(node, source).replace("package", "").replace(";", "").strip()
        elif typ == "import_declaration":
            result["imports"].append(_text(node, source).replace("import", "").replace(";", "").strip())
        elif typ in {"class_declaration", "interface_declaration", "enum_declaration",
                     "record_declaration", "annotation_type_declaration"}:
            name_node = node.child_by_field_name("name")
            if name_node:
                result["classes"].append({
                    "name": _text(name_node, source),
                    "kind": typ.replace("_declaration", ""),
                    "line": node.start_point.row + 1,
                    "end_line": node.end_point.row + 1
                })
        elif typ in {"method_declaration", "constructor_declaration"}:
            name_node = node.child_by_field_name("name")
            params = node.child_by_field_name("parameters")
            result["methods"].append({
                "name": _text(name_node, source) if name_node else "<constructor>",
                "signature": _text(node, source).split("{", 1)[0].strip(),
                "line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
                "parameters": _text(params, source) if params else "()"
            })
        elif typ == "marker_annotation" or typ == "annotation":
            result["annotations"].append(_text(node, source).strip())
    result["imports"] = sorted(set(result["imports"]))
    result["annotations"] = sorted(set(result["annotations"]))
    return result
