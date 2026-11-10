"""Check that this laptop is ready for the training.

Run with: uv run python scripts/check_setup.py
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "disruptions-2025.csv"
EXPECTED_FAILED_TESTS = 1


def version_of(tool: str) -> str | None:
    """Return the first line of `<tool> --version`, or None when the tool is missing."""
    path = shutil.which(tool)
    if path is None:
        return None
    result = subprocess.run([path, "--version"], capture_output=True, text=True)
    lines = (result.stdout or result.stderr).strip().splitlines()
    return lines[0] if lines else "found"


def run_tests() -> tuple[int, int]:
    """Run the tests and return how many passed and how many failed."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    summary = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""
    passed = re.search(r"(\d+) passed", summary)
    failed = re.search(r"(\d+) failed", summary)
    return (int(passed.group(1)) if passed else 0, int(failed.group(1)) if failed else 0)


def main() -> int:
    ci = "--ci" in sys.argv
    problems = []

    print(f"Python       ok   {sys.version.split()[0]}")

    for tool, name, needed in [("git", "git", True), ("claude", "Claude Code", not ci)]:
        version = version_of(tool)
        if version:
            print(f"{name:<12} ok   {version}")
        elif needed:
            print(f"{name:<12} MISSING")
            problems.append(f"{name} is not installed, or this terminal cannot find it.")
        else:
            print(f"{name:<12} skipped")

    if DATA_FILE.exists():
        rows = sum(1 for _ in DATA_FILE.open(encoding="utf-8")) - 1
        print(f"{'Data':<12} ok   {rows} rows")
    else:
        print(f"{'Data':<12} MISSING")
        problems.append(f"The data file is missing: {DATA_FILE}")

    passed, failed = run_tests()
    if passed > 0 and failed == EXPECTED_FAILED_TESTS:
        print(f"{'Tests':<12} ok   {passed} passed, {failed} failed")
    else:
        print(f"{'Tests':<12} UNEXPECTED   {passed} passed, {failed} failed")
        problems.append(
            f"Expected {EXPECTED_FAILED_TESTS} failed test(s) on this branch, got {failed}."
        )

    print()
    if problems:
        print("Not ready yet:")
        for problem in problems:
            print(f"  - {problem}")
        print("See the README, or ask your trainer.")
        return 1
    print("Your setup works.")
    if EXPECTED_FAILED_TESTS:
        print(f"{EXPECTED_FAILED_TESTS} failed test is expected here: you fix it during the training.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
