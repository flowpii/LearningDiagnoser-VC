# backend/agents/coach/prompts.py
# Coach（学习执行）的阶段定义与引导文案（纯模板，不调用 LLM）。
# 《学习观》第 34 章「继承模型」：正确使用学习材料在脑中重建知识；
# 下上维度决定编排顺序——bottom_up 例规编排（先看例子再归纳规则），top_down 规例编排（先看规则再配例子）。

# 五阶段固定顺序：定向 → 示范 → 练习 → 变式 → 反馈
PHASES: tuple[tuple[str, str], ...] = (
    ("orient", "定向"),
    ("demonstrate", "示范"),
    ("practice", "练习"),
    ("variant", "变式"),
    ("feedback", "反馈"),
)
PHASE_LABELS = dict(PHASES)

# 材料类型分层：「规」类（上层/因素/关系/性质）与「例」类（下料/正例/负例/对比例组）
UPPER_TYPES = frozenset({"upper", "factor", "relation", "property"})
LOWER_TYPES = frozenset({"lower", "positive", "negative", "contrast"})
VERIFY_TYPES = frozenset({"verify"})


def orient_instruction(submodel: dict, direction: str) -> str:
    """定向阶段提示：bottom_up 先看例子，top_down 先看规则。"""
    name = submodel.get("name") or submodel.get("id")
    if direction == "top_down":
        return (
            f"先看「{name}」的上层规则 / 判据，明确要建立什么模型；"
            "再用例子去核对这条规则，避免只背结论句。"
        )
    return (
        f"先看「{name}」的具体例子，从例子里归纳规律；"
        "这一步只感知现象，不急着背规则，注意每个例子的因果。"
    )


def practice_instruction() -> str:
    return "独立做一次练习：先写出你的推测过程（依据什么判断），再对照材料核对。"


def variant_instruction() -> str:
    return "换一个情境或参数再看一次：判断是否会误用、是否只是记住了原例子的表述。"


def feedback_instruction(submodel: dict) -> str:  # noqa: ANN001
    return (
        "合上材料，用自己的话口述「输入内涵 / 输出内涵 / 映射规律」三个表述"
        "（判别模型用固定格式）；说不清的地方标记出来，回到对应阶段重看。"
    )
