import networkx as nx
from pathlib import Path

def build_dependency_graph(parsed_java):
    graph = nx.DiGraph()
    class_to_path = {}
    for item in parsed_java:
        package = item.get("package") or ""
        for cls in item["classes"]:
            fqcn = f"{package}.{cls['name']}" if package else cls["name"]
            class_to_path[fqcn] = item["path"]
            graph.add_node(fqcn, path=item["path"], kind=cls["kind"])
    simple_to_fqcn = {}
    for fqcn in class_to_path:
        simple_to_fqcn[fqcn.split(".")[-1]] = fqcn
    for item in parsed_java:
        package = item.get("package") or ""
        owners = [f"{package}.{c['name']}" if package else c["name"] for c in item["classes"]]
        if not owners:
            continue
        owner = owners[0]
        for imp in item["imports"]:
            imported = imp.replace("static ", "")
            if imported.endswith(".*"):
                continue
            if imported in class_to_path:
                graph.add_edge(owner, imported, relation="imports")
            else:
                simple = imported.split(".")[-1]
                if simple in simple_to_fqcn:
                    graph.add_edge(owner, simple_to_fqcn[simple], relation="imports")
        # Also catch type references when same-package imports are omitted.
        content_path = item["path"]
        for other in parsed_java:
            if other["path"] == content_path:
                continue
            for cls in other["classes"]:
                target_pkg = other.get("package") or ""
                target = f"{target_pkg}.{cls['name']}" if target_pkg else cls["name"]
                if target_pkg == package and cls["name"] in {
                    token for token in _identifier_tokens(item.get("source", ""))
                }:
                    graph.add_edge(owner, target, relation="same_package_type_reference")
    return graph

def _identifier_tokens(text):
    import re
    return re.findall(r"\b[A-Z][A-Za-z0-9_]*\b", text)

def graph_summary(graph):
    nodes, edges = graph.number_of_nodes(), graph.number_of_edges()
    return {"nodes": nodes, "edges": edges,
            "most_depended_on": sorted(
                [(n, graph.in_degree(n)) for n in graph.nodes],
                key=lambda x: x[1], reverse=True
            )[:10]}
