from pathlib import Path
from .config import Settings
from .scanner import scan_repository, git_info
from .java_parser import parse_java_file
from .extractors import extract_apis, extract_database_references
from .dependencies import build_dependency_graph
from .architecture import build_architecture
from .storage import persist_scan
from .report import write_reports

def run_scan(settings: Settings) -> dict:
    settings.normalize()
    if not settings.repository.exists() or not settings.repository.is_dir():
        raise ValueError(f"Repository directory does not exist: {settings.repository}")
    git = git_info(settings.repository)
    files = scan_repository(settings.repository, settings.excluded_dirs,
                            settings.max_file_bytes, settings.include_hidden)
    parsed, apis, db_refs = [], [], []
    for record in files:
        content = record["content"]
        if record["extension"] == ".java":
            item = parse_java_file(record["path"], content)
            # Kept in-memory only for conservative same-package type matching.
            item["source"] = content
            parsed.append(item)
            apis.extend(extract_apis(record["path"], content))
            db_refs.extend(extract_database_references(record["path"], content))
        elif record["extension"] == ".sql":
            db_refs.extend(extract_database_references(record["path"], content))
            apis.extend(extract_apis(record["path"], content))
    graph = build_dependency_graph(parsed)
    architecture = build_architecture(files, parsed, apis, db_refs, git)
    scan_id = persist_scan(settings.database, settings.repository, git, files, parsed,
                           graph, apis, db_refs, architecture)
    write_reports(settings.output, settings.repository, git, files, parsed, graph,
                  apis, db_refs, architecture, scan_id)
    return {"scan_id": scan_id, "repository": str(settings.repository),
            "files": len(files), "java_files": len(parsed),
            "classes": architecture["class_count"], "methods": architecture["method_count"],
            "dependency_edges": graph.number_of_edges(), "apis": len(apis),
            "database_references": len(db_refs), "output": str(settings.output),
            "database": str(settings.database)}
