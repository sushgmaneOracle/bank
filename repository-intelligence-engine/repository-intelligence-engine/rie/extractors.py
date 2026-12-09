import re
from pathlib import Path

SPRING_MAPPING = re.compile(
    r'@(GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping|RequestMapping)\s*(?:\((.*?)\))?',
    re.S
)
TABLE = re.compile(r'@Table\s*\(\s*name\s*=\s*"([^"]+)"', re.I)
ENTITY = re.compile(r'@Entity\b')
SQL_TABLE = re.compile(r'\b(?:FROM|JOIN|INTO|UPDATE|TABLE)\s+([A-Za-z_][\w.$]*)', re.I)

def extract_apis(path: str, content: str) -> list[dict]:
    out = []
    lines = content.splitlines()
    for match in SPRING_MAPPING.finditer(content):
        line = content.count("\n", 0, match.start()) + 1
        annotation = match.group(1)
        args = match.group(2) or ""
        route = None
        m = re.search(r'"([^"]+)"', args)
        if m:
            route = m.group(1)
        out.append({"path": path, "annotation": annotation, "route": route, "line": line})
    return out

def extract_database_references(path: str, content: str) -> list[dict]:
    refs = []
    for m in TABLE.finditer(content):
        refs.append({"path": path, "name": m.group(1), "kind": "entity_table",
                     "line": content.count("\n", 0, m.start()) + 1})
    for m in SQL_TABLE.finditer(content):
        refs.append({"path": path, "name": m.group(1), "kind": "sql_reference",
                     "line": content.count("\n", 0, m.start()) + 1})
    if ENTITY.search(content) and not any(r["kind"] == "entity_table" for r in refs):
        refs.append({"path": path, "name": Path(path).stem, "kind": "entity_without_explicit_table",
                     "line": content.count("\n", 0, ENTITY.search(content).start()) + 1})
    # Deduplicate exact path/name/kind/line tuples.
    return [dict(t) for t in {tuple(sorted(x.items())) for x in refs}]
