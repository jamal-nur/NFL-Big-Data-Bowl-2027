UV ?= uv
PORT ?= 2718
NOTEBOOK ?= notebooks/data_analysis.py
NOTEBOOK_DIR ?= notebooks

.PHONY: notebook app check

# Editable server with directory home page, accessible only from this machine.
notebook:
	$(UV) run --locked marimo edit $(NOTEBOOK_DIR) --host 127.0.0.1 --port $(PORT)

# Read-only presentation mode (not the notebook editor).
app:
	$(UV) run --locked marimo run $(NOTEBOOK) --host 127.0.0.1 --port $(PORT)

check:
	$(UV) run --locked marimo check $(NOTEBOOK)
