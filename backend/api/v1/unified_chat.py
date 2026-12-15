# backend/api/v1/unified_chat.py
# 学诊统一入口：前置拦截（零 Token 五类模板）→ LLM 意图路由 →（C2）SSE 分发
#
# SSE 事件类型（C2 使用）：
#   routing_decision  路由决策结果（label / display / confidence / reason / execution_mode）
#   pipeline_plan     full_pipeline 的三步执行计划
#   progress          阶段进度提示（拆靶图 / 生成材料 / 语义评审）
#   result            最终结果（graph / materials / critic / fully_valid / run_id）
#   guidance          引导消息（materials / review / clarify）
#   error             异常
#   done              流结束信号

import json
import re
from dataclasses import dataclass
from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse

from backend.agents.architect.graph import run_architect
from backend.core.llm_factory import get_llm
from backend.core.logger import get_logger
from backend.core.orchestrator import iter_pipeline
from backend.db.pipeline_store import save_pipeline_result
from backend.dependencies import get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)

# ── 意图 label 展示名（路由卡片用）─────────────────────────────
_LABEL_DISPLAY = {
    "full_pipeline": "学诊全链路",
    "build_graph": "拆解靶图",
    "materials": "生成材料",
    "review": "语义评审",
    "clarify": "意图澄清",
}

# ── 非直达意图的引导消息（materials / review 需要已有靶图或材料）──
_GUIDANCE = {
    "materials": {
        "message": "生成学习材料需要先有渐构靶图。请直接输入一个待学知识点走「学诊全链路」，"
        "或调用 /api/v1/pipeline/run 完成拆靶图→配材料。",
        "action_label": "前往全链路接口",
        "action_url": "/api/v1/pipeline/run",
    },
    "review": {
        "message": "语义评审需要同时提供靶图与材料。请通过全链路接口 /api/v1/pipeline/run "
        "完成「拆靶图 → 配材料 → 语义评审」。",
        "action_label": "前往全链路接口",
        "action_url": "/api/v1/pipeline/run",
    },
}

# ── 前置拦截：五类社交/元场景，零 Token 模板回复 ─────────────────
_STRIP_TAIL_RE = re.compile(r"[\s!！?？。~～,.，]+$")

# 类别一：问候（精确匹配整句）
_HELLO_KEYWORDS = frozenset([
    "你好", "您好", "hi", "hello", "hey", "哈喽", "嗨",
    "在吗", "在不在", "在线吗", "有人吗",
])
# 类别二：感谢（精确匹配整句）
_THANKS_KEYWORDS = frozenset([
    "谢谢", "感谢", "多谢", "谢了", "非常感谢", "万分感谢",
    "辛苦了", "辛苦", "麻烦了", "不好意思",
    "太棒了", "太好了", "厉害", "厉害了", "牛", "牛啊", "牛逼",
    "好的好的", "明白了", "懂了", "知道了", "收到",
])
# 类别三：道别（精确匹配整句）
_BYE_KEYWORDS = frozenset([
    "再见", "拜拜", "拜", "88", "886", "bye", "goodbye", "byebye",
    "下次见", "下次再聊", "先走了", "先撤了", "溜了", "闪了",
])
# 类别四：身份询问（正则）
_IDENTITY_RE = re.compile(
    r"(你|您)(是谁|叫什么|的名字|是什么|是.*AI|是.*机器人|是.*助手)"
    r"|介绍.{0,4}(你自己|自己|一下)"
    r"|你是谁"
    r"|你叫(啥|什么名)",
    re.IGNORECASE,
)
# 类别五：功能询问（正则）
_CAPABILITY_RE = re.compile(
    r"(你|您)(能|可以|会).{0,6}(做|帮|干)"
    r"|(你|您).{0,4}(功能|用途|能力|特点)"
    r"|怎么(用|使用)(你|您|这个)?"
    r"|(使用说明|帮助菜单|help|usage)"
    r"|你能帮(我|忙)吗",
    re.IGNORECASE,
)

