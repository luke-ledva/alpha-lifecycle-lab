PYTHON ?= python
.PHONY: test lint types demo verify figures dashboard
test:
	$(PYTHON) -m pytest -q
lint:
	$(PYTHON) -m ruff check .
types:
	$(PYTHON) -m mypy src
demo:
	PYTHONPATH=src $(PYTHON) scripts/demo.py --out data/demo
	PYTHONPATH=src $(PYTHON) scripts/demo_decay.py --out data/demo_decay
verify:
	$(PYTHON) scripts/verify.py
	$(PYTHON) scripts/verify_decay.py
figures:
	$(PYTHON) scripts/figures.py
	$(PYTHON) scripts/figures_decay.py
dashboard:
	$(PYTHON) -m streamlit run dashboard/app.py
