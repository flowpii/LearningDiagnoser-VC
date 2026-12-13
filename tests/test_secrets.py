"""凭据不许出现在源码里：这条测试就是防下一次手滑把 key 写进仓库。

教训：config.py 曾被直接写入明文 DeepSeek key，并且随 git add -A 进了历史。
从此把「源码里不许有密钥」变成可执行断言，而不是靠提交前肉眼过一遍。
"""
import re
from pathlib import Path

import pytest

from learningdiagnoser.core import config

SRC = Path(__file__).parent.parent / "src"
# 只认形如 sk-xxxx 的长串，避免把文档里的 "sk-***" 占位符误判；测试自身不写任何真实 key
KEY_PATTERN = re.compile(r"sk-[A-Za-z0-9_\-]{16,}")


def test_no_credential_in_source():
    offenders = [
        f"{path.relative_to(SRC)}:{lineno}"
        for path in sorted(SRC.rglob("*.py"))
        if "__pycache__" not in path.parts
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if KEY_PATTERN.search(line)
    ]
    assert offenders == [], "源码里出现疑似密钥：" + ", ".join(offenders)


def test_api_key_requires_env(monkeypatch):
    """没有环境变量就必须报错，不能回退到一个写死在仓库里的默认值。"""
    monkeypatch.delenv(config.API_KEY_ENV, raising=False)

    with pytest.raises(RuntimeError, match=config.API_KEY_ENV):
        config.api_key()


def test_api_key_reads_env(monkeypatch):
    monkeypatch.setenv(config.API_KEY_ENV, "placeholder-for-test")

    assert config.api_key() == "placeholder-for-test"


def test_api_key_env_is_a_variable_name_not_the_key():
    """API_KEY_ENV 存的是环境变量的名字。把 key 填这里，程序会去找一个叫 sk-... 的变量，永远取不到。"""
    assert config.API_KEY_ENV == "DEEPSEEK_API_KEY"
    assert not config.API_KEY_ENV.startswith("sk-")


def test_settings_keeps_no_credential_attribute():
    """凭据不挂在 Settings 上：配置对象只放可公开的运行参数。"""
    names = {name for name in dir(config.Settings) if not name.startswith("_")}

    assert not {name for name in names if "KEY" in name.upper() or "SECRET" in name.upper()}
