# tests/conftest.py
# 确保项目根目录在 sys.path 中（backend 包可直接 import）。
import os
import sys
from pathlib import Path

# 测试环境标记：数据库引擎改用 NullPool，避免跨 pytest 事件循环复用 asyncpg 连接。
os.environ.setdefault("APP_ENV", "test")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
