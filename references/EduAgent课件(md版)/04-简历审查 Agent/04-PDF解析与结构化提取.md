---
title: 4.4 PDF 解析与结构化提取 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 04-PDF解析与结构化提取.html
---

# 4.4 PDF 解析与结构化提取[¶](#44-pdf "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 回顾并落地节点的通用约定（读 State、返回更新字段）
- 理解两个"本地空跑"节点为什么保留
- 掌握 `extract_text`：用 PyMuPDF 提取 PDF 文本、处理双栏布局、用线程池避免阻塞
- 掌握 `extract_structured`：用 LLM Function Calling 把文本提取成结构化简历
- 写完即测：实测 PDF 文本提取（离线）

> 📁 **本节要创建/修改的文件**：
>
> | 文件路径 | 作用 | 进度 |
> | --- | --- | --- |
> | `backend/agents/resume/nodes.py` | 8 个节点函数（**本节先写前 4 个**） | 🔨 本节创建（阶段版） |
>
> 📌 `nodes.py` 是一个会\*\*分几节逐步写完\*\*的大文件。本节先写前 4 个节点，4.5/4.6/4.7 继续追加。本节末尾给出"当前阶段版"的完整文件。

---

## 4.4.1 节点的通用约定（回顾）[¶](#441 "Permanent link")

回顾 2.4：每个节点都是一个函数，遵循同一个约定——**接收当前 State，返回一个字典（只含要更新的字段）**，LangGraph 自动把它合并进 State。简历 Agent 的节点全是 `async def`（因为要 `await` 调大模型 / 数据库）。

本节写前 4 个节点。它们在流水线里的位置（回顾 4.1）：

```
START → ①upload_to_minio → ②download_pdf → ③extract_text → ④extract_structured → ...
```

---

## 4.4.2 两个"本地空跑"节点[¶](#442 "Permanent link")

前两个节点 `upload_to_minio` 和 `download_pdf`，在本地模式下\*\*什么都不做\*\*，直接返回空字典：

```
async def upload_to_minio_node(state: ResumeState) -> dict:
    """文件已在本地临时路径，无需上传对象存储，直接跳过。"""
    logger.info("upload_to_minio.skip", review_id=state["review_id"], reason="local_mode")
    return {}    # 返回空字典 = 不更新任何 State 字段

async def download_pdf_node(state: ResumeState) -> dict:
    """文件已在 pdf_local_path，无需从对象存储下载，直接跳过。"""
    logger.info("download_pdf.skip", review_id=state["review_id"], reason="local_file_exists")
    return {}
```

它们原本是为"对象存储（MinIO）"设计的：上传节点把文件传到 MinIO，下载节点再取回本地。但本课程本地模式直接把文件存在 `/tmp`（回顾 4.1），所以这两步无事可做。

> **为什么不直接删掉它们？** 两个原因：① 保留它们让图结构与真实代码完全一致，**不偏离原始代码**；② 它们标明了"这里原本是对象存储的位置"——将来若要接入云存储（OSS/S3），只需在这两个节点里填实现，图结构不用改。这是一种"预留扩展点"的工程习惯。`return {}` 表示不修改 State，节点照常往下走。

---

## 4.4.3 extract\_text：PDF 文本提取[¶](#443-extract_textpdf "Permanent link")

第三个节点把 PDF 变成纯文本。它有两个技术要点：**双栏布局处理** 和 **线程池包装**。

### 同步提取函数 \_sync\_extract\_text[¶](#_sync_extract_text "Permanent link")

PyMuPDF（导入名 `fitz`）逐页读取文本块。难点在于——很多简历是\*\*双栏排版\*\*（左栏放基本信息/技能，右栏放项目/经历）。如果直接按默认顺序读，会把左右两栏的文字\*\*交错\*\*在一起，破坏语义。所以要检测双栏、分别读取：

