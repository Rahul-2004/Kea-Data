from __future__ import annotations

import time

from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from mistralai.client import Mistral


class MistralEmbeddingFunction(EmbeddingFunction):
    """Mistral embeddings with client-side pacing and bounded 429 retries."""

    def __init__(self, api_key: str, minimum_interval_seconds: float = 0.5, max_retries: int = 6):
        self.client = Mistral(api_key=api_key)
        self.minimum_interval_seconds = minimum_interval_seconds
        self.max_retries = max_retries
        self._last_request_at = 0.0

    def __call__(self, input: Documents) -> Embeddings:
        if not input:
            return []
        for attempt in range(self.max_retries + 1):
            remaining = self.minimum_interval_seconds - (time.monotonic() - self._last_request_at)
            if remaining > 0:
                time.sleep(remaining)
            try:
                response = self.client.embeddings.create(model="mistral-embed", inputs=input)
                self._last_request_at = time.monotonic()
                return [data.embedding for data in response.data]
            except Exception as exc:
                self._last_request_at = time.monotonic()
                retryable = "429" in str(exc) or "rate_limit" in str(exc).lower()
                if not retryable or attempt == self.max_retries:
                    raise
                time.sleep(max(1.0, self.minimum_interval_seconds) * (2 ** attempt))
        raise RuntimeError("Embedding retry loop ended unexpectedly.")