# ── 五类回复模板（学诊版文案）──────────────────────────────────
_REPLY_HELLO = (
    "您好！我是学诊 LearningDiagnoser 学习诊断助手。\n\n"
    "我可以帮您：\n"
    "- **拆解靶图**：输入一个待学知识点，我会拆出「输入判别 / 输出判别 / 联结」三件套靶图\n"
    "- **配齐材料**：按固定材料类型枚举配齐正负例、对比例组、因素材料与验证材料\n"
    "- **语义评审**：六维打分（对齐 / 因果 / 对比 / 抽象 / 反记言 / 测未见）判断整套材料是否可交付\n\n"
    "直接告诉我您想学的知识点，我会自动完成全链路。\n"
    "请问有什么可以帮到您？"
)
_REPLY_THANKS = (
    "不客气，很高兴能帮到您！\n\n"
    "如果还有其他想学的知识点，随时告诉我，我随时在线。"
)
_REPLY_BYE = (
    "再见！希望今天的学习对您有所帮助，期待下次与您交流。\n\n"
    "祝您学习顺利！"
)
_REPLY_IDENTITY = (
    "我是 **学诊 LearningDiagnoser**，一个基于《学习观》的多智能体学习诊断助手。\n\n"
    "我由三个角色 Agent 协同构成：\n"
    "- **Architect**：把待学知识拆成三件套渐构靶图\n"
    "- **MaterialSmith**：按固定九类材料枚举槽位配齐整套材料\n"
    "- **Critic**：六维语义评审（C1–C6）决定整套是否可交付\n\n"
    "有什么可以帮到您吗？"
)
_REPLY_CAPABILITY = (
    "我能为您提供以下功能：\n\n"
    "- **学诊全链路**（默认）：输入一个待学知识点 → 拆靶图 → 配材料 → 语义评审，一次完成\n"
    "- **只拆靶图**：说「只帮我拆靶图」→ 只跑 Architect 输出渐构靶图\n"
    "- **生成材料 / 语义评审**：需要先有靶图或材料，请走全链路接口 /api/v1/pipeline/run\n\n"
    "直接告诉我您的需求，我会自动路由到最合适的 Agent。"
)


def _pre_filter(text: str) -> str | None:
    """规则前置拦截：命中五类社交/元场景返回模板回复，否则 None（继续 LLM 路由）。

    精确匹配 = 整句相等（不是包含）：'谢谢' 命中，'谢谢你' 放行。
    """
    t = text.strip()
    t_lower = _STRIP_TAIL_RE.sub("", t.lower())

    if t_lower in _HELLO_KEYWORDS:
        return _REPLY_HELLO
    if t_lower in _THANKS_KEYWORDS:
        return _REPLY_THANKS
    if t_lower in _BYE_KEYWORDS:
        return _REPLY_BYE
    if _IDENTITY_RE.search(t):
        return _REPLY_IDENTITY
    if _CAPABILITY_RE.search(t):
        return _REPLY_CAPABILITY
    return None


# ── LLM 意图路由 ───────────────────────────────────────────────
_ROUTE_PROMPT = """判断用户需求应路由到学诊系统的哪个功能。

可选功能：
- full_pipeline : 用户给出一个待学知识点，希望完成「拆靶图 → 配材料 → 语义评审」全链路
- build_graph   : 用户明确只要求拆出渐构靶图，不需要材料
- materials     : 用户只要求生成学习材料（需要已有靶图，统一入口不直接执行）
- review        : 用户只要求对材料做语义评审（需要已有材料，统一入口不直接执行）
- clarify       : 意图不明确，无法判断，需要追问

严格按以下 JSON 格式返回，不要有其他内容：
{{"label": "功能名", "reason": "一句话说明判断依据"}}

用户输入：{message}"""

# label → 执行模式
_LABEL_TO_MODE: dict[str, str] = {
    "full_pipeline": "pipeline",
    "build_graph": "single",
    "materials": "guidance",
    "review": "guidance",
    "clarify": "clarify",
}
_VALID_LABELS = frozenset(_LABEL_TO_MODE.keys())


