# tests/conftest.py
# 确保项目根目录在 sys.path 中（backend 包可直接 import）。
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