```
def _sync_extract_text(pdf_path: str) -> dict:
    import fitz                                  # PyMuPDF
    doc = fitz.open(pdf_path)
    page_count = len(doc)
    all_text_parts = []

    for page in doc:
        # get_text("blocks") 返回每个文本块：(x0, y0, x1, y1, text, block_no, block_type)
        blocks = page.get_text("blocks")
        text_blocks = [b for b in blocks if b[6] == 0]   # block_type==0 表示文字块（排除图片块）
        if not text_blocks:
            continue

        # 判断是否双栏：看文本块的横坐标 x0 分布在左半还是右半
        page_width = page.rect.width
        midpoint   = page_width / 2
        left_blocks  = [b for b in text_blocks if b[0] < midpoint - 20]   # 偏左
        right_blocks = [b for b in text_blocks if b[0] >= midpoint - 20]  # 偏右
        # 左右都有足够多的块，且右侧占比超过 30% → 判定为双栏
        is_two_column = (
            len(left_blocks) >= 2 and len(right_blocks) >= 2
            and len(right_blocks) / max(len(text_blocks), 1) > 0.3
        )

        if is_two_column:
            # 双栏：左栏按 y（从上到下）排好读完，再读右栏
            left_sorted  = sorted(left_blocks,  key=lambda b: b[1])
            right_sorted = sorted(right_blocks, key=lambda b: b[1])
            page_text = (
                "\n".join(b[4].strip() for b in left_sorted  if b[4].strip())
                + "\n"
                + "\n".join(b[4].strip() for b in right_sorted if b[4].strip())
            )
        else:
            # 单栏：直接按 y 从上到下读
            sorted_blocks = sorted(text_blocks, key=lambda b: b[1])
            page_text = "\n".join(b[4].strip() for b in sorted_blocks if b[4].strip())

        all_text_parts.append(page_text)

    doc.close()
    raw_text = "\n\n---PAGE BREAK---\n\n".join(all_text_parts)   # 多页之间插入分页标记
    return {"raw_text": raw_text, "page_count": page_count}
```

理解几个关键点：

- **`b[6] == 0`**：每个 block 是个 7 元组，`b[6]` 是块类型，`0` 代表文字块（图片块是 `1`），我们只要文字。
- **`b[0]` 是 x 坐标、`b[1]` 是 y 坐标、`b[4]` 是文本**。双栏检测靠 x 坐标分左右，排序靠 y 坐标分上下。
- **`midpoint - 20`** 留了 20 像素容差，避免跨中线的块被误判。

### 异步节点 extract\_text\_node[¶](#extract_text_node "Permanent link")

`_sync_extract_text` 是\*\*同步阻塞\*\*的（文件 I/O + 解析）。直接在 `async` 节点里调用会阻塞事件循环，所以用 `run_in_executor` 丢到线程池（回顾 2.1.4）：

```
async def extract_text_node(state: ResumeState) -> dict:
    pdf_path = state["pdf_local_path"]
    try:
        loop = asyncio.get_running_loop()
        # 把同步的 PDF 解析丢到线程池执行，不阻塞事件循环
        result = await loop.run_in_executor(None, _sync_extract_text, pdf_path)
        raw_text, page_count = result["raw_text"], result["page_count"]

        # 兜底：提取文字过少（<200字），多半是扫描件/图片 PDF，记警告（不引入 OCR 重依赖）
        if len(raw_text.strip()) < 200:
            logger.warning("extract_text.text_too_short", text_length=len(raw_text.strip()))

        logger.info("extract_text.done", page_count=page_count, text_length=len(raw_text))
        return {"raw_text": raw_text, "page_count": page_count}
    except Exception as e:
        logger.error("extract_text.failed", error=str(e))
        raise
```

> 那个"文字 <200 字"的兜底，对应的是\*\*扫描件 / 纯图片 PDF\*\*——PyMuPDF 提不出文字。真实项目里不引入 PaddleOCR（太重，回顾依赖精简），而是记一条警告、让后续节点用已有文本继续尝试。这是"保持轻量、优雅降级"的取舍。

---

## 4.4.4 extract\_structured：结构化提取[¶](#444-extract_structured "Permanent link")

第四个节点把上一步的纯文本，交给 LLM 提取成结构化简历（4.2 的 `ResumeStructured`）。这是简历 Agent 第一次真正调用大模型：

