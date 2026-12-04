"""Smoke tests: verify the environment is usable before real code lands."""

import numpy as np


def test_package_importable() -> None:
    import legal_search

    assert legal_search.__version__


def test_core_dependencies_import() -> None:
    import faiss  # noqa: F401
    import rank_bm25  # noqa: F401
    import sentence_transformers  # noqa: F401
    import sklearn  # noqa: F401
    import yaml  # noqa: F401


def test_torch_is_cpu_build() -> None:
    import torch

    assert not torch.cuda.is_available()


def test_faiss_matches_numpy_inner_product() -> None:
    """FAISS exact inner-product search must agree with brute-force NumPy."""
    import faiss

    rng = np.random.default_rng(42)
    docs = rng.standard_normal((200, 32)).astype(np.float32)
    queries = rng.standard_normal((5, 32)).astype(np.float32)
    docs /= np.linalg.norm(docs, axis=1, keepdims=True)
    queries /= np.linalg.norm(queries, axis=1, keepdims=True)

    k = 10
    np_top = np.argsort(-(queries @ docs.T), axis=1)[:, :k]

    index = faiss.IndexFlatIP(docs.shape[1])
    index.add(docs)
    _, faiss_top = index.search(queries, k)

    np.testing.assert_array_equal(np_top, faiss_top)
