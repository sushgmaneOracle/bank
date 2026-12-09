from pathlib import Path
from .dependencies import graph_summary

def write_reports(output: Path, repo: Path, git: dict, files: list, parsed: list,
                  graph, apis: list, db_refs: list, architecture: dict, scan_id: int):
    output.mkdir(parents=True, exist_ok=True)
    def save(name, body):
        (output / name).write_text(body.strip() + "\n", encoding="utf-8")

    save("repository_profile.md", f"""
# Repository Profile

- Repository: `{repo}`
- Branch: `{git.get('branch') or 'unknown'}`
- Commit: `{git.get('commit') or 'not a Git working tree'}`
- Scan ID: `{scan_id}`
- Files scanned: **{len(files)}**
- Java types: **{architecture['class_count']}**
- Methods: **{architecture['method_count']}**

## Detected technologies
{chr(10).join('- ' + t for t in architecture['technologies']) or '- No technology confidently detected'}

## File types
{chr(10).join(f"- `{k}`: {v}" for k,v in sorted(architecture['extension_counts'].items()))}
""")

    type_rows = []
    for item in parsed:
        for cls in item["classes"]:
            fqcn = f"{item.get('package') + '.' if item.get('package') else ''}{cls['name']}"
            type_rows.append(f"| `{fqcn}` | {cls['kind']} | `{item['path']}:{cls['line']}` |")
    save("component_inventory.md", """
# Component Inventory

| Type | Kind | Evidence |
|---|---|---|
""" + "\n".join(type_rows or ["| No Java types detected | - | - |"]))

    method_rows = []
    for item in parsed:
        for method in item["methods"]:
            method_rows.append(f"| `{method['name']}` | `{item['path']}:{method['line']}` | `{method['signature'].replace('|', '\\|')}` |")
    save("method_inventory.md", """
# Method Inventory

| Method | Evidence | Signature |
|---|---|---|
""" + "\n".join(method_rows or ["| No methods detected | - | - |"]))

    dep_rows = [f"| `{s}` | `{t}` | {d.get('relation','')} |" for s,t,d in graph.edges(data=True)]
    summary = graph_summary(graph)
    save("dependency_map.md", f"""
# Dependency Map

- Nodes: {summary['nodes']}
- Edges: {summary['edges']}

## Relationships

| Source | Target | Relationship |
|---|---|---|
{chr(10).join(dep_rows or ['| No statically identified dependencies | - | - |'])}

## Most depended-on types
{chr(10).join(f"- `{n}`: {degree} incoming dependencies" for n,degree in summary['most_depended_on']) or '- None'}
""")

    api_rows = [f"| `{a['annotation']}` | `{a['route'] or 'route not literal'}` | `{a['path']}:{a['line']}` |" for a in apis]
    save("api_inventory.md", """
# API Inventory

Spring mapping annotations detected by static scan. Class-level mappings and composed/dynamic routes may require manual review.

| Annotation | Route fragment | Evidence |
|---|---|---|
""" + "\n".join(api_rows or ["| No Spring mapping annotations detected | - | - |"]))

    db_rows = [f"| `{d['name']}` | {d['kind']} | `{d['path']}:{d['line']}` |" for d in db_refs]
    save("database_inventory.md", """
# Database Inventory

| Table / identifier | Evidence type | Source |
|---|---|---|
""" + "\n".join(db_rows or ["| No database references detected | - | - |"]))

    layer_rows = "\n".join(f"- **{k.title()}**: {v} files" for k,v in sorted(architecture["layer_counts"].items()))
    save("application_architecture.md", f"""
# Application Architecture (Static Inference)

This is an evidence-based structural summary, not a complete runtime architecture.

## Detected technology
{chr(10).join('- ' + t for t in architecture['technologies']) or '- Unknown'}

## Layer hints inferred from paths
{layer_rows}

## Structural counts
- Java types: {architecture['class_count']}
- Methods / constructors: {architecture['method_count']}
- Spring mapping annotations: {architecture['api_count']}
- Database references: {architecture['database_reference_count']}

## Limitations
- Runtime wiring, reflection, generated code, dynamic proxies and external infrastructure may not be visible.
- Layer names are inferred from package/path names.
- Review this document before treating it as an authoritative architecture specification.
""")

    evidence_rows = []
    for item in parsed:
        for cls in item["classes"]:
            evidence_rows.append(f"| Class `{cls['name']}` | `{item['path']}:{cls['line']}` | AST declaration |")
        for method in item["methods"]:
            evidence_rows.append(f"| Method `{method['name']}` | `{item['path']}:{method['line']}` | AST declaration |")
    for a in apis:
        evidence_rows.append(f"| API annotation `{a['annotation']}` | `{a['path']}:{a['line']}` | Source annotation |")
    for d in db_refs:
        evidence_rows.append(f"| DB reference `{d['name']}` | `{d['path']}:{d['line']}` | {d['kind']} |")
    save("evidence_index.md", """
# Evidence Index

Every listed item is tied to a repository-relative file and line number.

| Extracted item | Source location | Evidence type |
|---|---|---|
""" + "\n".join(evidence_rows or ["| No evidence extracted | - | - |"]))

    save("scan_summary.md", f"""
# Scan Summary

- Scan ID: `{scan_id}`
- Repository: `{repo}`
- Commit: `{git.get('commit') or 'unknown'}`
- Files: {len(files)}
- Parsed Java files: {len(parsed)}
- Dependency edges: {graph.number_of_edges()}
- APIs: {len(apis)}
- Database references: {len(db_refs)}

## Parse diagnostics
{chr(10).join(f"- `{p['path']}`: syntax errors detected by parser" for p in parsed if p['parse_has_errors']) or '- No parser syntax errors reported.'}

Parser diagnostics are informational; unsupported language features or malformed source can still affect extraction.
""")
