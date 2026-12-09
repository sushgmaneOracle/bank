from pathlib import Path
import hashlib
import subprocess
from .config import DEFAULT_TEXT_EXTENSIONS, DEFAULT_SECRET_PARTS

def git_info(repo: Path) -> dict:
    def run(args):
        try:
            return subprocess.check_output(
                ["git", "-C", str(repo), *args],
                stderr=subprocess.DEVNULL, text=True, timeout=5
            ).strip()
        except Exception:
            return None
    return {"branch": run(["branch", "--show-current"]),
            "commit": run(["rev-parse", "HEAD"])}

def is_probably_secret(path: Path) -> bool:
    name = path.name.lower()
    return any(part in name for part in DEFAULT_SECRET_PARTS)

def scan_repository(repo: Path, excluded_dirs=None, max_file_bytes=2_000_000,
                    include_hidden=False) -> list[dict]:
    repo = Path(repo).resolve()
    excluded_dirs = excluded_dirs or set()
    records = []
    for root, dirs, names in __import__("os").walk(repo):
        dirs[:] = sorted([
            d for d in dirs
            if d not in excluded_dirs and (include_hidden or not d.startswith("."))
        ])
        root_path = Path(root)
        for name in sorted(names):
            path = root_path / name
            rel = path.relative_to(repo).as_posix()
            if not include_hidden and any(part.startswith(".") for part in Path(rel).parts):
                continue
            if is_probably_secret(path):
                continue
            try:
                size = path.stat().st_size
                if size > max_file_bytes or size == 0:
                    continue
                data = path.read_bytes()
                # Keep only likely text files; avoid binary blobs.
                if b"\x00" in data[:8192]:
                    continue
                ext = path.suffix.lower()
                if ext not in DEFAULT_TEXT_EXTENSIONS and name not in {
                    "pom.xml", "Dockerfile", "Makefile", "Jenkinsfile"
                }:
                    continue
                text = data.decode("utf-8", errors="replace")
                records.append({
                    "path": rel, "absolute_path": str(path), "extension": ext,
                    "size_bytes": size, "sha256": hashlib.sha256(data).hexdigest(),
                    "content": text
                })
            except (OSError, PermissionError):
                continue
    return records
