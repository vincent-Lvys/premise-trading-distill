"""Cleaning pipeline v0 (Iteration 2): deterministic L1 -> L2 corpus layer.

Modules
-------
- ``config``: load ``config/cleaning.yaml`` (optional PyYAML dependency).
- ``normalize``: pure text normalization / PII masking / hashing helpers.
- ``parse``: manifest-driven source parsers producing atomic units.
- ``pipeline``: exclusions, chunking, dispositions and the four output files.
- ``verify``: determinism / provenance / accounting / hygiene / gaps checks.
- ``retrieval_smoke``: frozen FTS5 trigram helper shared with the ablation
  script (owned by the eval track; not imported here).
"""

from premise_distill.cleaning.config import load_config
from premise_distill.cleaning.pipeline import OUTPUT_FILES, run_cleaning, tree_digest

__all__ = ["OUTPUT_FILES", "load_config", "run_cleaning", "tree_digest"]
