"""每条规则配一个反例；先建一份干净材料集，再逐项破坏。"""
from learningdiagnoser.validators.material_rules import (
    is_clean,
    validate_material,
    validate_materials,
)


def graph():
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
             "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
             "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
            {"id": "sm3", "role": "relation", "model_type": "associative",
             "relation_type": "nonlinear", "mediators": ["topK"],
             "materials_required": ["upper", "factor", "relation", "verify"]},
        ],
    }


def mat(**kw):
    base = {
        "material_id": "m", "submodel_id": "sm1", "type": "positive",
        "title": "t", "content": "", "align": {}, "causal": None,
    }
    base.update(kw)
    return base


CAUSAL = {"cause": "两路合并", "effect": "归入 Hybrid"}


def clean_materials():
    """干净集：负例必须逐字引用靶图负概念，否则 M3 会先把「干净集」拦下。"""
    return [
        mat(type="upper", content="若并行两路召回且合并后统一排序，属 Hybrid 召回"),
        mat(type="positive", content="A 系统跑 BM25 加向量并合并，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="positive", content="B 系统关键词与语义双路，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="positive", content="C 系统两路结果混排后再截断，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="negative", content="D 系统只跑一路向量直接取 topK，属单路向量召回，不是 Hybrid 召回",
            causal=CAUSAL),
        mat(type="negative", content="E 系统关键词与向量串行只用一路，仍属单路向量召回，不是 Hybrid 召回",
            causal=CAUSAL),
        mat(type="contrast", content="长尾查询下的两路对比",
            align={"lower_refs": ["pos1", "neg1"]}, causal=CAUSAL),
        mat(type="verify", content="新场景：已有三路召回，再增加一路会怎样"),
        mat(submodel_id="sm3", type="upper", content="召回通路数增加，召回率非线性上升"),
        mat(submodel_id="sm3", type="factor", content="输入通路数，中介 topK",
            variables=["topK"]),
        mat(submodel_id="sm3", type="relation", content="非线性正相关，边际递减",
            relation_type="nonlinear", causal=CAUSAL),
        mat(submodel_id="sm3", type="verify", content="新场景：把过滤条件收紧会怎样"),
    ]


def codes(materials, g=None):
    return {i.code for i in validate_materials(g or graph(), materials)}


def test_clean_set_passes():
    assert is_clean(graph(), clean_materials())


def test_m1_missing_type():
    materials = [m for m in clean_materials() if m["type"] != "contrast"]
    assert "material_type_missing" in codes(materials)


def test_m2_positive_too_few():
    materials = [m for m in clean_materials()
                 if not (m["type"] == "positive" and m["submodel_id"] == "sm1")]
    assert "positive_too_few" in codes(materials)


def test_m2b_positive_missing_concept():
    materials = clean_materials()
    materials[1]["content"] = "A 系统跑 BM25 加向量并合并"
    assert "positive_missing_concept" in codes(materials)


def test_m2b_negative_missing_negation():
    materials = clean_materials()
    materials[4]["content"] = "D 系统只跑向量，属于 Hybrid 召回"
    assert "negative_missing_negation" in codes(materials)


def test_m3_negative_not_from_graph():
    materials = clean_materials()
    materials[4]["content"] = "D 系统只跑向量，不是 混合检索"
    assert "negative_not_from_graph" in codes(materials)


def test_m4_contrast_needs_exactly_two():
    materials = clean_materials()
    materials[6]["align"]["lower_refs"] = ["pos1"]
    assert "contrast_needs_two_examples" in codes(materials)


def test_m5_causal_missing():
    materials = clean_materials()
    materials[5]["causal"] = None
    assert "causal_missing" in codes(materials)


def test_m6_factor_variable_out_of_mediators():
    materials = clean_materials()
    materials[9]["variables"] = ["topK", "查询改写质量"]
    assert "factor_mediator_mismatch" in codes(materials)


def test_m7_relation_type_mismatch():
    materials = clean_materials()
    materials[10]["relation_type"] = "linear"
    assert "relation_type_mismatch" in codes(materials)


def test_m7_relation_direction_missing():
    materials = clean_materials()
    materials[10]["content"] = "通路数会影响召回率"
    assert "relation_direction_missing" in codes(materials)


def test_m8_verify_duplicates_example():
    materials = clean_materials()
    materials[7]["content"] = materials[1]["content"]
    assert "verify_duplicates_example" in codes(materials)


def test_unknown_submodel_is_reported():
    issues = validate_material(graph(), mat(submodel_id="sm_ghost"))
    assert [i.code for i in issues] == ["submodel_not_found"]
