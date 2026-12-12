PYTHON ?= python3

run:
	$(PYTHON) experimentos.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +