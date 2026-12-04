"""Dense text encoders with model-specific input prefixes and on-disk caching.

Prefixes are part of the model contract and are applied here, never by callers:
e5 models expect "query: " for queries and "passage: " for documents.
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("HF_HOME", str(ROOT / "models"))  # keep model cache inside the project
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")


@dataclass(frozen=True)
class ModelSpec:
    """Static description of an embedding model."""

    key: str
    hf_id: str
    query_prefix: str = ""
    passage_prefix: str = ""
    max_seq_length: int = 512
    note: str = ""


MODELS: dict[str, ModelSpec] = {
    "e5-small": ModelSpec("e5-small", "intfloat/multilingual-e5-small", "query: ", "passage: ", 512,
                          "multilingual, 118M params, 384-d"),
    "e5-base": ModelSpec("e5-base", "intfloat/multilingual-e5-base", "query: ", "passage: ", 512,
                         "multilingual, 278M params, 768-d"),
    "minilm-l12": ModelSpec("minilm-l12", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                            "", "", 128, "multilingual paraphrase model, 118M params, 384-d, short context"),
    "bert-tr-nli": ModelSpec("bert-tr-nli", "emrecan/bert-base-turkish-cased-mean-nli-stsb-tr",
                             "", "", 512, "Turkish BERT fine-tuned on Turkish NLI/STS, 110M params, 768-d"),
}


class SentenceModel(Protocol):
    """The subset of the SentenceTransformer API we rely on (allows test doubles)."""

    def encode(self, sentences: list[str], batch_size: int, normalize_embeddings: bool,
               show_progress_bar: bool, convert_to_numpy: bool) -> np.ndarray: ...


class Encoder:
    """Encode queries/passages with the right prefixes; cache passage embeddings on disk."""

    def __init__(self, spec: ModelSpec, model: SentenceModel | None = None,
                 cache_dir: Path | None = ROOT / "data" / "processed" / "embeddings",
                 batch_size: int = 32) -> None:
        self.spec = spec
        self.batch_size = batch_size
        self.cache_dir = cache_dir
        if model is None:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(spec.hf_id, device="cpu")
            model.max_seq_length = spec.max_seq_length  # type: ignore[attr-defined]
        self.model = model

    def _encode(self, texts: list[str]) -> np.ndarray:
        emb = self.model.encode(texts, batch_size=self.batch_size, normalize_embeddings=True,
                                show_progress_bar=False, convert_to_numpy=True)
        return np.asarray(emb, dtype=np.float32)

    def encode_queries(self, texts: Sequence[str]) -> np.ndarray:
        """Embed queries (with the model's query prefix)."""
        return self._encode([self.spec.query_prefix + t for t in texts])

    def encode_passages(self, texts: Sequence[str]) -> np.ndarray:
        """Embed passages (with the passage prefix); cached by content hash."""
        inputs = [self.spec.passage_prefix + t for t in texts]
        path = self._cache_path(inputs)
        if path is not None and path.exists():
            return np.load(path)
        emb = self._encode(inputs)
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            np.save(path, emb)
        return emb

    def _cache_path(self, inputs: list[str]) -> Path | None:
        if self.cache_dir is None:
            return None
        h = hashlib.sha256()
        h.update(f"{self.spec.hf_id}|{self.spec.max_seq_length}".encode())
        for t in inputs:
            h.update(b"\x00" + t.encode("utf-8"))
        return self.cache_dir / f"{self.spec.key}_{h.hexdigest()[:16]}.npy"
