"""Local retrieval layer (Iteration 4): persisted FTS5 trigram index.

Public API
----------
``RetrievalIndex``
    - ``RetrievalIndex.build(cleaned_dir, out_path, config_path, manifest_path=None)``
    - ``RetrievalIndex.open(index_path, config_path=None)``
    - ``index.search(query, limit=5) -> list[dict]``

The package uses only the Python standard library, PyYAML and the frozen
helpers of ``premise_distill.cleaning.retrieval_smoke``.  It never reads
``$XINSHEN_CORPUS_DIR``, never touches the network and never returns chunk
text; only ``text_index`` is indexed.
"""

from premise_distill.retrieval.index import SCHEMA_VERSION, RetrievalIndex

__all__ = ["RetrievalIndex", "SCHEMA_VERSION"]
