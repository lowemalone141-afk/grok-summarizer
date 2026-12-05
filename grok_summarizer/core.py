"""Map-reduce summarization of long text with Grok."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .grok import GrokClient

STYLES = {
    "bullets": "Summarize as 3-7 concise bullet points.",
    "tldr": "Summarize in one or two sentences (TL;DR).",
    "paragraph": "Summarize in one clear paragraph.",
    "eli5": "Explain the main points as if to a curious 10-year-old.",
}


def chunk_text(text: str, max_chars: int = 6000, overlap: int = 200) -> list[str]:
    """Split text into chunks on paragraph/sentence boundaries."""
    text = text.strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", text)
    chunks: list[str] = []
    cur = ""
    for part in parts:
        while len(part) > max_chars:  # very long sentence: hard split
            chunks.append(part[:max_chars])
            part = part[max_chars - overlap:]
        if len(cur) + len(part) + 1 > max_chars and cur:
            chunks.append(cur.strip())
            cur = cur[-overlap:] if overlap else ""
        cur += part + " "
    if cur.strip():
        chunks.append(cur.strip())
    return chunks


@dataclass
class Summarizer:
    client: GrokClient
    style: str = "bullets"
    language: str = "English"
    max_chars: int = 6000

    def _instruction(self) -> str:
        if self.style not in STYLES:
            raise ValueError(f"Unknown style {self.style!r}. Choose from {sorted(STYLES)}")
        return f"{STYLES[self.style]} Write the summary in {self.language}."

    def summarize(self, text: str) -> str:
        chunks = chunk_text(text, self.max_chars)
        if not chunks:
            return ""
        system = "You are a precise summarizer. Never invent facts that are not in the text."
        if len(chunks) == 1:
            return self.client.ask(f"{self._instruction()}\n\nTEXT:\n{chunks[0]}", system=system)
        partials = [
            self.client.ask(f"Summarize part {i + 1}/{len(chunks)} briefly, keep key facts and numbers.\n\n{c}",
                            system=system)
            for i, c in enumerate(chunks)
        ]
        joined = "\n\n".join(f"Part {i + 1}: {p}" for i, p in enumerate(partials))
        return self.client.ask(f"Combine these partial summaries. {self._instruction()}\n\n{joined}", system=system)


def word_stats(text: str) -> dict[str, int]:
    words = re.findall(r"\w+", text)
    return {"chars": len(text), "words": len(words), "reading_minutes": max(1, round(len(words) / 230))}
