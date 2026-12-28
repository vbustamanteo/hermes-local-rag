"""Windows in-process embedder.

The inference daemon (``inference.py``) is POSIX-only: it uses ``fcntl`` flock,
``socket.AF_UNIX`` and ``os.getuid()``/``start_new_session``, so it cannot even
be imported on Windows. This module provides the same call surface as
``InferenceClient`` but computes embeddings in-process with the exact same
models and normalization the daemon's ``ModelBackend`` uses, so text and visual
indices stay compatible across platforms.
"""
from __future__ import annotations

import math
import threading


class WindowsInProcessEmbedder:
    """Drop-in stand-in for ``inference.InferenceClient`` (no daemon)."""

    def __init__(self, home=None, *, dimensions: int = 512, **_ignored) -> None:
        dimensions = int(dimensions)
        if dimensions not in (128, 256, 512, 768):
            raise ValueError('dimensions must be one of 128, 256, 512, 768')
        self.dimensions = dimensions
        self._text = None
        self._visual = None
        self._lock = threading.Lock()

    def _text_model(self):
        if self._text is None:
            from .embedder import LiteRTEmbeddingGemma
            self._text = LiteRTEmbeddingGemma(dimensions=768)
        return self._text

    def _visual_model(self):
        if self._visual is None:
            from .visual import ClipOnnxEmbedder
            self._visual = ClipOnnxEmbedder()
        return self._visual

    def _normalize(self, vector):
        norm = math.sqrt(sum(x * x for x in vector))
        return [x / norm for x in vector] if norm else list(vector)

    def embed_query(self, text: str) -> list[float]:
        with self._lock:
            vector = self._text_model().embed_query(text)[:self.dimensions]
        return self._normalize(vector)

    def embed_document(self, text: str, *, title: str = 'none') -> list[float]:
        with self._lock:
            vector = self._text_model().embed_document(text, title=title)[:self.dimensions]
        return self._normalize(vector)

    def embed_text(self, text: str) -> list[float]:
        with self._lock:
            return self._visual_model().embed_text(text)

    def embed_image(self, path) -> list[float]:
        with self._lock:
            return self._visual_model().embed_image(path)
