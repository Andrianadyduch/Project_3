import ast
import re
import sys
from pathlib import Path


SECRET_NAME = re.compile(
    r"(?:^|_)(?:api_?keys?|tokens?|passwords?|passwd|pwd|client_secret|authorization)(?:_|$)",
    re.IGNORECASE,
)
SECRET_VALUE = re.compile(
    r"^(?:(?:Bearer|Basic)\s+\S+|(?:AKIA|ASIA)[A-Z0-9]{16}|"
    r"(?:gh[pousr]_|github_pat_|xox[baprs]-|sk-(?:proj-)?|sk_live_)[A-Za-z0-9_-]{12,})$",
    re.IGNORECASE,
)
DEMO_LOGINS = {
    "conftest.py": {("standard_user", "secret_sauce")},
    "tests/test_login.py": {
        ("standard_user", "secret_sauce"),
        ("locked_out_user", "secret_sauce"),
        ("standard_user", "wrong_password"),  # Existing negative test input.
    },
}


def literal(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bytes):
            return node.value.decode("utf-8", errors="replace")
        if isinstance(node.value, str):
            return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = literal(node.left), literal(node.right)
        if left is not None and right is not None:
            return left + right
    return None


def named_secret(name, node):
    if not name:
        return False
    snake_name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    value = literal(node)
    return bool(SECRET_NAME.search(snake_name.replace("-", "_")) and value and value.strip())


def target_name(target):
    if isinstance(target, ast.Name):
        return target.id
    if isinstance(target, ast.Attribute):
        return target.attr
    if isinstance(target, ast.Subscript):
        return literal(target.slice)
    return None


def hardcoded_login(call, path):
    function = call.func
    if not isinstance(function, ast.Attribute) or function.attr != "login" or len(call.args) < 2:
        return False
    user, password = map(literal, call.args[:2])
    if not password or not password.strip():
        return False
    is_demo_receiver = isinstance(function.value, ast.Name) and function.value.id == "login_page"
    return not (is_demo_receiver and (user, password) in DEMO_LOGINS.get(path, ()))


def findings(tree, path):
    lines = set()
    for node in ast.walk(tree):
        suspicious = False
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            targets = node.targets if isinstance(node, ast.Assign) else (node.target,)
            suspicious = any(named_secret(target_name(target), node.value) for target in targets)
        elif isinstance(node, ast.Dict):
            suspicious = any(named_secret(literal(key), value) for key, value in zip(node.keys, node.values))
        elif isinstance(node, ast.keyword):
            suspicious = named_secret(node.arg, node.value)
        elif isinstance(node, ast.arguments):
            positional = node.posonlyargs + node.args
            defaults = list(zip(reversed(positional), reversed(node.defaults)))
            defaults.extend(zip(node.kwonlyargs, node.kw_defaults))
            lines.update(value.lineno for arg, value in defaults if named_secret(arg.arg, value))
        elif isinstance(node, ast.Call):
            suspicious = hardcoded_login(node, path)
        elif isinstance(node, (ast.Constant, ast.BinOp)):
            value = literal(node)
            suspicious = bool(value and SECRET_VALUE.fullmatch(value))
        if suspicious:
            lines.add(node.lineno)
    return sorted(lines)


def main(paths):
    failed = False
    for filename in sorted(set(paths)):
        path = Path(filename)
        try:
            tree = ast.parse(path.read_bytes(), filename=str(path))
        except SyntaxError as error:
            print(f"{path}:{error.lineno or 1}: не вдалося розібрати Python", file=sys.stderr)
            failed = True
            continue
        except (OSError, ValueError):
            print(f"{path}: не вдалося прочитати або розібрати файл", file=sys.stderr)
            failed = True
            continue
        for line in findings(tree, path.as_posix()):
            print(f"{path}:{line}: можливий захардкоджений секрет", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
