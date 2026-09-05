"""In-process TF-IDF store. Local, no API cost. Swap for Chroma + MiniLM later."""

from __future__ import annotations

import math
from collections import Counter, defaultdict

from backend.ingest import Chunk, tokenize


class TfidfStore:
    def __init__(self) -> None:
        self.chunks: list[Chunk] = []
        self.df: dict[str, int] = defaultdict(int)
        self.vectors: list[dict[str, float]] = []

    def add(self, chunks: list[Chunk]) -> None:
        self.chunks.extend(chunks)
        self._reindex()

    def reset(self) -> None:
        self.chunks = []
        self._reindex()

    def _reindex(self) -> None:
        self.df = defaultdict(int)
        tfs = []
        for ch in self.chunks:
            tf = Counter(tokenize(ch.text))
            tfs.append(tf)
            for term in tf:
                self.df[term] += 1
        n = max(1, len(self.chunks))
        self.vectors = []
        for tf in tfs:
            vec = {
                t: (cnt / max(1, sum(tf.values()))) * (1.0 + math.log((n + 1) / (self.df[t] + 1)))
                for t, cnt in tf.items()
            }
            self.vectors.append(vec)

    def search(self, query: str, k: int = 4) -> list[tuple[Chunk, float]]:
        qtf = Counter(tokenize(query))
        n = max(1, len(self.chunks))
        qv = {
            t: (cnt / max(1, sum(qtf.values()))) * (1.0 + math.log((n + 1) / (self.df.get(t, 0) + 1)))
            for t, cnt in qtf.items()
        }
        scored = []
        for ch, dv in zip(self.chunks, self.vectors, strict=True):
            scored.append((ch, _cos(qv, dv)))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [row for row in scored[:k] if row[1] > 0]


def _cos(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(a[t] * b.get(t, 0.0) for t in a)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


STORE = TfidfStore()
