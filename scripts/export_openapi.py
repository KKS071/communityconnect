"""Export the API's OpenAPI document to docs/openapi.json (backend plan task 12; handout 2b;
docs/backend-design.md section 7: exported after the last contract change).

    python scripts/export_openapi.py              # or: make openapi
    python scripts/export_openapi.py --check      # exit 1 if docs/openapi.json is out of date

The document is built with DEMO_MODE on, so the exported contract includes POST /payment-runs
(S-6 D36); the setting is restored afterwards. The output is stable (sorted keys, two-space
indent, trailing newline) so it diffs cleanly. create_app() needs the database the settings name.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:  # run as a script from the repository root
    sys.path.insert(0, str(ROOT))

DEFAULT_OUTPUT = ROOT / "docs" / "openapi.json"


def build() -> dict:
    """The OpenAPI document of create_app() with DEMO_MODE on, restored afterwards."""
    from app import settings
    from app.main import create_app

    previous = getattr(settings, "DEMO_MODE", False)
    settings.DEMO_MODE = True
    try:
        return create_app().openapi()
    finally:
        settings.DEMO_MODE = previous


def render(doc: dict) -> str:
    return json.dumps(doc, indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="file to write or check")
    parser.add_argument("--check", action="store_true",
                        help="only check that the file is up to date; never write")
    args = parser.parse_args(argv)
    output = Path(args.output)
    text = render(build())
    if args.check:
        if not output.is_file() or output.read_text() != text:
            print(f"{output} is out of date; run `make openapi`.", file=sys.stderr)
            return 1
        return 0
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text)
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
