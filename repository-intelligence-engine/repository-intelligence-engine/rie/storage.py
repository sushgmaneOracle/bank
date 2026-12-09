import sqlite3, json
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
  scan_id INTEGER PRIMARY KEY AUTOINCREMENT,
  repository TEXT NOT NULL, branch TEXT, commit_sha TEXT,
  scanned_at TEXT DEFAULT CURRENT_TIMESTAMP,
  file_count INTEGER, summary_json TEXT
);
CREATE TABLE IF NOT EXISTS files (
  scan_id INTEGER NOT NULL, path TEXT NOT NULL, extension TEXT,
  size_bytes INTEGER, sha256 TEXT, PRIMARY KEY(scan_id, path)
);
CREATE TABLE IF NOT EXISTS java_types (
  scan_id INTEGER NOT NULL, path TEXT NOT NULL, package TEXT,
  name TEXT NOT NULL, kind TEXT, line INTEGER
);
CREATE TABLE IF NOT EXISTS java_methods (
  scan_id INTEGER NOT NULL, path TEXT NOT NULL, class_name TEXT,
  name TEXT, signature TEXT, line INTEGER, end_line INTEGER
);
CREATE TABLE IF NOT EXISTS dependencies (
  scan_id INTEGER NOT NULL, source TEXT NOT NULL, target TEXT NOT NULL,
  relation TEXT
);
CREATE TABLE IF NOT EXISTS apis (
  scan_id INTEGER NOT NULL, path TEXT, annotation TEXT, route TEXT, line INTEGER
);
CREATE TABLE IF NOT EXISTS database_refs (
  scan_id INTEGER NOT NULL, path TEXT, name TEXT, kind TEXT, line INTEGER
);
"""

def connect(db_path: Path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    return conn

def persist_scan(db_path, repo, git, files, parsed, graph, apis, db_refs, architecture):
    conn = connect(Path(db_path))
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO scans(repository, branch, commit_sha, file_count, summary_json) VALUES(?,?,?,?,?)",
        (str(repo), git.get("branch"), git.get("commit"), len(files), json.dumps(architecture))
    )
    scan_id = cur.lastrowid
    cur.executemany("INSERT INTO files VALUES(?,?,?,?,?)", [
        (scan_id, f["path"], f["extension"], f["size_bytes"], f["sha256"]) for f in files
    ])
    for item in parsed:
        for cls in item["classes"]:
            cur.execute("INSERT INTO java_types VALUES(?,?,?,?,?,?)",
                (scan_id, item["path"], item.get("package"), cls["name"], cls["kind"], cls["line"]))
            for method in item["methods"]:
                cur.execute("INSERT INTO java_methods VALUES(?,?,?,?,?,?,?)",
                    (scan_id, item["path"], cls["name"], method["name"], method["signature"],
                     method["line"], method["end_line"]))
    cur.executemany("INSERT INTO dependencies VALUES(?,?,?,?)", [
        (scan_id, s, t, d.get("relation")) for s, t, d in graph.edges(data=True)
    ])
    cur.executemany("INSERT INTO apis VALUES(?,?,?,?,?)", [
        (scan_id, a["path"], a["annotation"], a["route"], a["line"]) for a in apis
    ])
    cur.executemany("INSERT INTO database_refs VALUES(?,?,?,?,?)", [
        (scan_id, d["path"], d["name"], d["kind"], d["line"]) for d in db_refs
    ])
    conn.commit()
    conn.close()
    return scan_id
