"""Opt-in smoke execution for the fixed, repository-authored Batch 02 fixtures.

NOT a sandbox or a runner for uploaded/untrusted JSONL. Ordinary validation never
executes Python/JS snippets. This command imports trusted repository modules and
executes their explicitly registered, standard-library-only fixtures in temporary
working directories. -I and a timeout reduce accidental interference; they are
not a security boundary. Review source before using --trusted-authored.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from build_batch import load_content
from lib.common import REPO_ROOT, now_iso, write_json


def sql_rows(source: str) -> list[list]:
    """Execute complete SQLite statements; return the final result set."""
    connection = sqlite3.connect(":memory:")
    statement = ""
    rows = []
    try:
        for character in source:
            statement += character
            if character == ";" and sqlite3.complete_statement(statement):
                cursor = connection.execute(statement)
                rows = [list(row) for row in cursor.fetchall()] if cursor.description else []
                statement = ""
        if statement.strip():
            cursor = connection.execute(statement)
            rows = [list(row) for row in cursor.fetchall()] if cursor.description else []
        return rows
    finally:
        connection.close()


def run_fixture(fixture: dict) -> dict:
    language, code = fixture["language"], fixture["code"]
    result = {"language": language, "source_sha256": hashlib.sha256(code.encode()).hexdigest()}
    if language == "sql":
        if "rows" not in fixture:
            raise ValueError("SQL fixture requires an independently specified expected result")
        actual = sql_rows(code)
        if actual != fixture["rows"]:
            raise AssertionError(f"SQL rows {actual!r} != {fixture['rows']!r}")
        result["expected_rows_checked"] = len(actual)
        return result
    if language == "python":
        assertions = sum(isinstance(node, ast.Assert) for node in ast.walk(ast.parse(code)))
        if not assertions:
            raise ValueError("Python smoke example must include assertions")
        command = [sys.executable, "-I", "-c", code]
        result["assertion_sites"] = assertions
    elif language == "javascript":
        node = shutil.which("node")
        if not node:
            raise RuntimeError("Node.js is required; missing runtime is not a passing skip")
        if "assert." not in code:
            raise ValueError("JavaScript fixture needs explicit assertions")
        command = [node, "--unhandled-rejections=strict", "-e", code]
    else:
        raise ValueError(f"unsupported trusted fixture language: {language}")
    with tempfile.TemporaryDirectory(prefix="karzo-b02-") as directory:
        completed = subprocess.run(command, cwd=directory, text=True,
                                   capture_output=True, timeout=8)
    if completed.returncode:
        raise AssertionError(completed.stderr[-3000:] or f"exit {completed.returncode}")
    if "stdout" in fixture and completed.stdout != fixture["stdout"]:
        raise AssertionError("unexpected standard output")
    result["returncode"] = completed.returncode
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trusted-authored", action="store_true", required=True,
                        help="I reviewed and trust the fixed repository-authored examples")
    parser.add_argument("--tranche", choices=["t01", "t02"], required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args(argv)
    content = load_content("b02", args.tranche)
    checks, no_fixture = [], []
    for category, items in content.items():
        for number, item in enumerate(items, 1):
            identity = {"category": category, "sequence": number, "group": item["group"]}
            if "_smoke" not in item:
                no_fixture.append(identity)
                continue
            try:
                checks.append({**identity, **run_fixture(item["_smoke"]), "passed": True})
            except Exception as error:
                checks.append({**identity, "passed": False,
                               "error": f"{type(error).__name__}: {error}"})
    failed = sum(not check["passed"] for check in checks)
    report = {
        "generated_at": now_iso(), "batch": "b02", "tranche": args.tranche,
        "records": sum(map(len, content.values())), "executed": len(checks),
        "passed": len(checks) - failed, "failed": failed,
        "by_language": dict(Counter(check.get("language", "failed") for check in checks)),
        "without_executable_fixture": len(no_fixture), "not_executed": no_fixture,
        "scope": "Author-owned example smoke assertions and SQL expected rows only; not exhaustive verification, framework integration, or model evaluation.",
        "checks": checks,
    }
    write_json(args.report, report)
    print(f"b02/{args.tranche}: {len(checks)} executed; {failed} failed; {len(no_fixture)} conceptual records not executed")
    for check in checks:
        if not check["passed"]:
            print(check["group"], check["error"], file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
