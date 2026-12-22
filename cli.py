import argparse
import sys
import json
from pathlib import Path
from graph import build_graph
from context import init_context

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CodeFocus: AST Call-Graph & Context Extractor")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. index <repo>
    index_parser = subparsers.add_parser("index", help="Index a repository and save JSON call-graph files")
    index_parser.add_argument("repo", help="Path to the target repository")

    # 2. context <repo> <id> --budget N
    ctx_parser = subparsers.add_parser("context", help="Extract function context into context.md")
    ctx_parser.add_argument("repo", help="Path to the target repository")
    ctx_parser.add_argument("id", help="Function ID (e.g., ./src/flask/app.py::Flask::wsgi_app)")
    ctx_parser.add_argument("--budget", type=int, default=4000, help="Token budget (default: 4000)")

    args = parser.parse_args()

    if args.command == "index":
        build_graph(args.repo)
        # Load the generated JSONs briefly to print summary stats
        with open("fstash.json", "r", encoding="utf-8") as f:
            fstash = json.load(f)
        with open("callees.json", "r", encoding="utf-8") as f:
            callees = json.load(f)

        files_count = len({k.split("::")[0] for k in fstash})
        classes_count = sum(1 for v in fstash.values() if v[0] is None)
        funcs_count = sum(1 for v in fstash.values() if v[0] is not None)
        edges_count = sum(len(v) for v in callees.values())

        print(f"Indexed {files_count} files | {classes_count} classes | {funcs_count} functions | {edges_count} call edges.")

    elif args.command == "context":
        if not Path("fstash.json").exists():
            print("Error: Index not found. Run 'python cli.py index <repo>' first.")
            sys.exit(1)

        with open("fstash.json", "r", encoding="utf-8") as f:
            fstash = json.load(f)

        if args.id not in fstash:
            print(f"Error: Function ID '{args.id}' not found in fstash.json.")
            sys.exit(1)

        init_context(args.repo, args.id, args.budget)
        print("Context written to context.md")
