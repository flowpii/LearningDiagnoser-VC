# tests/test_h2_verify_materials.py
# H2 验证材料前置打通：MaterialSmith 在制定材料阶段就生成 verify 验证要素，
# Examiner 优先承接这些 verify 材料，只为缺失子模型补题。
from backend.agents.examiner.graph import run_examiner
from backend.agents.material_smith.nodes import _material_dict, template_fallback


def _graph_two() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "name": "输入概念", "model_type": "discriminative"},
            {"id": "sm3", "role": "relation", "name": "联结模型", "model_type": "associative",
             "relation_type": "nonlinear", "mediators": ["topK"]},
        ],
        "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm3"],
    }


class FakeExaminerLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeExaminerLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def test_material_dict_keeps_verify_fields():
    slot = {"material_id": "mat_sm1_verify_1", "submodel_id": "sm1", "type": "verify", "index": 1}
    out = _material_dict(
        {
            "title": "验证",
            "content": "未见情境题：请判断 X",
            "expected_answer": "按判据判断 X",
            "reasoning": "先归类再推测",
            "kind": "learn",
        },
        slot,
        _graph_two(),
    )
    assert out["expected_answer"] == "按判据判断 X"
    assert out["reasoning"] == "先归类再推测"
    assert out["kind"] == "learn"

    non_verify = _material_dict(
        {"title": "上料", "content": "上层材料", "kind": "learn"},
        {**slot, "material_id": "mat_sm1_upper_1", "type": "upper"},
        _graph_two(),
    )
    assert non_verify["kind"] is None


def test_template_fallback_verify_has_validation_fields():
    graph = _graph_two()
    slot = {"material_id": "mat_sm1_verify_1", "submodel_id": "sm1", "type": "verify", "index": 1}
    fb = template_fallback(graph, slot)
    assert fb["expected_answer"]
    assert fb["reasoning"]
    assert fb["kind"] == "learn"


async def test_examiner_reuses_verify_material_without_llm():
    materials = [
        {
            "material_id": "mat_sm1_verify_1",
            "submodel_id": "sm1",
            "type": "verify",
            "title": "验证·输入概念",
            "content": "未见情境：一个新材料是否属于输入概念？请说明判据。",
            "expected_answer": "按输入内涵的共有属性判别",
            "reasoning": "先抽取输入空间信号再归类",
            "kind": "learn",
        },
        {
            "material_id": "mat_sm3_verify_1",
            "submodel_id": "sm3",
            "type": "verify",
            "title": "验证·联结模型",
            "content": "未见情境：参数翻倍后输出方向如何变化？",
            "expected_answer": "按非线性关系推测变化方向",
            "reasoning": "先归类两个输入概念，再按映射规律推测",
            "kind": "learn",
        },
    ]
    fake = FakeExaminerLLM([RuntimeError("全部子模型已有 verify 材料，不应调用 LLM")])
    report = await run_examiner(_graph_two(), materials=materials, llm=fake)
    assert fake.calls == 0
    by_sid = {i["submodel_id"]: i for i in report["items"]}
    assert by_sid["sm1"]["question"] == materials[0]["content"]
    assert by_sid["sm1"]["expected_answer"] == "按输入内涵的共有属性判别"
    assert by_sid["sm1"]["source"] == "material_smith"
    assert by_sid["sm3"]["question"] == materials[1]["content"]
    assert by_sid["sm3"]["reasoning"] == "先归类两个输入概念，再按映射规律推测"


async def test_examiner_llm_only_fills_missing_submodels():
    materials = [
        {
            "material_id": "mat_sm1_verify_1",
            "submodel_id": "sm1",
            "type": "verify",
            "title": "验证·输入概念",
            "content": "制定材料阶段的验证题",
            "expected_answer": "要点A",
            "reasoning": "过程A",
            "kind": "learn",
        }
    ]
    fake = FakeExaminerLLM(
        [
            {
                "items": [
                    {
                        "submodel_id": "sm3",
                        "question": "新情境下关系方向如何变化？",
                        "expected_answer": "按非线性关系推测",
                        "reasoning": "依映射规律",
                        "kind": "learn",
                    }
                ]
            }
        ]
    )
    report = await run_examiner(_graph_two(), materials=materials, llm=fake)
    assert fake.calls == 1
    by_sid = {i["submodel_id"]: i for i in report["items"]}
    assert by_sid["sm1"]["question"] == "制定材料阶段的验证题"
    assert by_sid["sm3"]["question"] == "新情境下关系方向如何变化？"
    assert by_sid["sm3"]["expected_answer"] == "按非线性关系推测"
