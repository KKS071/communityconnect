"""Rerun the characterization tests (handout 5a/5b) with a clean database for every test.

Why: the 5b after-run (evidence/final/characterization-after.txt, Entry 112) ran all 107 tests
against one live backend with no reset between them. `resetStore()` is a no-op since the swap
(data lives on the server, S-1 D12), so most tests saw rows left by earlier tests and failed in
setup (409 "Schedule already exists", extra rows in lists). This script gives every test the
state v0 gave it: the demo people, communities, units and Mountain Ridge dues, and nothing else.

What it does, without changing any test or application file:
  1. Starts one backend (uvicorn) on --port, pointed at a dedicated schema (--schema, which must
     start with "char5b_"), with the fake processor and demo mode on, as in the 5b run.
  2. Lists the tests in tests/characterization/data.characterization.test.js (`vitest list`).
  3. For each test: drops and recreates that schema, seeds it with the same rows as the first
     half of scripts/load_demo_data.py (ids 1..8, units 1..5, as web/src/demo.js expects), then
     runs that one test alone (`vitest run -t`) and checks that exactly one test ran.
  4. Prints each run's raw vitest output, then a summary of every test (PASS or FAIL).
  5. Stops the backend and drops the schema.

Run from the repository root, with the database running (make db) and Node 22+ on PATH:

    .venv/bin/python scripts/characterization_isolated.py > characterization-isolated.txt

Database: COMMUNITYCONNECT_DATABASE_URL from the environment, else the app default
(app/settings.py). The script does not read .env. It never touches the public schema, and it
refuses any schema name that does not start with "char5b_".

Exit code: 0 if every test passed, 1 if any test failed, 2 on a setup error (the backend did
not start, a test name matched no test or more than one, and so on).
"""

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST_FILE = "tests/characterization/data.characterization.test.js"
SCHEMA_RULE = re.compile(r"char5b_[a-z0-9_]+")


class SetupError(Exception):
    """The rerun could not be carried out as described; no result is reported."""


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--schema", default="char5b_isolated",
                        help='dedicated schema, dropped and recreated per test (must start with "char5b_")')
    parser.add_argument("--port", type=int, default=8010, help="port for the backend (default 8010, as in 5b)")
    parser.add_argument("--npx", default=os.environ.get("NPX", "npx"), help="npx command (or set NPX)")
    parser.add_argument("--only", help="run only tests whose full name contains this text")
    args = parser.parse_args(argv)
    if not SCHEMA_RULE.fullmatch(args.schema):
        parser.error(f'--schema must match {SCHEMA_RULE.pattern}; got {args.schema!r}')
    return args


# --------------------------------------------------------------------------- database

def configure_app(schema: str):
    """Point app.settings at the dedicated schema before any app module connects."""
    os.environ["COMMUNITYCONNECT_DB_SCHEMA"] = schema
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from app import settings  # noqa: PLC0415
    settings.DATABASE_SCHEMA = schema
    return settings


def drop_schema(settings, schema: str) -> None:
    """Drop the dedicated schema. Guarded twice: the name rule and the public check."""
    import psycopg  # noqa: PLC0415
    from psycopg import sql  # noqa: PLC0415

    if not SCHEMA_RULE.fullmatch(schema) or schema == "public":
        raise SetupError(f"refusing to drop schema {schema!r}")
    with psycopg.connect(settings.DATABASE_URL, autocommit=True) as conn:
        conn.execute(sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(schema)))


def reset_and_seed(settings, schema: str) -> None:
    """A clean schema holding only what v0's demo store held at the start of a test."""
    from app import db, seed  # noqa: PLC0415
    from scripts import load_demo_data as demo  # noqa: PLC0415

    drop_schema(settings, schema)
    db.init_db()
    communities = {key: seed.create_community(name) for key, name in demo.COMMUNITIES.items()}
    seed.set_dues(communities["MR"], demo.DUES_CENTS)
    units = {(key, label): seed.create_unit(communities[key], label)
             for key, labels in demo.UNITS.items() for label in labels}
    users = {name: seed.create_user() for name in demo.USERS}
    for name, key, role, label in demo.MEMBERSHIPS:
        seed.add_membership(users[name], communities[key], role,
                            units[(key, label)] if label else None)
    # The tests hard-code these ids (web/src/demo.js); stop if the seed did not produce them.
    expected_users = {name: i for i, name in enumerate(demo.USERS, start=1)}
    if users != expected_users or sorted(units.values()) != [1, 2, 3, 4, 5] \
            or sorted(communities.values()) != [1, 2, 3]:
        raise SetupError(f"seeded ids differ from web/src/demo.js: users={users} units={units}")