@dataclass
class _RouteResult:
    """路由结果：对齐前端展示需要的字段。"""

    label: str
    execution_mode: str
    confidence: float       # 固定 0.85，仅供前端路由卡片展示
    reason: str


def _extract_json(raw: str) -> dict[str, Any]:
    """从 LLM 输出里抠 JSON 对象（兼容 ```json 围栏与前后废话）。"""
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z0-9]*\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    try:
        data = json.loads(s)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", s, re.S)
        if not m:
            return {}
        try:
            data = json.loads(m.group(0))
        except json.JSONDecodeError:
            return {}
    return data if isinstance(data, dict) else {}


async def _llm_route(message: str, *, llm: Any = None) -> _RouteResult:
    """LLM 跨 Agent 意图路由：异常或非法 label 一律降级 full_pipeline，不阻断 SSE 流。"""
    label = "full_pipeline"
    reason = "路由判断异常，默认转入学诊全链路"
    try:
        _llm = llm if llm is not None else get_llm("intent", temperature=0)
        resp = await _llm.ainvoke(_ROUTE_PROMPT.format(message=message))
        raw = getattr(resp, "content", None)
        if raw is None:
            raw = getattr(resp, "text", None)
        if raw is None:
            raw = str(resp)
        parsed = _extract_json(str(raw))
        got = str(parsed.get("label", "full_pipeline")).strip().lower()
        got_reason = str(parsed.get("reason", "LLM 路由判断"))
        if got in _VALID_LABELS:
            label = got
            reason = got_reason
        else:
            logger.warning(
                "unified_chat.route_unknown_label",
                label=got,
                fallback="full_pipeline",
            )
            reason = "路由结果不在可选功能内，默认转入学诊全链路"
    except Exception as e:  # noqa: BLE001 - 路由失败不阻断流
        logger.warning("unified_chat.route_failed", error=str(e), fallback="full_pipeline")
        label = "full_pipeline"
        reason = "路由判断异常，默认转入学诊全链路"

    logger.info("unified_chat.route_result", label=label, reason=reason)
    return _RouteResult(
        label=label,
        execution_mode=_LABEL_TO_MODE[label],
        confidence=0.85,
        reason=reason,
    )


# ── SSE 分发（C2）──────────────────────────────────────────────
class UnifiedChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=128, description="会话 ID")
    message: str = Field(..., min_length=1, max_length=2000, description="用户输入")


def _sse(data: dict) -> dict:
    """把 dict 包成 sse_starlette 要的格式：{"data": "<JSON字符串>"}。"""
    return {"data": json.dumps(data, ensure_ascii=False)}


# full_pipeline 三步计划（pipeline_plan 事件用）
_PIPELINE_PLAN_STEPS = [
    {
        "step": 1,
        "agent_type": "architect",
        "label": "拆解靶图",
        "desc": "把待学知识点拆成输入判别 / 输出判别 / 联结三件套（R0–R7 规则闸校验）",
    },
    {
        "step": 2,
        "agent_type": "material_smith",
        "label": "生成材料",
        "desc": "按固定九类材料枚举槽位配齐正负例、对比例组、因素材料与验证材料（M1–M8 校验）",
    },
    {
        "step": 3,
        "agent_type": "critic",
        "label": "语义评审",
        "desc": "六维打分（C1–C6）判定整套材料是否可交付",
    },
]

# 学诊阶段 → 进度文案
_PROGRESS_LABELS = {
    "architect": "正在拆解渐构靶图...",
    "material_smith": "正在生成学习材料...",
    "critic": "正在做六维语义评审...",
}


