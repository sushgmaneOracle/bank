# Repository Intelligence Engine (RIE) – Layer 1

A local, rule-based foundation for scanning Java/Spring repositories. It does **not** use an LLM, send source code to an external service, or modify the target repository.

## Current capabilities

- Repository file inventory with size limits and conservative secret-like filename exclusions.
- Git branch and commit capture.
- Java AST parsing using Tree-sitter: packages, imports, types, methods, annotations and source line locations.
- Initial Spring mapping annotation inventory.
- Initial JPA `@Table` and SQL table-reference extraction.
- Dependency graph from explicit imports and conservative same-package type-name references.
- Architecture hints inferred from directory names and build/configuration files.
- SQLite metadata persistence.
- Markdown reports with repository-relative evidence locations.

## Important scope and limitations

This is an initial **Java-first static analysis POC**, not a complete compiler or runtime architecture discovery product.

- It does not resolve all Java types, overloads, inheritance, dependency injection, reflection, generated code, dynamic proxies or runtime call paths.
- Dependency edges are conservative static hints, not proof of runtime invocation.
- Spring API routes may combine class-level and method-level mappings; this version reports annotation fragments rather than guaranteeing the final route.
- SQL extraction is heuristic and can include aliases or non-table identifiers.
- Architecture layers are inferred from path/package naming.
- The scanner skips common build/cache directories and files with secret-like names. Review exclusions for your environment.
- Source code is read locally. No LLM or network service is called by this tool. Git metadata is read using the local `git` executable.
- Use only on repositories you are authorised to access. Do not commit generated databases or reports containing sensitive source metadata to public repositories.

## Requirements

- Python 3.10+
- Git installed (optional, for branch/commit metadata)
- Java source repository on disk

## Install

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
```

## Run

Clone your repository using your approved GitHub CLI workflow, then scan it:

```powershell
gh repo clone YOUR_ORG/YOUR_REPO
rie scan --repo .\YOUR_REPO --output .\rie-output --db .\.rie\rie.db
```

Or run without installing the CLI entry point:

```bash
python -m rie scan --repo /path/to/repository --output ./rie-output --db ./.rie/rie.db
```

## Generated reports

- `repository_profile.md`
- `application_architecture.md`
- `component_inventory.md`
- `method_inventory.md`
- `dependency_map.md`
- `api_inventory.md`
- `database_inventory.md`
- `evidence_index.md`
- `scan_summary.md`

SQLite metadata is stored in `.rie/rie.db` by default.

## API / future integration

The code is deliberately separated into scanner, parser, dependency, storage and reporting modules. A future Copilot Studio action or Foundry-backed analysis service can call the engine through a FastAPI wrapper without coupling repository parsing to an LLM provider.

Suggested next extensions:
1. Add language adapters behind a common parser interface.
2. Resolve Java inheritance, field types, method calls and Spring bean wiring.
3. Parse OpenAPI specifications and class-level Spring mappings.
4. Add incremental scans keyed by commit SHA and file hash.
5. Add a requirement-to-component impact module as Layer 2.

## Security note

The filename exclusions are a safeguard, not a complete secret detector. The scanner does not print file contents in reports, but repository metadata can still be sensitive. Store the SQLite database and reports in approved locations and apply your organisation's data-handling rules.
