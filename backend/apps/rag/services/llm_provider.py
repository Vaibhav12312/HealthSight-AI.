from abc import ABC, abstractmethod
import os
from typing import Any

class BaseLLMProvider(ABC):
    provider_name: str = "base"
    @abstractmethod
    def generate(self, *, system_prompt: str, user_prompt: str, retrieved_chunks: list[dict[str, Any]]) -> str:
        raise NotImplementedError

class MockClinicalLLMProvider(BaseLLMProvider):
    provider_name = "mock-grounded-clinical-adapter"
    def generate(self, *, system_prompt: str, user_prompt: str, retrieved_chunks: list[dict[str, Any]]) -> str:
        if not retrieved_chunks:
            return "No relevant indexed medical reference documents met the retrieval threshold for your query. Please upload verified reference documents or consult a qualified clinician."
        lines = ["Based on the retrieved HealthSight knowledge base references (informational summary only):", ""]
        for idx, ch in enumerate(retrieved_chunks[:3], start=1):
            m = ch.get("metadata", {})
            snip = ch.get("text", "").strip().replace("\n", " ")[:260]
            lines.append(f"[{idx}] {m.get('source_title', 'Document')} ({m.get('section', 'General')}): {snip}")
        lines.extend(["", "Clinical Notice: Informational decision support only; does not replace licensed clinical judgment."])
        return "\n".join(lines)

class OpenAICompatibleLLMProvider(BaseLLMProvider):
    def __init__(self, *, api_key, model, base_url="", temperature=0.2, max_tokens=900):
        self.api_key, self.model, self.temperature, self.max_tokens = api_key, model, temperature, max_tokens
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")
        self.provider_name = f"openai:{model}"
    def generate(self, *, system_prompt, user_prompt, retrieved_chunks) -> str:
        import httpx
        r = httpx.post(f"{self.base_url}/chat/completions", headers={"Authorization": f"Bearer {self.api_key}"}, json={"model": self.model, "temperature": self.temperature, "max_tokens": self.max_tokens, "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]}, timeout=30.0)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

class AnthropicLLMProvider(BaseLLMProvider):
    def __init__(self, *, api_key, model, temperature=0.2, max_tokens=900):
        self.api_key, self.model, self.temperature, self.max_tokens = api_key, model, temperature, max_tokens
        self.provider_name = f"anthropic:{model}"
    def generate(self, *, system_prompt, user_prompt, retrieved_chunks) -> str:
        import httpx
        r = httpx.post("https://api.anthropic.com/v1/messages", headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01"}, json={"model": self.model, "max_tokens": self.max_tokens, "temperature": self.temperature, "system": system_prompt, "messages": [{"role": "user", "content": user_prompt}]}, timeout=30.0)
        r.raise_for_status()
        return "".join(b.get("text", "") for b in r.json().get("content", []) if b.get("type") == "text")

def get_llm_provider() -> BaseLLMProvider:
    try:
        from django.conf import settings
        p, key, model, url, temp, mtok = settings.LLM_PROVIDER.lower(), settings.LLM_API_KEY, settings.LLM_MODEL, settings.LLM_API_BASE_URL, settings.LLM_TEMPERATURE, settings.LLM_MAX_TOKENS
    except Exception:
        p, key, model, url, temp, mtok = os.environ.get("LLM_PROVIDER", "mock").lower(), os.environ.get("LLM_API_KEY", ""), os.environ.get("LLM_MODEL", "gpt-4o-mini"), "", 0.2, 900
    if p in {"openai", "openai_compatible"} and key:
        return OpenAICompatibleLLMProvider(api_key=key, model=model, base_url=url, temperature=temp, max_tokens=mtok)
    if p == "anthropic" and key:
        return AnthropicLLMProvider(api_key=key, model=model, temperature=temp, max_tokens=mtok)
    return MockClinicalLLMProvider()
