"""LLM client: Ollama default, OpenAI-compatible, lazy import, timeouts."""
import os
import time


class LLMError(Exception):
    pass


class LLM:
    def __init__(self, model=None, provider=None, base_url=None, api_key=None, timeout=60):
        self.provider = provider or os.getenv("LLM_PROVIDER", "ollama")
        if base_url is None:
            if self.provider == "ollama":
                base_url = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
            elif self.provider == "groq":
                base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
            elif self.provider == "openrouter":
                base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
            else:
                base_url = os.getenv("LLM_BASE_URL") or None
        if api_key is None:
            api_key = {"groq": os.getenv("GROQ_API_KEY", ""),
                       "openrouter": os.getenv("OPENROUTER_API_KEY", "")}.get(
                self.provider, os.getenv("LLM_API_KEY", "not-needed"))
        self.model = model or os.getenv("LLM_MODEL", "llama3.1")
        self.base_url = base_url
        self.api_key = api_key
        self.timeout = int(os.getenv("LLM_TIMEOUT", str(timeout)))
        self._client = None
        self.last_provider = None
        self.last_latency_ms = None

    @property
    def client(self):
        if self._client is None:
            from openai import OpenAI  # lazy: tests run without it
            self._client = OpenAI(base_url=self.base_url, api_key=self.api_key,
                                  timeout=self.timeout)
        return self._client

    def chat(self, messages, tools=None, model=None):
        t0 = time.time()
        try:
            kwargs = dict(model=model or self.model, messages=messages)
            if tools:
                kwargs["tools"] = tools
                kwargs["tool_choice"] = "auto"
            resp = self.client.chat.completions.create(**kwargs)
            self.last_provider = f"{self.provider}:{kwargs['model']}"
            return resp.choices[0].message
        except Exception as e:
            raise LLMError(f"{self.provider} error: {type(e).__name__}: {e}")
        finally:
            self.last_latency_ms = int((time.time() - t0) * 1000)
