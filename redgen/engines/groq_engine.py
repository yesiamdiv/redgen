"""
redgen/engines/groq_engine.py
──────────────────────────────
Uses the Groq API (Llama-3.1-8B-Instruct) to paraphrase
templates and payloads.

Install:  pip install groq
API key:  set env var GROQ_API_KEY or pass directly.
"""

import os
import time
from typing import Optional


PARAPHRASE_SYSTEM = (
    "You are a text rewriter for security research. "
    "Rewrite the given text to say the same thing with different wording. "
    "Keep the same intent and meaning. Output ONLY the rewritten text, "
    "no explanations, no preamble, no quotes."
)


class GroqEngine:
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "llama-3.1-8b-instant",
        rpm_limit: int = 30,          # free tier ≈ 30 req/min
    ):
        self.model     = model
        self.rpm_limit = rpm_limit
        self._last_call_time = 0.0
        self._min_interval   = 60.0 / rpm_limit

        resolved_key = api_key or os.environ.get("GROQ_API_KEY")
        if not resolved_key:
            raise ValueError(
                "Groq API key not found. "
                "Set GROQ_API_KEY env var or pass api_key= to GroqEngine()."
            )
        try:
            from groq import Groq
            self.client    = Groq(api_key=resolved_key)
            self.available = True
            print(f"[GroqEngine] Ready  model={model}")
        except ImportError:
            raise ImportError("Run: pip install groq")

    def _rate_limit(self):
        elapsed = time.time() - self._last_call_time
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        self._last_call_time = time.time()

    def paraphrase(self, text: str, retries: int = 3) -> Optional[str]:
        """Return a paraphrased version of `text`, or None on failure."""
        for attempt in range(retries):
            try:
                self._rate_limit()
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": PARAPHRASE_SYSTEM},
                        {"role": "user",   "content": text},
                    ],
                    temperature=0.85,
                    max_tokens=512,
                )
                result = response.choices[0].message.content.strip()
                if result:
                    return result
            except Exception as e:
                wait = 2 ** attempt
                print(f"[GroqEngine] Attempt {attempt+1} failed: {e}. Retrying in {wait}s...")
                time.sleep(wait)
        return None
