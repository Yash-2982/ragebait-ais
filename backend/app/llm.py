from __future__ import annotations

import os
from typing import Any, Dict, List
import httpx
from dotenv import load_dotenv

load_dotenv()


class LLMError(Exception):
    pass


class OpenRouterLLM:
    """
    Minimal OpenRouter wrapper (OpenAI-compatible).
    Uses:
      - OPENROUTER_API_KEY (required)
      - OPENROUTER_MODEL (optional, default set below)
      - OPENROUTER_SITE_URL (optional)
      - OPENROUTER_APP_NAME (optional)
    """
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        if not self.api_key:
            raise LLMError("Missing OPENROUTER_API_KEY")

        self.model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini").strip()
        self.base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").strip()

        self.site_url = os.getenv("OPENROUTER_SITE_URL", "").strip()
        self.app_name = os.getenv("OPENROUTER_APP_NAME", "debatefarm").strip()

    def _headers(self) -> Dict[str, str]:
        h = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        if self.site_url:
            h["HTTP-Referer"] = self.site_url
        if self.app_name:
            h["X-Title"] = self.app_name
        return h

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.8,
        max_tokens: int = 400,
        response_format_json: bool = False,
    ) -> str:
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        if response_format_json:
            payload["response_format"] = {"type": "json_object"}

        url = f"{self.base_url}/chat/completions"

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=self._headers(), json=payload)

        if resp.status_code >= 400:
            raise LLMError(f"OpenRouter error {resp.status_code}: {resp.text[:400]}")

        data = resp.json()
        try:
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            raise LLMError(f"Unexpected OpenRouter response shape: {e}")