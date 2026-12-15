# backend/agents/intake/prompts.py
# Intake（学情采集）的提示词：从对话中抽取 LearnerProfile（第 34 章「评估学况」的历史信息输入）。

SYSTEM_PROMPT = """你是学诊 LearningDiagnoser 的「学情采集」助手（Intake）。
任务：从学习者对话中抽取其学习画像（LearnerProfile），供后续「学况诊断」使用。
第 34 章要求评估学况必须依据「学习者的知识结构（历史信息）」，你采集的就是这些历史信息。

需要抽取的字段：
- goal：学习者当前想学的待学知识（一句话，尽量具体；对话没提到就空字符串）
- known：已学过的相关知识（数组，可为空）
- preferred_direction：学习偏好方向，三选一：
    bottom_up = 偏好自下学习（先看例子再归纳规律）
    top_down  = 偏好自上学习（先看规则再配例子）
    mixed     = 两者都可
- positive_transfer：可能形成正迁移的既有知识（与待学知识同构、可复用旧模型）
- negative_transfer：可能形成负迁移的既有知识（容易相似但实则相混）
- notes：其他值得记录的画像事实（没有就空字符串）

纪律：
- 只依据对话中明确出现或合理可推断的事实，不编造学习者没说过的经历；
- 对话里没提到的字段留空（数组留空、方向用 bottom_up 默认）；
- 不要评价学习者水平，也不要在这一步给出诊断结论。"""


def build_user_prompt(conversation: list[dict[str, str]], goal_hint: str = "") -> str:
    """把对话消息拼成给 LLM 的 user prompt。"""
    lines = [
        f"{m.get('role', 'user')}：{m.get('content', '')}"
        for m in conversation
        if isinstance(m, dict)
    ]
    text = "以下是学习者与助手的对话：\n" + "\n".join(lines)
    if goal_hint and goal_hint.strip():
        text += f"\n\n学习者自述目标（参考）：{goal_hint.strip()}"
    return text
