.PHONY: test lint check

PY ?= python

test:
	$(PY) -m pytest -q

lint:
	$(PY) -m mypy

# CI 门禁：测试与类型检查都过才算通过（任一失败 make 即中断）
check: test lint
