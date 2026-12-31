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
	PYTHONPATH=src $(PYTHON) scripts/demo_information.py --out data/demo_information
verify:
	$(PYTHON) scripts/verify.py
	$(PYTHON) scripts/verify_decay.py
	$(PYTHON) scripts/verify_information.py
figures:
	$(PYTHON) scripts/figures.py
	$(PYTHON) scripts/figures_decay.py
	$(PYTHON) scripts/figures_information.py
dashboard:
	$(PYTHON) -m streamlit run dashboard/app.py
