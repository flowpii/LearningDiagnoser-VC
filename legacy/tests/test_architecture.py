"""架构约束：分层依赖只能单向，且可执行入口限定在白名单内。

依赖方向（P0 约定）：agents → validators → schema → core；eval → schema；cli 可依赖全部。
"""
from __future__ import annotations

import ast
from pathlib import Path

SRC = Path(__file__).parent.parent / "src" / "learningdiagnoser"
TESTS = Path(__file__).parent
ROOT_PACKAGE = "learningdiagnoser"

ALLOWED = {
    "core": set(),
    "schema": {"core"},
    "validators": {"core", "schema"},
    "agents": {"core", "schema", "validators"},
    "eval": {"core", "schema"},
    "cli": {"core", "schema", "validators", "agents", "eval"},
}

# 允许带 `__main__` 守卫的模块（相对 src/learningdiagnoser 与 tests/）：
# cli.py 是产品入口，eval/metrics.py 是需要独立跑评测的命令行契约；其余模块一律不许自带入口
EXECUTABLE = {"cli.py", "eval/metrics.py"}


def _python_files(directory: Path) -> list[Path]:
    return sorted(p for p in directory.rglob("*.py") if "__pycache__" not in p.parts)


def _layer_files(layer: str) -> list[Path]:
    package = SRC / layer
    if package.is_dir():
        return _python_files(package)
    module_file = SRC / f"{layer}.py"
    return [module_file] if module_file.is_file() else []


def _imported_modules(tree: ast.AST) -> list[str]:
    modules: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if base == ROOT_PACKAGE:
                modules.extend(f"{base}.{alias.name}" for alias in node.names)
            elif base:
                modules.append(base)
    return modules


def _layer_of(module: str) -> str | None:
    if not module.startswith(f"{ROOT_PACKAGE}."):
        return None
    parts = module.split(".")
    return parts[1] if len(parts) > 1 else None


def find_violations() -> list[str]:
    """返回 "文件名 -> 目标层" 形式的反向依赖清单。"""
    problems: list[str] = []
    for layer, allowed in ALLOWED.items():
        for path in _layer_files(layer):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for module in _imported_modules(tree):
                target = _layer_of(module)
                if target is None or target == layer or target in allowed:
                    continue
                problems.append(f"{path.relative_to(SRC)} -> {target}")
    return problems


def _qualified(path: Path) -> str:
    """把 src/ 与 tests/ 下的路径统一成斜杠相对路径，便于写白名单。"""
    for root, prefix in ((SRC, ""), (TESTS, "tests/")):
        try:
            return prefix + path.relative_to(root).as_posix()
        except ValueError:
            continue
    return path.as_posix()


def has_main_guard(tree: ast.AST) -> bool:
    """只认 `__name__ == "__main__"` 这个比较节点，不误伤文档里提到的同名字符串。"""
    for node in ast.walk(tree):
        if not isinstance(node, ast.Compare):
            continue
        left = node.left
        if not (isinstance(left, ast.Name) and left.id == "__name__"):
            continue
        for comparator in node.comparators:
            if isinstance(comparator, ast.Constant) and comparator.value == "__main__":
                return True
    return False


def test_layer_dependencies_are_one_way():
    problems = find_violations()
    assert problems == [], "出现反向依赖：\n" + "\n".join(problems)


def test_every_layer_is_declared():
    dirs = {p.name for p in SRC.iterdir() if p.is_dir() and not p.name.startswith("__")}
    assert dirs == set(ALLOWED) - {"cli"}, "新增或删除分层目录后必须同步更新 ALLOWED"
    assert (SRC / "cli.py").is_file()


def test_only_declared_modules_are_executable():
    executables = sorted(
        _qualified(path)
        for path in _python_files(SRC) + _python_files(TESTS)
        if has_main_guard(ast.parse(path.read_text(encoding="utf-8")))
    )
    assert executables == sorted(EXECUTABLE), f"可执行模块超出白名单，实际：{executables}"
