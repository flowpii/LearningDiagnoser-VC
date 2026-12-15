"""用真实 DeepSeek 跑一次 Architect，打印靶图与校验结果。

用法：
    python scripts/run_architect_live.py ["知识点描述"]

凭据来源（任选其一，源码里一律不写 key）：
    1) 项目根建 .env，写一行 DEEPSEEK_API_KEY=sk-...（.env 已被 .gitignore 忽略）
    2) PowerShell: setx DEEPSEEK_API_KEY "sk-..." 后重开终端
    3) PyCharm 运行配置 → Environment variables

退出码：0 靶图通过 R0–R7；1 生成但未通过（draft/degraded）；2 缺凭据或连接失败。
"""
import asyncio
import json
import sys
from pathlib import Path

from learningdiagnoser.agents.architect import Architect, Request
from learningdiagnoser.core.env import load_dotenv
from learningdiagnoser.core.exceptions import LlmError
from learningdiagnoser.core.live import DeepSeekLlm

ROOT = Path(__file__).parent.parent


def explain_missing_key(detail: str) -> None:
    print(f"无法启动：{detail}", file=sys.stderr)
    print(
        "请配置凭据（三选一，源码里不要写 key）：\n"
        f"  1) {ROOT / '.env'} 里写一行 DEEPSEEK_API_KEY=sk-...（行首不能有 #）\n"
        '  2) PowerShell: setx DEEPSEEK_API_KEY "sk-..." 然后重开终端\n'
        "  3) PyCharm 运行配置 → Environment variables 里填 DEEPSEEK_API_KEY",
        file=sys.stderr,
    )


async def main(argv: list[str]) -> int:
    added = load_dotenv(ROOT / ".env")
    if added:
        print(f"已从 .env 读取：{', '.join(sorted(added))}")

    try:
        llm = DeepSeekLlm()
    except RuntimeError as exc:
        explain_missing_key(str(exc))
        return 2

    knowledge = argv[0] if argv else "Hybrid 召回与单路向量召回的区别"
    try:
        result = await Architect(llm).build(
            Request(knowledge=knowledge, learner_profile={"level": "初学"})
        )
    except LlmError as exc:
        print(f"调用失败：{exc}", file=sys.stderr)
        return 2

    print(f"status={result.status}  semantic_attempts={result.semantic_attempts}"
          f"  transport_attempts={result.transport_attempts}")
    for issue in result.issues:
        print(f"  {issue.rule}:{issue.code} {issue.path} {issue.message}")
    for warning in result.warnings:
        print(f"  ! {warning}")
    print(json.dumps(result.graph, ensure_ascii=False, indent=2)[:4000])
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1:])))
