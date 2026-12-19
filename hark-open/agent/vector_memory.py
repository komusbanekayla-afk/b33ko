"""Vector memory with local deterministic embeddings + keyword fallback.
Uses provider embeddings only if explicitly configured; else local hash vectors.
Stdlib only (no numpy): cosine over sparse hashed vectors."""
import hashlib
import math
import os

DIM = 256


def embed(text):
    vec = {}
    for tok in (text or "").lower().split():
        h = int(hashlib.sha256(tok.encode()).hexdigest(), 16) % DIM
        vec[h] = vec.get(h, 0) + 1.0
    norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
    return {k: v / norm for k, v in vec.items()}


def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(k, 0.0) for k, v in a.items())


class VectorMemory:
    def __init__(self, memory):
        self.memory = memory
        self.enabled = os.getenv("HARK_VECTOR_MEMORY", "1") == "1"

    def recall_ranked(self, query, limit=10):
        facts = self.memory.all_facts(500)
        if not self.enabled or not facts:
            return self.memory.recall(query, limit)
        q = embed(query)
        scored = sorted(((cosine(q, embed(f)), f) for f in facts), reverse=True)
        vec = [f for s, f in scored[:limit] if s > 0]
        if not vec:
            return self.memory.recall(query, limit)  # keyword fallback
        return vec