```
async def extract_structured_node(state: ResumeState) -> dict:
    raw_text = state["raw_text"]
    # 超长截断：简历一般 1-2 页，截前 4000 字防止超出 context 且省 token
    text_for_llm = raw_text[:4000] if len(raw_text) > 4000 else raw_text
    prompt = EXTRACT_STRUCTURED_PROMPT.format(resume_text=text_for_llm)

    # 关键：拿一个「绑定了 ResumeStructured 结构」的模型（回顾 3.4 / 2.3）
    structured_llm = get_structured_llm("resume", ResumeStructured)

    structured_dict = None
    for attempt in range(2):                          # 最多尝试 2 次
        try:
            # ainvoke 后直接返回一个 ResumeStructured 对象（不是文本！）
            result = await structured_llm.ainvoke([
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ])
            if result is None:                        # ★ 结构化输出可能返回 None（见下方提示）
                raise ValueError("structured output returned None")
            structured_dict = result.model_dump()     # 转成普通字典，存进 State
            break                                     # 成功 → 跳出重试
        except Exception as e:
            if attempt == 0:
                logger.warning("extract_structured.retry", error=str(e))
                await asyncio.sleep(1)                 # 等 1 秒重试
            else:
                logger.warning("extract_structured.failed", error=str(e))

    if structured_dict is None:                       # 两次都失败 → 降级为空结构
        structured_dict = ResumeStructured(name="未能提取").model_dump()

    logger.info("extract_structured.done",
                name=structured_dict.get("name", ""),
                projects_count=len(structured_dict.get("projects", [])))
    return {"structured": structured_dict}
```

> ⚠️ **真实踩坑：结构化输出可能返回 `None`。** `with_structured_output`（底层 Function Calling）偶尔会"偷懒"——模型不调用工具、而是直接用文字回复，这时它返回的是 `None` 而不是对象，紧接着 `result.model_dump()` 就会抛 `'NoneType' object has no attribute 'model_dump'`。所以这里\*\*判 `None` + 重试 2 次\*\*：偶发的那一下，重试一次基本就过；两次都失败才降级。（这正是六维度节点早就用重试、而提取/总评最初没有时偶发翻车的原因。）

把前面学的都串起来看：

- **`get_structured_llm("resume", ResumeStructured)`** —— 3.4 的 LLM 工厂 + 2.3 的结构化输出。`"resume"` 路由到 DeepSeek，`ResumeStructured` 是输出目标。
- **`ainvoke([SystemMessage, HumanMessage])`** —— 2.3 的消息列表调用。系统消息给人设，人类消息给提取指令。
- **`result.model_dump()`** —— 把 LLM 返回的 Pydantic 对象转成字典存进 State（回顾 4.2 "State 存 dict 不存对象"）。
- **降级处理** —— 提取失败不让整个流程崩，返回空结构兜底。

---

## 4.4.5 当前阶段版代码：`backend/agents/resume/nodes.py`[¶](#445-backendagentsresumenodespy "Permanent link")

下面是 `nodes.py` 写到本节为止的完整内容（前 4 个节点）。4.5/4.6/4.7 会继续往里加节点。

