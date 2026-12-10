import ast
import subprocess
import sys
from pathlib import Path


def ui_path(path):
    return path.parts[0] == "pages" or (
        path.parts[0] == "tests" and path.parts[:2] != ("tests", "api")
    )


def sleep_calls(tree):
    time_modules = {"time"}
    sleep_names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            time_modules.update(
                alias.asname or alias.name for alias in node.names if alias.name == "time"
            )
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == "time":
            sleep_names.update(
                alias.asname or alias.name for alias in node.names if alias.name == "sleep"
            )
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        function = node.func
        if isinstance(function, ast.Name) and function.id in sleep_names:
            yield node.lineno
        if (
            isinstance(function, ast.Attribute)
            and function.attr == "sleep"
            and isinstance(function.value, ast.Name)
            and function.value.id in time_modules
        ):
            yield node.lineno


def main(paths):
    paths = sorted({Path(filename) for filename in paths})
    if not paths:
        return 0
    lint = subprocess.run(
        [
            sys.executable, "-m", "ruff", "check", "--isolated", "--no-cache",
            "--select", "E4,E7,E9,F", "--", *paths,
        ],
        check=False,
    )
    failed = lint.returncode != 0
    for path in paths:
        if not ui_path(path):
            continue
        try:
            tree = ast.parse(path.read_bytes(), filename=str(path))
        except (OSError, SyntaxError, ValueError):
            print(f"{path}: не вдалося розібрати Python", file=sys.stderr)
            failed = True
            continue
        for line in sorted(set(sleep_calls(tree))):
            print(f"{path}:{line}: використовуй явне очікування замість time.sleep()", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
