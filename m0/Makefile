.PHONY: test lint check

PY := python

test:
	$(PY) -m pytest -q m0/tests

lint:
	$(PY) -m mypy m0/validator

# 金标 + 草案的结构体检：M0 验收门槛第 1 条的回归入口
check:
	$(PY) -m pytest -q m0/tests/test_target_graph.py m0/tests/test_gold_drafts.py