```
# backend/agents/resume/nodes.py（阶段版：前 4 个节点）

import asyncio

from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.resume.state import ResumeState, ResumeStructured
from backend.agents.resume.prompts import SYSTEM_PROMPT, EXTRACT_STRUCTURED_PROMPT
from backend.core.llm_factory import get_structured_llm
from backend.core.logger import get_logger

logger = get_logger(__name__)
# 注：后续节点（4.5 起）会再 import DimensionScore / IssueList / 更多提示词 / get_llm / AsyncSessionLocal


# ── 节点①：upload_to_minio —— 本地模式空跑 ─────────────────────
async def upload_to_minio_node(state: ResumeState) -> dict:
    """文件已在本地临时路径，无需上传对象存储，直接跳过。"""
    logger.info("upload_to_minio.skip", review_id=state["review_id"], reason="local_mode")
    return {}     # 返回空字典：不更新任何 State 字段，流程照常往下走


# ── 节点②：download_pdf —— 本地模式空跑 ───────────────────────
async def download_pdf_node(state: ResumeState) -> dict:
    """文件已在 pdf_local_path，无需从对象存储下载，直接跳过。"""
    logger.info("download_pdf.skip", review_id=state["review_id"], reason="local_file_exists")
    return {}


# ── 节点③：extract_text —— PDF 文本提取 ───────────────────────
def _sync_extract_text(pdf_path: str) -> dict:
    """同步 PDF 文本提取（在线程池中运行）。特别处理双栏简历布局。"""
    import fitz                                       # PyMuPDF，导入名是 fitz

    doc = fitz.open(pdf_path)                         # 打开 PDF
    page_count = len(doc)                             # 页数
    all_text_parts = []

    for page in doc:                                  # 逐页处理
        # get_text("blocks")：每块 = (x0, y0, x1, y1, text, block_no, block_type)
        blocks = page.get_text("blocks")
        text_blocks = [b for b in blocks if b[6] == 0]   # block_type==0 → 文字块（排除图片块）
        if not text_blocks:
            continue

        # 判断双栏：按横坐标 x0 把块分到左半 / 右半
        page_width = page.rect.width
        midpoint   = page_width / 2
        left_blocks  = [b for b in text_blocks if b[0] < midpoint - 20]   # 偏左（留 20px 容差）
        right_blocks = [b for b in text_blocks if b[0] >= midpoint - 20]  # 偏右
        is_two_column = (                              # 左右都够多 + 右侧占比>30% → 双栏
            len(left_blocks) >= 2 and len(right_blocks) >= 2
            and len(right_blocks) / max(len(text_blocks), 1) > 0.3
        )

        if is_two_column:                             # 双栏：先读完左栏（按 y 上下），再读右栏
            left_sorted  = sorted(left_blocks,  key=lambda b: b[1])
            right_sorted = sorted(right_blocks, key=lambda b: b[1])
            page_text = (
                "\n".join(b[4].strip() for b in left_sorted  if b[4].strip())
                + "\n"
                + "\n".join(b[4].strip() for b in right_sorted if b[4].strip())
            )
        else:                                         # 单栏：按 y 从上到下读
            sorted_blocks = sorted(text_blocks, key=lambda b: b[1])
            page_text = "\n".join(b[4].strip() for b in sorted_blocks if b[4].strip())

        all_text_parts.append(page_text)

    doc.close()
    # 多页之间插入分页标记，便于后续区分
    raw_text = "\n\n---PAGE BREAK---\n\n".join(all_text_parts)
    return {"raw_text": raw_text, "page_count": page_count}


async def extract_text_node(state: ResumeState) -> dict:
    """异步节点：用线程池跑同步的 PDF 解析，避免阻塞事件循环。"""
    pdf_path = state["pdf_local_path"]
    try:
        loop = asyncio.get_running_loop()
        # run_in_executor：把同步阻塞的解析丢到线程池（回顾 2.1.4）
        result = await loop.run_in_executor(None, _sync_extract_text, pdf_path)
        raw_text   = result["raw_text"]
        page_count = result["page_count"]

        # 兜底：文字过少多半是扫描件/图片 PDF（不引入 OCR 重依赖，仅告警）
        if len(raw_text.strip()) < 200:
            logger.warning("extract_text.text_too_short", text_length=len(raw_text.strip()))

        logger.info("extract_text.done", page_count=page_count, text_length=len(raw_text))
        return {"raw_text": raw_text, "page_count": page_count}
    except Exception as e:
        logger.error("extract_text.failed", error=str(e))
        raise


# ── 节点④：extract_structured —— LLM 结构化提取 ───────────────
async def extract_structured_node(state: ResumeState) -> dict:
    """用 LLM Function Calling 把原始文本提取成结构化简历（ResumeStructured）。"""
    raw_text = state["raw_text"]
    # 超长截断：截前 4000 字，防止超出 context 并省 token
    text_for_llm = raw_text[:4000] if len(raw_text) > 4000 else raw_text
    prompt = EXTRACT_STRUCTURED_PROMPT.format(resume_text=text_for_llm)

    # 拿一个绑定了 ResumeStructured 结构的模型（3.4 工厂 + 2.3 结构化输出）
    structured_llm = get_structured_llm("resume", ResumeStructured)

    structured_dict = None
    for attempt in range(2):                          # 最多尝试 2 次（结构化输出偶发返回 None）
        try:
            result = await structured_llm.ainvoke([
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ])
            if result is None:                        # 模型没调用工具 → 返回 None
                raise ValueError("structured output returned None")
            structured_dict = result.model_dump()     # 转字典存进 State
            break
        except Exception as e:
            if attempt == 0:
                logger.warning("extract_structured.retry", error=str(e))
                await asyncio.sleep(1)
            else:
                logger.warning("extract_structured.failed", error=str(e))

    if structured_dict is None:                       # 两次都失败 → 降级为空结构
        structured_dict = ResumeStructured(name="未能提取").model_dump()

    logger.info("extract_structured.done",
                name=structured_dict.get("name", ""),
                projects_count=len(structured_dict.get("projects", [])))
    return {"structured": structured_dict}


# ── 模块自测：实测 PDF 文本提取（离线，不需大模型）──────────────
if __name__ == "__main__":
    import fitz

    # 造一个简历样例 PDF
    _doc = fitz.open()
    _page = _doc.new_page()
    _page.insert_text((50, 60),
        "张三  后端开发工程师\n邮箱：zhangsan@example.com\n求职意向：Java 后端开发\n\n"
        "技能\n熟悉 Java、Spring Boot、MySQL、Redis\n\n"
        "项目经历\n电商系统  后端开发  2023.06 - 2023.12\n"
        "负责订单与库存模块，使用 Spring Boot + Redis，QPS 提升 30%",
        fontsize=11, fontname="china-s")
    _doc.save("/tmp/sample_resume.pdf")
    _doc.close()

    # 跑真实的 extract_text_node
    _result = asyncio.run(extract_text_node({"pdf_local_path": "/tmp/sample_resume.pdf"}))
    print("page_count:", _result["page_count"])
    print("raw_text 长度:", len(_result["raw_text"]))
    print("含 Spring Boot:", "Spring Boot" in _result["raw_text"])
    print("含 QPS 提升 30%:", "QPS 提升 30%" in _result["raw_text"])
```

