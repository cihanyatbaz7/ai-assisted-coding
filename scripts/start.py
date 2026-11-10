"""Go to the start of an exercise.

Run with: uv run python scripts/start.py 2

It first gets the start of that exercise. If that works, it saves your own
work as a commit on the branch you are on, and switches to the start.
If it cannot get the start, it changes nothing.
"""

import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [os.environ.get("EXERCISE_SOURCE", ""), "https://github.com/cihanyatbaz7/ai-assisted-coding-sheets"]
EXERCISES = ("2", "3", "4")
NETWORK_ERRORS = (
    "could not resolve host",
    "failed to connect",
    "timed out",
    "network is unreachable",
    "connection refused",
    "connection reset",
)


def git(*args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run(["git", *args], cwd=ROOT, env=env, capture_output=True, text=True)


def first_error(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    fatal = [line for line in lines if line.startswith("fatal:")]
    return (fatal or lines or ["no message from git"])[0]


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in EXERCISES:
        print("Use it like this: uv run python scripts/start.py 2   (or 3, or 4)")
        return 1
    number = sys.argv[1]
    branch = f"exercise-{number}"

    errors = []
    for source in SOURCES:
        if not source:
            continue
        fetched = git("fetch", "-q", source, branch)
        if fetched.returncode == 0:
            break
        errors.append((source, first_error(fetched.stderr)))
    else:
        print(f"Could not get the start of exercise {number}. Nothing was changed.")
        if any(word in message.lower() for _, message in errors for word in NETWORK_ERRORS):
            print("It looks like there is no internet connection. Check it, then run this command again.")
        else:
            print("The exercises were not found where this script looks for them.")
        print("Do not go on with the exercise: it needs this start. Ask your trainer.")
        print()
        print("For the trainer:")
        for source, message in errors:
            print(f"  {source}: {message}")
        return 1
    start = git("rev-parse", "FETCH_HEAD").stdout.strip()

    git("add", "-A")
    if git("status", "--porcelain").stdout.strip():
        saved = git(
            "-c", "user.name=participant", "-c", "user.email=participant@example.com",
            "commit", "-q", "-m", f"My work before exercise {number}",
        )
        if saved.returncode != 0:
            print("Could not save your work:")
            print(saved.stderr.strip())
            return 1
        print(f"Saved your work as a commit on the branch {git('branch', '--show-current').stdout.strip()}.")

    existing = git("rev-parse", "-q", "--verify", f"refs/heads/{branch}")
    if existing.returncode == 0 and existing.stdout.strip() != start:
        keep = f"my-{branch}-{time.strftime('%H%M%S')}"
        git("branch", keep, branch)
        print(f"You already had a branch {branch}. Your version is kept as {keep}.")

    switched = git("switch", "-q", "-C", branch, start)
    if switched.returncode != 0:
        print(switched.stderr.strip())
        return 1
    print(f"You are at the start of exercise {number}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
