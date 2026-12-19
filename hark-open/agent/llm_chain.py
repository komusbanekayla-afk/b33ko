"""Ordered environment-configured LLM fallback: backoff, jitter, circuit breaker."""
import os
import random
import time
from .llm import LLM, LLMError


def parse_fallback(spec):
    """'prov:model,prov:model' -> [(prov, model)]. Ignores malformed parts."""
    out = []
    for part in (spec or "").split(","):
        part = part.strip()
        if ":" not in part:
            continue
        prov, _, model = part.partition(":")
        prov, model = prov.strip(), model.strip()
        if prov and model:
            out.append((prov, model))
    return out


class CircuitBreaker:
    """Opens after N consecutive failures; half-opens after cooldown."""

    def __init__(self, threshold=3, cooldown=60):
        self.threshold = threshold
        self.cooldown = cooldown
        self.failures = {}
        self.opened = {}

    def allow(self, key):
        if key in self.opened and time.time() - self.opened[key] < self.cooldown:
            return False
        return True

    def record(self, key, ok):
        if ok:
            self.failures.pop(key, None)
            self.opened.pop(key, None)
        else:
            self.failures[key] = self.failures.get(key, 0) + 1
            if self.failures[key] >= self.threshold:
                self.opened[key] = time.time()


def backoff_delay(attempt, base=1.0, cap=30.0):
    return min(cap, base * (2 ** attempt)) + random.uniform(0, 1.0)


class FallbackLLM:
    """Try providers in order; report which one answered."""

    def __init__(self, chain=None, factory=None, breaker=None, sleep=None):
        if chain is None:
            chain = parse_fallback(os.getenv("LLM_FALLBACK", "")) or [
                (os.getenv("LLM_PROVIDER", "ollama"), os.getenv("LLM_MODEL", "llama3.1"))]
        self.chain = chain
        self.factory = factory or (lambda p, m: LLM(provider=p, model=m))
        self.last_provider = None
        self.attempts = []
        self.breaker = breaker or CircuitBreaker()
        self.sleep = sleep or time.sleep

    def chat(self, messages, tools=None):
        self.attempts = []
        errors = []
        for i, (prov, model) in enumerate(self.chain):
            key = f"{prov}:{model}"
            if not self.breaker.allow(key):
                self.attempts.append({"provider": key, "ok": False,
                                      "error": "circuit-open: skipped"})
                continue
            if i > 0:
                self.sleep(backoff_delay(i - 1))
            llm = self.factory(prov, model)
            try:
                msg = llm.chat(messages, tools=tools)
                self.last_provider = getattr(llm, "last_provider", None) or f"{prov}:{model}"
                self.attempts.append({"provider": self.last_provider, "ok": True,
                                      "latency_ms": getattr(llm, "last_latency_ms", None)})
                self.breaker.record(f"{prov}:{model}", True)
                return msg
            except Exception as e:
                self.attempts.append({"provider": f"{prov}:{model}", "ok": False,
                                      "error": f"{type(e).__name__}: {e}"[:200]})
                self.breaker.record(f"{prov}:{model}", False)
                errors.append(f"{prov}:{model} -> {e}")
        raise LLMError("all providers failed: " + " | ".join(errors)[:800])