---

## 4.4.6 ✅ 测试[¶](#446 "Permanent link")

### 测试 extract\_text（离线，实测）[¶](#extract_text "Permanent link")

运行模块自测（需先 `pip install pymupdf`）：

```
python -m backend.agents.resume.nodes
```

实际输出：

```
page_count: 1
raw_text 长度: 164
含 Spring Boot: True
含 QPS 提升 30%: True
```

PDF 被成功提取成文本，关键内容（技术栈、量化亮点）都在——`extract_text` 节点工作正常。

### 测试 extract\_structured（需 DeepSeek Key）[¶](#extract_structured-deepseek-key "Permanent link")

结构化提取要真正调用大模型，需在 `.env.local` 配好 `DEEPSEEK_API_KEY`。测试代码：

```
# 需要真实 DEEPSEEK_API_KEY
import asyncio
from backend.agents.resume.nodes import extract_text_node, extract_structured_node

async def main():
    state = {"pdf_local_path": "/tmp/sample_resume.pdf"}
    state.update(await extract_text_node(state))          # 先提取文本
    result = await extract_structured_node(state)         # 再结构化
    s = result["structured"]
    print("姓名:", s["name"])
    print("技能:", s["skills_list"])
    print("项目数:", len(s["projects"]))

asyncio.run(main())
```

预期输出（大致）：

```
姓名: 张三
技能: ['Java', 'Spring Boot', 'MySQL', 'Redis']
项目数: 1
```

> ⚠️ 这一步需要真实 API Key 才能跑出结果。`extract_text` 的离线测试已经证明 PDF 解析正常；`extract_structured` 的逻辑（截断、结构化绑定、降级）也已写好，接上 Key 即可验证真实提取效果。

---

## 章节总结[¶](#_2 "Permanent link")

本节我们写好了简历 Agent 的前 4 个节点：

- **两个本地空跑节点**：`return {}` 不做事，保留以对齐真实代码、并作为对象存储的扩展预留点。
- **`extract_text`**：PyMuPDF 提取文本，按 x/y 坐标检测并处理\*\*双栏布局\*\*，用 `run_in_executor` 把同步解析丢线程池；文字过少时优雅告警（不引入 OCR 重依赖）。
- **`extract_structured`**：第一次真正调大模型——`get_structured_llm` + `ResumeStructured` 结构化提取，`model_dump()` 转字典存 State，失败降级为空结构。
- **测试**：实测了 PDF 文本提取（离线）；结构化提取给出测试代码并标注需 Key。

下一节 `4.5 六维度并行评审`，我们写本章性能重点——`run_six_dimensions` 节点：用 `asyncio.gather` 同时发起 6 个维度的 LLM 评分，并算加权综合分。