# --------------------------------------------------------------------------- backend

def port_is_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


def start_backend(schema: str, port: int) -> subprocess.Popen:
    if not port_is_free(port):
        raise SetupError(f"port {port} is already in use; pass --port")
    env = dict(os.environ,
               COMMUNITYCONNECT_DB_SCHEMA=schema,
               COMMUNITYCONNECT_PROCESSOR="fake",
               COMMUNITYCONNECT_DEMO_MODE="true")
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1",
         "--port", str(port), "--log-level", "warning"],
        cwd=ROOT, env=env)
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise SetupError(f"the backend exited with code {proc.returncode}")
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/openapi.json", timeout=2):
                return proc
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            time.sleep(0.5)
    proc.terminate()
    raise SetupError("the backend did not answer within 30 seconds")


def stop_backend(proc: subprocess.Popen | None) -> None:
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


# --------------------------------------------------------------------------- vitest

def vitest_env(port: int) -> dict:
    return dict(os.environ, CHARACTERIZATION="1", VITE_API_BASE=f"http://127.0.0.1:{port}")


def list_tests(npx: str, port: int) -> list[str]:
    """Full names ("describe > test") of the tests in TEST_FILE, in file order."""
    out = subprocess.run([npx, "vitest", "list", TEST_FILE, "--json"], cwd=ROOT,
                         env=vitest_env(port), capture_output=True, text=True)
    if out.returncode != 0:
        raise SetupError(f"vitest list failed:\n{out.stdout}\n{out.stderr}")
    start = out.stdout.find("[")
    try:
        entries = json.loads(out.stdout[start:])
    except (ValueError, IndexError) as exc:
        raise SetupError(f"could not parse vitest list output:\n{out.stdout}") from exc
    names = [e["name"] for e in entries]
    if len(names) != len(set(names)):
        raise SetupError("two tests share a full name; -t could not tell them apart")
    return names


def name_pattern(full_name: str) -> str:
    """An anchored -t pattern for one test, whichever separator vitest uses (" > " or " ")."""
    parts = full_name.split(" > ")
    return "^" + "(?: > | )".join(re.escape(p) for p in parts) + "$"


def run_one(npx: str, port: int, full_name: str) -> tuple[str, str]:
    """Run one test alone; return (PASS or FAIL, raw output). Exactly one test must run."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.json"
        out = subprocess.run(
            [npx, "vitest", "run", TEST_FILE, "-t", name_pattern(full_name),
             "--reporter=default", "--reporter=json", f"--outputFile.json={report}"],
            cwd=ROOT, env=vitest_env(port), capture_output=True, text=True)
        raw = out.stdout + out.stderr
        if not report.exists():
            raise SetupError(f"no JSON report for {full_name!r}:\n{raw}")
        results = [r for f in json.loads(report.read_text())["testResults"]
                   for r in f["assertionResults"] if r["status"] in ("passed", "failed")]
    if len(results) != 1:
        raise SetupError(f"{len(results)} tests ran for {full_name!r}, expected exactly 1:\n{raw}")
    return ("PASS" if results[0]["status"] == "passed" else "FAIL"), raw


# --------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    settings = configure_app(args.schema)
    backend = None
    summary: list[tuple[str, str]] = []
    try:
        reset_and_seed(settings, args.schema)  # the backend's create_app() needs the schema
        backend = start_backend(args.schema, args.port)
        names = list_tests(args.npx, args.port)
        if args.only:
            names = [n for n in names if args.only in n]
        print(f"# characterization_isolated: {len(names)} tests, schema {args.schema}, "
              f"port {args.port}, clean demo schema before each test", flush=True)
        for i, name in enumerate(names, start=1):
            reset_and_seed(settings, args.schema)
            verdict, raw = run_one(args.npx, args.port, name)
            summary.append((verdict, name))
            print(f"\n===== [{i}/{len(names)}] {verdict}  {name}\n{raw}", flush=True)
            print(f"[{i}/{len(names)}] {verdict}  {name}", file=sys.stderr, flush=True)
    except SetupError as exc:
        print(f"SETUP ERROR: {exc}", file=sys.stderr)
        return 2
    finally:
        stop_backend(backend)
        try:
            drop_schema(settings, args.schema)
        except Exception as exc:  # noqa: BLE001 - report, do not hide the main result
            print(f"could not drop schema {args.schema}: {exc}", file=sys.stderr)

    failed = [n for v, n in summary if v == "FAIL"]
    print("\n===== SUMMARY")
    for verdict, name in summary:
        print(f"{verdict}  {name}")
    print(f"\nTests: {len(summary) - len(failed)} passed, {len(failed)} failed ({len(summary)})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
