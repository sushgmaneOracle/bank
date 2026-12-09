from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_EXCLUDED_DIRS = {
    ".git", ".idea", ".vscode", ".gradle", ".mvn", "target", "build",
    "out", "dist", "node_modules", ".venv", "venv", "__pycache__",
    ".pytest_cache", "coverage", ".terraform"
}
DEFAULT_TEXT_EXTENSIONS = {
    ".java", ".kt", ".xml", ".yml", ".yaml", ".properties", ".json",
    ".sql", ".md", ".txt", ".gradle", ".kts", ".sh", ".bat", ".ps1",
    ".proto", ".graphql", ".properties"
}
DEFAULT_SECRET_PARTS = {
    ".env", "secret", "credential", "private_key", "id_rsa", "keystore",
    "truststore", "password"
}

@dataclass
class Settings:
    repository: Path
    output: Path = Path("output")
    database: Path = Path(".rie/rie.db")
    excluded_dirs: set[str] = field(default_factory=lambda: set(DEFAULT_EXCLUDED_DIRS))
    max_file_bytes: int = 2_000_000
    include_hidden: bool = False
    git_commit: str | None = None
    branch: str | None = None

    def normalize(self):
        self.repository = Path(self.repository).resolve()
        self.output = Path(self.output).resolve()
        self.database = Path(self.database).resolve()
        return self
