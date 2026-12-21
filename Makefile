# Thin wrapper: all logic lives in run.py (works on Windows PowerShell without make).
PYTHON ?= python

.PHONY: setup test demo bench

setup:
	$(PYTHON) run.py setup

test:
	$(PYTHON) run.py test

demo:
	$(PYTHON) run.py demo

bench:
	$(PYTHON) run.py bench
