import pytest

from grok_summarizer.core import Summarizer, chunk_text, word_stats


class FakeClient:
    def __init__(self):
        self.calls = []

    def ask(self, prompt, system=None, **kw):
        self.calls.append(prompt)
        return f"summary#{len(self.calls)}"


def test_chunk_short_text_is_single_chunk():
    assert chunk_text("Hello world.") == ["Hello world."]


def test_chunk_empty():
    assert chunk_text("   ") == []


def test_chunk_long_text_respects_limit():
    text = " ".join(f"Sentence number {i} is here." for i in range(500))
    chunks = chunk_text(text, max_chars=500, overlap=50)
    assert len(chunks) > 5
    assert all(len(c) <= 560 for c in chunks)


def test_single_chunk_one_call():
    fc = FakeClient()
    assert Summarizer(fc).summarize("Short text.") == "summary#1"
    assert len(fc.calls) == 1


def test_map_reduce_calls():
    fc = FakeClient()
    text = " ".join(f"Fact {i} about rockets." for i in range(300))
    out = Summarizer(fc, max_chars=1000).summarize(text)
    assert len(fc.calls) >= 3
    assert "Combine these partial summaries" in fc.calls[-1]
    assert out == f"summary#{len(fc.calls)}"


def test_bad_style():
    with pytest.raises(ValueError):
        Summarizer(FakeClient(), style="poem").summarize("x")


def test_word_stats():
    assert word_stats("one two three")["words"] == 3
