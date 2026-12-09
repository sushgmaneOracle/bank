import argparse, json
from pathlib import Path
from .config import Settings
from .engine import run_scan

def main():
    parser = argparse.ArgumentParser(description="Rule-based Repository Intelligence Engine")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="Scan a local Git repository and generate Markdown evidence")
    scan.add_argument("--repo", required=True, help="Local repository path")
    scan.add_argument("--output", default="output", help="Output directory")
    scan.add_argument("--db", default=".rie/rie.db", help="SQLite database path")
    scan.add_argument("--max-file-bytes", type=int, default=2_000_000)
    scan.add_argument("--include-hidden", action="store_true")
    args = parser.parse_args()
    if args.command == "scan":
        settings = Settings(repository=Path(args.repo), output=Path(args.output),
                            database=Path(args.db), max_file_bytes=args.max_file_bytes,
                            include_hidden=args.include_hidden)
        print(json.dumps(run_scan(settings), indent=2))

if __name__ == "__main__":
    main()
