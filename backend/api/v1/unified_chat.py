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

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse

from backend.agents.architect.graph import run_architect
from backend.agents.chat_memory.graph import load_chat_history, record_chat_turn
from backend.api.v1.chat_flow_api import (
    load_flow,
    load_learning_state,
    material_summary,
    pending_flow_payload,
    persist_flow,
    stream_confirm_and_start,
    stream_learning,
    stream_learning_action,
    stream_material_analysis,
    stream_selection_only,
)
from backend.core.chat_flow import (
    apply_material,
    flow_snapshot,
    interpret_selection_reply,
    normalize_flow,
    reset_flow_for_new_material,
    resolve_selection,
    start_learning_queue,
)
from backend.core.exceptions import InvalidInputError
from backend.core.knowledge import extract_knowledge
from backend.core.llm_factory import get_llm, is_local_llm_mode
from backend.core.logger import get_logger
from backend.core.material_parser import parse_material_bytes, parse_material_text
from backend.core.memory import build_thread_id, msg_text
from backend.core.observability import turn_trace
from backend.core.orchestrator import iter_pipeline
from backend.db.chat_store import get_chat_session, list_chat_messages, save_chat_turn
from backend.db.learning_store import sync_knowledge_from_graph
from backend.db.pipeline_store import save_pipeline_result
from backend.dependencies import AsyncSessionLocal, get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)

