from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class GeminiClient:
    def __init__(self, api_key: str | None, model: str) -> None:
        self.api_key = api_key
        self.model = model
        self._client = None
        if api_key:
            try:
                from google import genai

                self._client = genai.Client(api_key=api_key)
            except Exception as exc:  # pragma: no cover - depends on optional SDK
                logger.warning("Gemini SDK unavailable; using deterministic narrative fallback: %s", exc)

    @property
    def enabled(self) -> bool:
        return self._client is not None

    def generate(self, prompt: str, fallback: str) -> str:
        if not self._client:
            return fallback
        try:  # pragma: no cover - requires external API
            response = self._client.models.generate_content(model=self.model, contents=prompt)
            return response.text or fallback
        except Exception as exc:
            logger.warning("Gemini call failed; using fallback: %s", exc)
            return fallback

