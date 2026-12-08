"""Provision the optional standard-demo estate admin (S-19 D18-D21).

Load .env first, then run from the repository root. The existing loader is unchanged.
This command refuses non-demo/non-fake settings and nonstandard identities/layouts.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import seed  # noqa: E402


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def main(argv=None) -> int:
    try:
        _Parser(description=__doc__.splitlines()[0]).parse_args(argv)
        user_id = seed.provision_demo_admin()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"ADMIN user_id={user_id}")
    print("Admin communities: Mountain Ridge, Pine Hollow")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
