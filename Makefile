# Iteration 8 end-to-end demo entry points (run from the repository root).
DEMO_OUT ?= examples/demo

.PHONY: demo demo-check skill-check test eval eval-check scan-history

demo:
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir "$(DEMO_OUT)"

demo-check:
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --check

skill-check:
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_skill.py

test:
	env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider

eval:
	env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all

eval-check:
	env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json

scan-history:
	PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_history.py