async def _stream_pipeline(req: UnifiedChatRequest, current_user: dict, db: Any):
    """full_pipeline 分支：先推计划，再流式跑三段链路（progress → result），落库后结束。"""
    yield _sse(
        {
            "type": "pipeline_plan",
            "title": "学诊全链路",
            "intro": "已为您规划「拆靶图 → 配材料 → 语义评审」全链路，正在执行。",
            "steps": _PIPELINE_PLAN_STEPS,
        }
    )
    result: dict[str, Any] | None = None
    try:
        async for kind, payload in iter_pipeline(req.message):
            if kind == "progress":
                yield _sse(
                    {
                        "type": "progress",
                        "stage": payload,
                        "label": _PROGRESS_LABELS.get(payload, payload),
                    }
                )
            elif kind == "result":
                result = payload
        if result is None:
            yield _sse({"type": "error", "message": "学诊链路异常结束，请稍后重试"})
            return
        ids = await save_pipeline_result(
            db,
            result,
            created_by=current_user.get("user_id"),
            tenant_id=current_user.get("tenant_id") or "tenant_default",
        )
        result = {**result, **ids}
        yield _sse({"type": "result", "result": result})
    except Exception as e:  # noqa: BLE001 - SSE 流内异常转为 error 事件
        logger.error("unified_chat.pipeline_stream_error", error=str(e), exc_info=True)
        yield _sse({"type": "error", "message": "学诊链路执行异常，请稍后重试"})


async def _stream_build_graph(req: UnifiedChatRequest):
    """build_graph 分支：只跑 Architect（单 Agent 直达）。"""
    yield _sse(
        {
            "type": "progress",
            "stage": "architect",
            "label": _PROGRESS_LABELS["architect"],
        }
    )
    try:
        arch = await run_architect(req.message)
        yield _sse(
            {
                "type": "result",
                "result": {
                    "knowledge": req.message,
                    "mode": "build_graph",
                    "status": arch.get("status"),
                    "target_graph": arch.get("graph"),
                    "architect_issues": arch.get("issues") or [],
                },
            }
        )
    except Exception as e:  # noqa: BLE001 - SSE 流内异常转为 error 事件
        logger.error("unified_chat.build_graph_error", error=str(e), exc_info=True)
        yield _sse({"type": "error", "message": "靶图拆解异常，请稍后重试"})


@router.post("/stream")
async def unified_chat_stream(
    req: UnifiedChatRequest,
    current_user: dict = Depends(get_current_user),
    db: Any = Depends(get_db),
):
    """统一 AI 助手流式接口（SSE，学诊版）。

    流程：规则前置拦截（零 Token）→ LLM 路由 → routing_decision 事件 → 按 label 分发：
      - full_pipeline     → pipeline_plan + progress + result（落库）
      - build_graph       → progress + result（只跑 Architect）
      - materials / review → guidance（引导到 /api/v1/pipeline/run）
      - clarify           → guidance 追问
    """

    async def event_generator():
        # ── Step 0：规则前置拦截（五类社交/元场景，零 Token）──
        pre_reply = _pre_filter(req.message)
        if pre_reply is not None:
            yield _sse({"type": "token", "content": pre_reply})
            yield _sse({"type": "done"})
            return

        # ── Step 1：LLM 意图路由 ──
        decision = await _llm_route(req.message)

        # ── Step 2：推路由决策卡片 ──
        yield _sse(
            {
                "type": "routing_decision",
                "label": decision.label,
                "display": _LABEL_DISPLAY.get(decision.label, ""),
                "confidence": round(decision.confidence, 4),
                "reason": decision.reason,
                "execution_mode": decision.execution_mode,
            }
        )

        # ── Step 3：按 label 分发 ──
        if decision.label == "full_pipeline":
            async for event in _stream_pipeline(req, current_user, db):
                yield event
        elif decision.label == "build_graph":
            async for event in _stream_build_graph(req):
                yield event
        elif decision.label in _GUIDANCE:
            guidance = _GUIDANCE[decision.label]
            yield _sse(
                {
                    "type": "guidance",
                    "message": guidance["message"],
                    "action_label": guidance["action_label"],
                    "action_url": guidance["action_url"],
                }
            )
        else:  # clarify
            yield _sse(
                {
                    "type": "guidance",
                    "message": "您的问题我还不太确定应该用哪个功能来帮您，能否描述得更具体一些？"
                    "例如：您想学哪个知识点？或者是否只想拆解靶图？",
                    "action_label": "",
                    "action_url": "",
                }
            )

        yield _sse({"type": "done"})

    return EventSourceResponse(event_generator())

