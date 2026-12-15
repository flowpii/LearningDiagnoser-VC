"""极简 .env 读取：本地开发放凭据用，不引第三方依赖。

为什么不自动加载：测试要断言「没有凭据就必须报错」，若 config 一导入就读 .env，
本机存在 .env 时这条断言会失真。由入口（scripts / cli）显式调用 load_dotenv()。
"""
from __future__ import annotations

import os
from pathlib import Path

DEFAULT_PATH = Path(".env")


def parse_dotenv(text: str) -> dict[str, str]:
    """解析 KEY=VALUE；忽略空行、# 注释与不含 = 的行，去掉成对引号。"""
    pairs: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, _, value = line.partition("=")
        name = name.strip()
        if not name:
            continue
        pairs[name] = value.strip().strip('"').strip("'")
    return pairs


def load_dotenv(path: str | Path = DEFAULT_PATH) -> dict[str, str]:
    """把 .env 灌进 os.environ；已存在的键不覆盖，返回本次真正新增的键值。"""
    target = Path(path)
    if not target.is_file():
        return {}
    added: dict[str, str] = {}
    for name, value in parse_dotenv(target.read_text(encoding="utf-8")).items():
        if name in os.environ:
            continue
        os.environ[name] = value
        added[name] = value
    return added
