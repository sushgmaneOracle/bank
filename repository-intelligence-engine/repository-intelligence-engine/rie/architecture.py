from pathlib import Path
from collections import Counter, defaultdict

LAYER_HINTS = {
    "controller": ("controller", "controllers", "resource", "resources", "web"),
    "service": ("service", "services", "business"),
    "repository": ("repository", "repositories", "dao", "dao"),
    "entity": ("entity", "entities", "model", "models", "domain"),
    "configuration": ("config", "configuration"),
    "integration": ("integration", "client", "clients", "connector", "messaging"),
    "test": ("test", "tests")
}

def infer_layer(path: str) -> str:
    parts = [p.lower() for p in Path(path).parts]
    for layer, hints in LAYER_HINTS.items():
        if any(any(h in part for h in hints) for part in parts):
            return layer
    return "other"

def build_architecture(file_records, parsed_java, apis, db_refs, git):
    ext_counts = Counter(r["extension"] or "[no extension]" for r in file_records)
    layer_counts = Counter(infer_layer(r["path"]) for r in file_records)
    class_count = sum(len(p["classes"]) for p in parsed_java)
    method_count = sum(len(p["methods"]) for p in parsed_java)
    tech = set()
    all_text = "\n".join(r.get("content", "")[:100_000] for r in file_records)
    if any(r["path"].endswith("pom.xml") for r in file_records): tech.add("Maven")
    if any("build.gradle" in r["path"] or "build.gradle.kts" in r["path"] for r in file_records): tech.add("Gradle")
    if "org.springframework" in all_text or "@SpringBootApplication" in all_text: tech.add("Spring")
    if "spring-boot" in all_text.lower(): tech.add("Spring Boot (configuration/dependency evidence)")
    if any(r["path"].endswith(".java") for r in file_records): tech.add("Java")
    if any(r["path"].endswith(".sql") for r in file_records): tech.add("SQL scripts")
    return {
        "git": git, "file_count": len(file_records), "extension_counts": dict(ext_counts),
        "layer_counts": dict(layer_counts), "class_count": class_count,
        "method_count": method_count, "api_count": len(apis),
        "database_reference_count": len(db_refs), "technologies": sorted(tech)
    }
