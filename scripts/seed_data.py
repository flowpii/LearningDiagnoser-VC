# scripts/seed_data.py — 灌入测试账号（学诊版）
# 运行：python scripts/seed_data.py
# 账号：learner / learner@example.com / Learner@123456（下同规律）
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env.local")

from backend.db.seed import SEED_USERS, seed_users  # noqa: E402
from backend.dependencies import engine  # noqa: E402


async def main() -> None:
    inserted = await seed_users()
    print(f"新增 {inserted} 个账号（幂等，已存在则跳过）")
    for username, email, _pw, role in SEED_USERS:
        print(f"  - {role:8s} {email}")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