# ── 意图 label 展示名（路由卡片用）─────────────────────────────
_LABEL_DISPLAY = {
    "full_pipeline": "学诊全链路",
    "build_graph": "拆解靶图",
    "materials": "生成材料",
    "review": "语义评审",
    "info": "信息（记忆流程）",
    "clarify": "意图澄清",
    "extract_knowledge": "材料分析 · 确定待学知识",
    "learning_flow": "对话式五步循环",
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
    "info": {
        "message": "该内容是「信息」而非「知识」。《学习观》：记忆的对象是信息，学习的对象是知识；"
        "信息适合走记忆流程（记住即可），不需要渐构靶图，也不适用「泛化到未见情况」的学习验证。"
        "如果你其实想学某个可泛化的知识，请换个说法告诉我。",
        "action_label": "",
        "action_url": "",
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
    "- **导入材料定知识**：上传 `.md / .pdf / .txt` 或粘贴教材、书籍片段，我会区分知识/信息，"
    "并和你确认需要构建哪些待学知识\n"
    "- **完整五步循环**：描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型（不达标则复诊回环）\n"
    "- **渐构靶图与材料**：输入一个待学知识点，我会拆出输入判别 / 输出判别 / 联结三件套靶图，"
    "并配齐上料、下料、正负例、对比例组、因素/关系/性质材料与验证材料\n\n"
    "直接告诉我您想学的知识点，或上传/粘贴一份学习材料，我会带您走完整个学习链路。"
)
_REPLY_THANKS = (
    "不客气，很高兴能帮到您！\n\n"
    "如果还有其他想学的知识点或想导入的材料，随时告诉我，我随时在线。"
)
_REPLY_BYE = (
    "再见！希望今天的学习对您有所帮助，期待下次与您交流。\n\n"
    "祝您学习顺利！"
)
_REPLY_IDENTITY = (
    "我是 **学诊 LearningDiagnoser**，一个基于《学习观》第 34 章「渐构靶图」的多智能体学习诊断助手。\n\n"
    "我按五步循环协同工作：\n"
    "- **Scout**：阅读你导入的材料，区分知识/信息，列出待学知识候选与你确认\n"
    "- **Architect**：把待学知识拆成三件套渐构靶图\n"
    "- **Diagnostician**：按七项诊断评估学况\n"
    "- **MaterialSmith / Critic**：按九类材料槽位配齐材料并六维评审\n"
    "- **Coach / Examiner / Replanner**：带着材料继承模型、用未见情况验证、失败归因复诊\n\n"
    "有什么可以帮到您吗？"
)
_REPLY_CAPABILITY = (
    "我能为您提供以下功能：\n\n"
    "- **导入学习材料**：上传 md/pdf/txt 或粘贴教材、书籍内容 → 分析待学知识 → 对话确认要构建哪些知识 → 生成学习材料\n"
    "- **对话式完整学习链路**：确认知识后，我按「描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型」逐步推进，"
    "每步都有卡片可交互（确认知识、推进继承、提交验证答案、复诊回环）\n"
    "- **学诊全链路**（默认）：直接输入一个待学知识点 → 拆靶图 → 配材料 → 语义评审，一次完成\n"
    "- **只拆靶图**：说「只帮我拆靶图」→ 只跑 Architect 输出渐构靶图\n\n"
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

先判断内容属于「知识」还是「信息」（《学习观》）：学习针对知识（可建构可泛化到未见情况的模型），
记忆针对信息（需要原样记住的事实/数据/已发生的具体事件，不要求举一反三）。

可选功能：
- full_pipeline : 用户给出一个待学知识点，希望完成「拆靶图 → 配材料 → 语义评审」全链路
- build_graph   : 用户明确只要求拆出渐构靶图，不需要材料
- extract_knowledge : 用户消息是一段学习材料正文（教材/讲义/书籍摘录），希望先分析其中有哪些待学知识
- materials     : 用户只要求生成学习材料（需要已有靶图，统一入口不直接执行）
- review        : 用户只要求对材料做语义评审（需要已有材料，统一入口不直接执行）
- info          : 用户输入的是信息（要记忆的事实、新闻、数据、已发生的具体事件），应走记忆流程而非渐构靶图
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
    "info": "guidance",
    "clarify": "clarify",
    "extract_knowledge": "flow",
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


def _build_route_prompt(message: str, history: dict[str, Any] | None = None) -> str:
    """拼路由 prompt：有历史会话时附摘要 + 最近对话片段，帮助理解「那它呢」类指代。"""
    base = _ROUTE_PROMPT.format(message=message)
    if not history:
        return base
    parts: list[str] = []
    summary = str(history.get("summary") or "").strip()
    if summary:
        parts.append(f"摘要：{summary}")
    recent = list(history.get("messages") or [])
    if recent:
        parts.append(
            "\n".join(
                f"{'用户' if isinstance(m, HumanMessage) else '助手'}：{msg_text(m)[:120]}"
                for m in recent[-4:]
            )
        )
    if not parts:
        return base
    return base + "\n\n【会话历史（供理解指代，不要照抄）】\n" + "\n".join(parts)


def _local_route(message: str) -> _RouteResult:
    """本地确定性路由（无远程大模型时）；不新增 label，保持与 _LABEL_TO_MODE 对齐。"""
    text = str(message or "").strip()
    low = text.lower()
    label = "full_pipeline"
    reason = "本地规则路由：默认进入学诊全链路"

    if "靶图" in low and any(w in low for w in ("只", "仅", "单独", "拆", "不要材料")):
        label = "build_graph"
        reason = "本地规则：用户明确只要求拆出渐构靶图"
    elif any(w in low for w in ("生成学习材料", "生成材料", "配材料", "材料生成")) and "靶图" not in low:
        label = "materials"
        reason = "本地规则：用户只要求生成学习材料"
    elif any(w in low for w in ("语义评审", "评审材料", "审核材料")):
        label = "review"
        reason = "本地规则：用户只要求语义评审"
    elif any(w in low for w in ("新闻", "某年", "数据统计", "记住这个事实")) or (
        "信息" in low and any(w in low for w in ("记忆", "记住", "事实", "数据"))
    ):
        label = "info"
        reason = "本地规则：内容属于信息（记忆对象），不走渐构靶图"
    elif re.fullmatch(r"(嗯+|哦+|啊+|好+|行+|哈哈+|ok)[。.!！~～]*", low):
        label = "clarify"
        reason = "本地规则：输入过短且意图不明确，需要追问"
    return _RouteResult(
        label=label,
        execution_mode=_LABEL_TO_MODE[label],
        confidence=0.85,
        reason=reason,
    )


async def _llm_route(
    message: str,
    *,
    llm: Any = None,
    history: dict[str, Any] | None = None,
) -> _RouteResult:
    """LLM 跨 Agent 意图路由：异常或非法 label 一律降级 full_pipeline，不阻断 SSE 流。

    本地确定性模式（未注入 llm 且无远程 Key）走 _local_route，不访问外部模型。
    """
    if llm is None and is_local_llm_mode():
        return _local_route(message)
    label = "full_pipeline"
    reason = "路由判断异常，默认转入学诊全链路"
    try:
        _llm = llm if llm is not None else get_llm("intent", temperature=0)
        resp = await _llm.ainvoke(_build_route_prompt(message, history))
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
    message: str = Field(..., min_length=1, max_length=60000, description="用户输入（可含粘贴材料）")
    action: str | None = Field(
        None,
        max_length=32,
        description="结构化动作：ingest_material / extract_knowledge / confirm_knowledge / advance_inherit / submit_answers / continue_learning / reset_flow",
    )
    payload: dict[str, Any] | None = Field(None, description="动作载荷（选中的候选 id、答案、材料文本等）")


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


# ── D3：多轮记忆与对话历史辅助 ──────────────────────
def _pipeline_summary(result: dict[str, Any]) -> str:
    """把全链路结果压缩成一句话，作为 chat_messages 的 assistant 内容。"""
    if result.get("status") == "failed":
        return f"学诊链路失败：{result.get('error') or '靶图拆解失败'}"
    critic = result.get("critic") or {}
    return (
        f"已完成学诊全链路「{result.get('knowledge', '')}」："
        f"靶图 {result.get('target_graph_status', '')}；"
        f"材料 {len(result.get('materials') or [])} 条"
        f"（槽位 {result.get('slot_count', 0)}，降级 {result.get('degraded_count', 0)}）；"
        f"语义评审 {'通过' if critic.get('passed') else '未通过'}；"
        f"fully_valid={bool(result.get('fully_valid'))}"
    )


def _graph_summary(result: dict[str, Any]) -> str:
    """build_graph 分支的一句话摘要。"""
    return (
        f"已拆解靶图「{result.get('knowledge', '')}」："
        f"status={result.get('status')}，"
        f"残留问题 {len(result.get('architect_issues') or [])} 条"
    )


async def _load_history(req: UnifiedChatRequest, current_user: dict) -> dict[str, Any]:
    """读会话记忆（失败退化为无历史，不阻断 SSE 流）。

    注意：SSE 流内的 DB 访问不能用 Depends(get_db) 注入的 session——
    FastAPI 的 yield 依赖在 streaming 响应开始前就已 commit/close。
    """
    try:
        return await load_chat_history(
            str(current_user.get("user_id") or ""), req.session_id
        )
    except Exception as e:  # noqa: BLE001
        logger.warning("unified_chat.load_history_failed", error=str(e))
        return {"messages": [], "summary": "", "turn_count": 0}


async def _record_turn(
    current_user: dict,
    req: UnifiedChatRequest,
    *,
    label: str,
    assistant_message: str,
) -> None:
    """记录本轮对话：① DB 持久化（独立短事务 commit）② Checkpointer 会话记忆图。"""
    user_id = str(current_user.get("user_id") or "")
    tenant_id = current_user.get("tenant_id") or "tenant_default"
    try:
        async with AsyncSessionLocal() as s:
            await save_chat_turn(
                s,
                thread_id=build_thread_id(user_id, req.session_id),
                session_id=req.session_id,
                user_message=req.message,
                assistant_message=assistant_message,
                tenant_id=tenant_id,
                user_id=user_id or None,
                label=label,
            )
            await s.commit()
    except Exception as e:  # noqa: BLE001 - 落库失败不阻断 SSE 流
        logger.warning("unified_chat.chat_turn_db_failed", error=str(e))
    try:
        await record_chat_turn(
            user_id,
            req.session_id,
            req.message,
            assistant_message,
            label=label,
            tenant_id=tenant_id,
        )
    except Exception as e:  # noqa: BLE001 - 记忆写入失败不阻断 SSE 流
        logger.warning("unified_chat.chat_turn_memory_failed", error=str(e))


async def _stream_pipeline(
    req: UnifiedChatRequest,
    current_user: dict,
    turn: dict[str, Any] | None = None,
):
    """full_pipeline 分支：先推计划，再流式跑三段链路（progress → result），落库后结束。

    turn 为外层传入的可变 dict，分支把本轮 assistant 摘要写入 turn["summary"]、
    质量信号写入 turn["fully_valid"]（供记历史与观测 score 用）。
    """
    yield _sse(
        {
            "type": "pipeline_plan",
            "title": "学诊全链路",
            "intro": "已为您规划「拆靶图 → 配材料 → 语义评审」全链路，正在执行。",
            "steps": _PIPELINE_PLAN_STEPS,
        }
    )
    result: dict[str, Any] | None = None
    knowledge = extract_knowledge(req.message)
    try:
        async for kind, payload in iter_pipeline(knowledge):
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
            if turn is not None:
                turn["summary"] = "学诊链路异常结束，请稍后重试"
                turn["fully_valid"] = False
            yield _sse({"type": "error", "message": "学诊链路异常结束，请稍后重试"})
            return
        async with AsyncSessionLocal() as s:
            ids = await save_pipeline_result(
                s,
                result,
                created_by=current_user.get("user_id"),
                tenant_id=current_user.get("tenant_id") or "tenant_default",
            )
            # H3：全链路产物同步进知识结构库（失败不阻断流式返回）
            try:
                graph = result.get("target_graph") or result.get("graph")
                if isinstance(graph, dict):
                    async with s.begin_nested():
                        await sync_knowledge_from_graph(
                            s,
                            user_id=str(current_user.get("user_id") or ""),
                            tenant_id=current_user.get("tenant_id") or "tenant_default",
                            knowledge=str(result.get("knowledge") or knowledge),
                            graph=graph,
                        )
            except Exception as e:  # noqa: BLE001
                logger.warning("unified_chat.knowledge_sync_failed", error=str(e))
            await s.commit()
        result = {**result, **ids}
        if turn is not None:
            turn["summary"] = _pipeline_summary(result)
            turn["fully_valid"] = bool(result.get("fully_valid"))
        yield _sse({"type": "result", "result": result})
    except Exception as e:  # noqa: BLE001 - SSE 流内异常转为 error 事件
        logger.error("unified_chat.pipeline_stream_error", error=str(e), exc_info=True)
        if turn is not None:
            turn["summary"] = "学诊链路执行异常，请稍后重试"
            turn["fully_valid"] = False
        yield _sse({"type": "error", "message": "学诊链路执行异常，请稍后重试"})


async def _stream_build_graph(
    req: UnifiedChatRequest,
    turn: dict[str, Any] | None = None,
):
    """build_graph 分支：只跑 Architect（单 Agent 直达）。"""
    yield _sse(
        {
            "type": "progress",
            "stage": "architect",
            "label": _PROGRESS_LABELS["architect"],
        }
    )
    try:
        knowledge = extract_knowledge(req.message)
        arch = await run_architect(knowledge)
        payload = {
            "knowledge": knowledge,
            "mode": "build_graph",
            "status": arch.get("status"),
            "target_graph": arch.get("graph"),
            "architect_issues": arch.get("issues") or [],
        }
        if turn is not None:
            turn["summary"] = _graph_summary(payload)
        yield _sse({"type": "result", "result": payload})
    except Exception as e:  # noqa: BLE001 - SSE 流内异常转为 error 事件
        logger.error("unified_chat.build_graph_error", error=str(e), exc_info=True)
        if turn is not None:
            turn["summary"] = "靶图拆解异常，请稍后重试"
        yield _sse({"type": "error", "message": "靶图拆解异常，请稍后重试"})


_LEARN_REQUEST_RE = re.compile(
    r"^(?:请)?(?:我)?(?:想学习|想学|我要学习|我要学|要学习|要学|"
    r"帮我学习|帮我学|教我学习|教我|带我学|学习一下|学一下)"
)
_LEARN_BLOCK_WORDS = ("靶图", "生成材料", "配材料", "语义评审", "新闻", "怎么学", "如何学")
_EMPTY_LEARN = (
    "我想学", "我想学习", "我要学", "我要学习", "想学", "想学习",
    "帮我学", "帮我学习", "教我", "学习一下", "学一下", "一下",
)


def _explicit_learning_request(message: str) -> str | None:
    """识别「我想学 X / 帮我学 X / 教我 X」类明确学习请求，返回清洗后的待学知识。"""
    text = str(message or "").strip()
    m = _LEARN_REQUEST_RE.match(text)
    if not text or not m:
        return None
    if any(w in text for w in _LEARN_BLOCK_WORDS):
        return None
    knowledge = extract_knowledge(text).strip()
    prefix = m.group(0).strip()
    if len(knowledge) < 2 or knowledge in _EMPTY_LEARN or knowledge == prefix or knowledge == text:
        return None
    return knowledge


def _material_from_request(req: UnifiedChatRequest, flow: dict[str, Any]) -> dict[str, Any] | None:
    """从动作载荷 / 已存材料 / 长消息确定本次要分析的材料（解析后的材料字典）。"""
    payload = req.payload or {}
    msg = req.message.strip()
    if payload.get("text"):
        return parse_material_text(
            str(payload["text"]),
            title=str(payload.get("title") or "粘贴材料"),
            kind="paste",
        )
    if req.action == "ingest_material" and len(msg) >= 60:
        return parse_material_text(
            msg, title=str(payload.get("title") or "对话输入材料"), kind="paste"
        )
    if len(msg) >= 240:
        return parse_material_text(
            msg, title=str(payload.get("title") or "对话输入材料"), kind="paste"
        )
    stored = flow.get("material")
    if isinstance(stored, dict) and stored.get("text"):
        return {**stored, "text": str(stored.get("text") or "")}
    return None


async def _flow_branch_gen(
    req: UnifiedChatRequest,
    current_user: dict,
    flow: dict[str, Any],
    turn: dict[str, Any],
    kind: str,
    extra: dict[str, Any] | None = None,
):
    """对话式学习链路分支：统一产出业务事件字典（由外层包成 SSE）。"""
    extra = extra or {}
    payload = req.payload or {}

    if kind == "reset":
        flow2 = reset_flow_for_new_material(flow)
        await persist_flow(current_user, req.session_id, flow2)
        yield {
            "type": "routing_decision",
            "label": "reset_flow",
            "display": "重置材料与选择",
            "confidence": 1.0,
            "reason": "用户请求重置当前材料与待学知识选择",
            "execution_mode": "flow",
        }
        msg = "已重置当前材料与待学知识选择。请重新上传/粘贴材料，或直接告诉我你想学的知识点。"
        yield {"type": "token", "content": msg}
        yield {"type": "flow_snapshot", "snapshot": flow_snapshot(flow2)}
        turn["summary"] = msg
        turn["label"] = "reset_flow"
        return

    if kind == "learn_request":
        knowledge = str(extra.get("knowledge") or extract_knowledge(req.message)).strip()
        if len(knowledge) < 2:
            msg = "你想学哪个知识点？请直接告诉我具体名称，或上传/粘贴一份学习材料让我帮你分析。"
            yield {
                "type": "routing_decision",
                "label": "learning_flow",
                "display": "对话式五步循环",
                "confidence": 1.0,
                "reason": "未识别出具体待学知识",
                "execution_mode": "flow",
            }
            yield {"type": "token", "content": msg}
            turn["summary"] = msg
            turn["label"] = "learning_flow"
            return
        base = reset_flow_for_new_material(flow)
        resolved = resolve_selection(base, selected_ids=[], custom=[knowledge])
        queue = resolved["queue"]
        flow2 = start_learning_queue(base, queue)
        await persist_flow(current_user, req.session_id, flow2)
        yield {
            "type": "routing_decision",
            "label": "learning_flow",
            "display": "对话式五步循环",
            "confidence": 1.0,
            "reason": f"用户明确提出学习「{knowledge}」，直接进入《学习观》第 34 章五步循环",
            "execution_mode": "flow",
        }
        yield {
            "type": "token",
            "content": (
                f"好的，我们开始学习「{knowledge}」。我会按五步循环推进："
                "**描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型**，"
                "每一步都会在对话中呈现卡片；验证未通过时自动进入复诊回环。"
            ),
        }
        yield {
            "type": "queue",
            "queue": [{"knowledge": q["knowledge"], "model_hint": q.get("model_hint")} for q in queue],
            "current": flow2.get("current"),
            "completed": flow2.get("completed") or [],
        }
        yield {"type": "flow_snapshot", "snapshot": flow_snapshot(flow2)}
        async for ev in stream_learning(
            current_user, req.session_id, flow2, action="continue", turn=turn
        ):
            yield ev
        return

    if kind == "material":
        material = _material_from_request(req, flow)
        if material is None:
            msg = (
                "还没有可分析的材料：请先点击「导入材料」上传 .md / .pdf / .txt，"
                "或直接在输入框粘贴教材/书籍文本，再让我分析其中的待学知识。"
            )
            yield {
                "type": "routing_decision",
                "label": "extract_knowledge",
                "display": "材料分析 · 确定待学知识",
                "confidence": 1.0,
                "reason": "未找到可用材料",
                "execution_mode": "flow",
            }
            yield {"type": "guidance", "message": msg, "action_label": "", "action_url": ""}
            turn["summary"] = msg
            turn["label"] = "extract_knowledge"
            return
        async for ev in stream_material_analysis(
            current_user,
            req.session_id,
            material,
            turn,
            flow=flow,
            source="upload" if material.get("filename") else "paste",
        ):
            yield ev
        return

    if kind == "confirm":
        selected = extra.get("selected", payload.get("selected"))
        if not isinstance(selected, list):
            selected = None
        custom = extra.get("custom", payload.get("custom") or [])
        if isinstance(custom, str):
            custom = [custom]
        async for ev in stream_confirm_and_start(
            current_user,
            req.session_id,
            flow,
            selected_ids=selected,
            custom=list(custom),
            turn=turn,
        ):
            yield ev
        return

    if kind == "select":
        async for ev in stream_selection_only(
            current_user,
            req.session_id,
            flow,
            selected_ids=list(extra.get("selected_ids") or flow.get("selected") or []),
            custom=list(extra.get("custom") or []),
            reply=str(extra.get("reply") or ""),
            turn=turn,
        ):
            yield ev
        return

    if kind == "cancel_select":
        flow2 = normalize_flow(flow)
        flow2["selected"] = []
        await persist_flow(current_user, req.session_id, flow2)
        msg = str(extra.get("reply") or "已取消选择。你可以重新勾选待学知识，或上传新材料。")
        yield {
            "type": "routing_decision",
            "label": "select_knowledge",
            "display": "取消待学知识选择",
            "confidence": 1.0,
            "reason": "用户取消了本次待学知识选择",
            "execution_mode": "flow",
        }
        yield {"type": "token", "content": msg}
        yield {
            "type": "knowledge_candidates",
            "candidates": [{**c, "selected": False} for c in flow2.get("candidates") or []],
            "material": material_summary(flow2.get("material") or {}),
            "status": "update",
        }
        yield {"type": "flow_snapshot", "snapshot": flow_snapshot(flow2)}
        turn["summary"] = msg
        turn["label"] = "select_knowledge"
        return

    if kind == "learn_action":
        act = str(extra.get("action") or "continue_learning")
        act = "continue" if act == "continue_learning" else act
        answers = extra.get("answers", payload.get("answers"))
        if not isinstance(answers, dict):
            answers = None
        if act == "submit_answers" and not answers:
            msg = "请先在验证卡片中填写答案再提交（写下你的推测过程，而不是复述讲解）。"
            yield {
                "type": "routing_decision",
                "label": "learning_flow",
                "display": "对话式五步循环",
                "confidence": 1.0,
                "reason": "提交答案缺少 answers",
                "execution_mode": "flow",
            }
            yield {"type": "token", "content": msg}
            yield {"type": "flow_snapshot", "snapshot": flow_snapshot(flow)}
            turn["summary"] = msg
            turn["label"] = "learning_flow"
            return
        yield {
            "type": "routing_decision",
            "label": "learning_flow",
            "display": "对话式五步循环",
            "confidence": 1.0,
            "reason": f"推进「{flow.get('current') or ''}」的五步循环（{act}）",
            "execution_mode": "flow",
        }
        async for ev in stream_learning_action(
            current_user, req.session_id, flow, action=act, answers=answers, turn=turn
        ):
            yield ev
        return

    if kind == "learn_text":
        lid = str(flow.get("learning_session_id") or "")
        state = await load_learning_state(current_user, lid) if lid else None
        if state and state.get("stage") == "verify":
            msg = "当前在「验证模型」阶段：请在验证卡片中写下答案并点「提交答案并判分」。"
            yield {"type": "token", "content": msg}
            yield {"type": "flow_snapshot", "snapshot": flow_snapshot(flow, state)}
            turn["summary"] = msg
            turn["label"] = "learning_flow"
            return
        act = "advance_inherit" if state and state.get("stage") == "inherit" else "continue"
        yield {
            "type": "routing_decision",
            "label": "learning_flow",
            "display": "对话式五步循环",
            "confidence": 1.0,
            "reason": f"按对话继续推进「{flow.get('current') or ''}」的五步循环",
            "execution_mode": "flow",
        }
        async for ev in stream_learning_action(
            current_user, req.session_id, flow, action=act, answers=None, turn=turn
        ):
            yield ev
        return


@router.post("/stream")
async def unified_chat_stream(
    req: UnifiedChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """统一 AI 助手流式接口（SSE，学诊版）。

    流程：规则前置拦截（零 Token）→ 多轮记忆 → 对话式学习链路（显式动作 / 材料长文本 / 待确认选择 /
    学习推进）→ 否则 LLM 意图路由 → 按 label 分发：
      - full_pipeline     → pipeline_plan + progress + result（落库）
      - build_graph       → progress + result（只跑 Architect）
      - extract_knowledge → material + knowledge_candidates（材料分析定知识）
      - materials / review → guidance（引导到 /api/v1/pipeline/run）
      - clarify           → guidance 追问
    """

    async def event_generator():
        # 观测（E3）：每轮一条 trace；未启用 Langfuse 时是零开销 Noop
        trace = turn_trace(
            name="chat-stream",
            user_id=str(current_user.get("user_id") or "") or None,
            session_id=req.session_id,
            tags=["chat", "stream"],
            input={"message": req.message[:2000]},
        )
        with trace:
            # ── Step 0：规则前置拦截（五类社交/元场景，零 Token）──
            pre_reply = _pre_filter(req.message)
            if pre_reply is not None:
                yield _sse({"type": "token", "content": pre_reply})
                await _record_turn(
                    current_user, req, label="pre_filter", assistant_message=pre_reply
                )
                trace.update(
                    output={"label": "pre_filter", "summary": pre_reply[:500]},
                    metadata={"label": "pre_filter"},
                )
                yield _sse({"type": "done"})
                return

            # ── Step 0.5：多轮记忆上下文（同 session 有历史才推 history 事件）──
            history = await _load_history(req, current_user)
            has_history = bool(history.get("messages") or history.get("summary"))
            if has_history:
                yield _sse(
                    {
                        "type": "history",
                        "turn_count": int(history.get("turn_count") or 0),
                        "summary": history.get("summary") or "",
                        "recent": [
                            {
                                "role": "user"
                                if isinstance(m, HumanMessage)
                                else "assistant",
                                "content": msg_text(m),
                            }
                            for m in (history.get("messages") or [])[-4:]
                        ],
                    }
                )

            # ── Step 0.8：对话式学习链路（材料 → 待学知识确认 → 五步循环）──
            uid = str(current_user.get("user_id") or "")
            tid = current_user.get("tenant_id") or "tenant_default"
            flow = await load_flow(uid, tid, req.session_id)
            action = str(req.action or "").strip()
            msg = req.message.strip()
            branch_kind: str | None = None
            branch_extra: dict[str, Any] = {}
            if action == "reset_flow":
                branch_kind = "reset"
            elif action in ("ingest_material", "extract_knowledge"):
                branch_kind = "material"
            elif action == "confirm_knowledge":
                branch_kind = "confirm"
            elif action in ("advance_inherit", "submit_answers", "continue_learning"):
                branch_kind = "learn_action"
                branch_extra = {"action": action}
            elif len(msg) >= 240:
                branch_kind = "material"
            elif flow.get("phase") == "selecting" and flow.get("candidates"):
                with trace.span("selection_interpret"):
                    directive = await interpret_selection_reply(req.message, flow)
                d_action = str(directive.get("action") or "chat")
                if d_action == "confirm":
                    branch_kind = "confirm"
                    branch_extra = {
                        "selected": directive.get("selected_ids") or None,
                        "custom": directive.get("custom") or [],
                    }
                elif d_action == "select":
                    branch_kind = "select"
                    branch_extra = {
                        "selected_ids": directive.get("selected_ids") or flow.get("selected") or [],
                        "custom": directive.get("custom") or [],
                        "reply": directive.get("reply") or "",
                    }
                elif d_action == "cancel":
                    branch_kind = "cancel_select"
                    branch_extra = {"reply": directive.get("reply") or ""}
                else:
                    # 不像选择指令：若是明确的「我想学 X」请求，直接开启新的学习循环
                    learn_k = _explicit_learning_request(msg)
                    if learn_k:
                        branch_kind = "learn_request"
                        branch_extra = {"knowledge": learn_k}
            elif _explicit_learning_request(msg) and flow.get("phase") not in ("learning",):
                branch_kind = "learn_request"
                branch_extra = {"knowledge": _explicit_learning_request(msg)}
            elif flow.get("phase") == "learning" and flow.get("current") and any(
                w in msg for w in ("下一步", "下一阶段", "继续", "完成本段", "推进")
            ):
                branch_kind = "learn_text"

            if branch_kind is not None:
                turn: dict[str, Any] = {"summary": "", "fully_valid": None, "label": "flow"}
                with trace.span("flow"):
                    async for event in _flow_branch_gen(
                        req, current_user, flow, turn, branch_kind, branch_extra
                    ):
                        yield _sse(event)
                label = str(turn.get("label") or "flow")
                await _record_turn(
                    current_user,
                    req,
                    label=label,
                    assistant_message=turn.get("summary") or f"[{label}] 已处理",
                )
                trace.update(
                    output={"label": label, "summary": (turn.get("summary") or "")[:500]},
                    metadata={"label": label},
                )
                yield _sse({"type": "done"})
                return

            # ── Step 1：LLM 意图路由（带多轮上下文）──
            with trace.span("routing"):
                decision = await _llm_route(
                    req.message, history=history if has_history else None
                )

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

            # ── Step 3：按 label 分发（turn 收集本轮摘要与质量信号）──
            turn = {"summary": "", "fully_valid": None}
            if decision.label == "full_pipeline":
                with trace.span("pipeline"):
                    async for event in _stream_pipeline(req, current_user, turn):
                        yield event
            elif decision.label == "build_graph":
                with trace.span("build_graph"):
                    async for event in _stream_build_graph(req, turn):
                        yield event
            elif decision.label == "extract_knowledge":
                with trace.span("flow"):
                    async for event in _flow_branch_gen(
                        req, current_user, flow, turn, "material", {}
                    ):
                        yield _sse(event)
            elif decision.label in _GUIDANCE:
                guidance = _GUIDANCE[decision.label]
                turn["summary"] = guidance["message"]
                yield _sse(
                    {
                        "type": "guidance",
                        "message": guidance["message"],
                        "action_label": guidance["action_label"],
                        "action_url": guidance["action_url"],
                    }
                )
            else:  # clarify
                clarify_msg = (
                    "您的问题我还不太确定应该用哪个功能来帮您，能否描述得更具体一些？"
                    "例如：您想学哪个知识点？或者是否只想拆解靶图？也可以直接上传/粘贴一份学习材料让我分析。"
                )
                turn["summary"] = clarify_msg
                yield _sse(
                    {
                        "type": "guidance",
                        "message": clarify_msg,
                        "action_label": "",
                        "action_url": "",
                    }
                )

            # ── Step 4：记录本轮对话（DB 历史 + Checkpointer 记忆）──
            await _record_turn(
                current_user,
                req,
                label=decision.label,
                assistant_message=turn["summary"] or f"[{decision.label}] 已处理",
            )

            # ── Step 5：观测收尾（trace 输出 + fully_valid 质量信号）──
            trace.update(
                output={
                    "label": decision.label,
                    "summary": (turn["summary"] or "")[:500],
                },
                metadata={"label": decision.label},
            )
            if turn.get("fully_valid") is not None:
                trace.score(
                    "fully_valid",
                    1.0 if turn["fully_valid"] else 0.0,
                    comment=f"label={decision.label}",
                )

            yield _sse({"type": "done"})

    return EventSourceResponse(event_generator())


@router.post("/materials/upload")
async def upload_material(
    session_id: str = Form(..., min_length=1, max_length=128),
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """上传学习材料（.md / .pdf / .txt）：解析后写入会话 flow_state，返回材料摘要。"""
    data = await file.read()
    try:
        material = parse_material_bytes(file.filename or "", data)
    except InvalidInputError as e:
        raise HTTPException(status_code=422, detail=str(e))
    uid = str(current_user.get("user_id") or "")
    tid = current_user.get("tenant_id") or "tenant_default"
    flow = await load_flow(uid, tid, session_id)
    flow = apply_material(flow, material)
    await persist_flow(current_user, session_id, flow)
    return {
        "session_id": session_id,
        "material": material_summary(material),
        "learner_id": current_user.get("user_id"),
    }


@router.get("/flow/{session_id}")
async def get_chat_flow(
    session_id: str,
    current_user: dict = Depends(get_current_user),
):
    """恢复对话式学习链路状态（材料摘要 / 候选待学知识 / 待推进的边界卡片）。"""
    uid = str(current_user.get("user_id") or "")
    tid = current_user.get("tenant_id") or "tenant_default"
    flow = await load_flow(uid, tid, session_id)
    state = None
    lid = str(flow.get("learning_session_id") or "")
    if lid:
        state = await load_learning_state(current_user, lid)
    return {**pending_flow_payload(flow, state), "session_id": session_id}


@router.get("/history/{session_id}")
async def chat_history(
    session_id: str,
    limit: int = Query(50, ge=1, le=200),
    current_user: dict = Depends(get_current_user),
    db: Any = Depends(get_db),
):
    """查询某会话的对话历史：持久化消息（chat_messages）+ 会话摘要/轮数（chat_sessions）。"""
    user_id = str(current_user.get("user_id") or "")
    thread_id = build_thread_id(user_id, session_id)
    session = await get_chat_session(db, thread_id)
    messages = await list_chat_messages(db, thread_id, limit=limit)
    return {
        "session_id": session_id,
        "thread_id": thread_id,
        "turn_count": int((session or {}).get("turn_count") or 0),
        "summary": (session or {}).get("summary"),
        "last_label": (session or {}).get("last_label"),
        "messages": messages,
    }

