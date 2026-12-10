import os
import subprocess
import sys
from pathlib import Path


def test_file(path):
    return path.parts[0] == "tests" and path.name.startswith("test_") and path.suffix == ".py"


def affects_suite(path):
    return (
        path.name in {"conftest.py", "pytest.ini"}
        or (
            path.suffix == ".py"
            and path.parts[0] in {"pages", "tests", "utils"}
            and not test_file(path)
        )
    )


def staged_deletions():
    # pre-commit supplies existing files only. Treat renames as deletion and addition.
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=D", "-z", "--"],
        stdout=subprocess.PIPE,
        check=True,
    )
    return {Path(os.fsdecode(name)) for name in result.stdout.split(b"\0") if name}


def main(paths):
    changed = {Path(filename) for filename in paths}
    try:
        removed = staged_deletions()
    except subprocess.CalledProcessError:
        return 1
    all_tests = any(affects_suite(path) for path in changed | removed)
    selected = sorted(path for path in changed if test_file(path) and path.is_file())
    if not all_tests and not selected:
        print("Немає змінених тестів для запуску.", flush=True)
        return 0

    targets = [] if all_tests else [str(path) for path in selected]
    scope = "весь набір" if all_tests else ", ".join(targets)
    print(f"Pytest запускає {scope}.", flush=True)
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-o", "addopts=", *targets],
        check=False,
    ).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
