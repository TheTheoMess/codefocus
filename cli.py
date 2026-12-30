import argparse
import sys
import json
import time
from pathlib import Path
from graph import build_graph
from context import init_context

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CodeFocus: AST Call-Graph & Context Extractor")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. index <repo>
    index_parser = subparsers.add_parser("index", help="Index a repository and save JSON call-graph files")
    index_parser.add_argument("repo", help="Path to the target repository")

    # 2. context <repo> --budget N
    ctx_parser = subparsers.add_parser("context", help="Extract function context into context.md")
    ctx_parser.add_argument("repo", help="Path to the target repository")
    ctx_parser.add_argument("--budget", type=int, default=4000, help="Token budget (default: 4000)")

    # 3. f <repo> <id> --budget N
    f_parser = subparsers.add_parser("f", help="Extract function context into context.md") 
    f_parser.add_argument("repo", help="Path to the target repository")
    f_parser.add_argument("id", help="Function ID e.g. ./<repo>/<file>::<class(if it exists)>::<function>")
    f_parser.add_argument("--budget", type=int, default=4000, help="Token budget (default: 4000)")

    args = parser.parse_args()

    if args.command == "index":
        start = time.perf_counter()

        build_graph(args.repo)
        with open("fstash.json", "r", encoding="utf-8") as f:
            fstash = json.load(f)
        with open("callees.json", "r", encoding="utf-8") as f:
            callees = json.load(f)
        files_count = len({k.split("::")[0] for k in fstash})
        classes_count = sum(1 for v in fstash.values() if v[0] is None)
        funcs_count = sum(1 for v in fstash.values() if v[0] is not None)
        edges_count = sum(len(v) for v in callees.values())

        end = time.perf_counter()

        print(f"Indexed {files_count} files | {classes_count} classes | {funcs_count} functions | {edges_count} call edges.","\n")
        print(f"Time Taken: {(end-start):.4f}s")

    elif args.command == "context":
        start = time.perf_counter()

        build_graph(args.repo)
        with open("fstash.json", "r", encoding="utf-8") as f:
            fstash = json.load(f)
        with open("callees.json", "r", encoding="utf-8") as f:
            callees = json.load(f)
        files_count = len({k.split("::")[0] for k in fstash})
        classes_count = sum(1 for v in fstash.values() if v[0] is None)
        funcs_count = sum(1 for v in fstash.values() if v[0] is not None)
        edges_count = sum(len(v) for v in callees.values())

        print(f"Indexed {files_count} files | {classes_count} classes | {funcs_count} functions | {edges_count} call edges.")

        if not Path("fstash.json").exists():
            print("Error: Index not found. Run 'python cli.py index <repo>' first.")
            sys.exit(1)

        init_context(args.repo, args.budget)

        end = time.perf_counter()

        print("Context written to context.md","\n")
        print(f"Time Taken: {(end-start):.4f}s")

    elif args.command == "f":
        start = time.perf_counter()

        build_graph(args.repo)
        with open("fstash.json", "r", encoding="utf-8") as f:
            fstash = json.load(f)
        with open("callees.json", "r", encoding="utf-8") as f:
            callees = json.load(f)
        files_count = len({k.split("::")[0] for k in fstash})
        classes_count = sum(1 for v in fstash.values() if v[0] is None)
        funcs_count = sum(1 for v in fstash.values() if v[0] is not None)
        edges_count = sum(len(v) for v in callees.values())

        print(f"Indexed {files_count} files | {classes_count} classes | {funcs_count} functions | {edges_count} call edges.")

        if not Path("fstash.json").exists():
            print("Error: Index not found. Round 'python cli.py index <repo>' first.")
            sys.exit(1)

        fstash = {}
        with open("fstash.json","r",encoding="utf-8") as f:
            fstash = json.load(f)
        if not fstash.get(args.id, False):
            print("No such function found. Please make sure the right codebase is mapped.")
            sys.exit(1)

        init_context(args.repo, args.budget, args.id)

        end = time.perf_counter()

        print("Context written to context.md","\n")
        print(f"Time Taken: {(end-start):.4f}s")
