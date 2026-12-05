"""CLI: python -m grok_summarizer FILE [--style bullets|tldr|paragraph|eli5] [--lang Spanish]"""
from __future__ import annotations

import argparse
import sys

from .core import STYLES, Summarizer, word_stats
from .grok import GrokClient, GrokError


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="grok-summarizer", description="Summarize long text with Grok")
    p.add_argument("file", nargs="?", help="text/markdown file (default: stdin)")
    p.add_argument("--style", default="bullets", choices=sorted(STYLES))
    p.add_argument("--lang", default="English", help="output language")
    p.add_argument("--max-chars", type=int, default=6000, help="chunk size")
    a = p.parse_args(argv)
    text = open(a.file, encoding="utf-8").read() if a.file else sys.stdin.read()
    s = word_stats(text)
    print(f"[input] {s['words']} words, ~{s['reading_minutes']} min read", file=sys.stderr)
    try:
        print(Summarizer(GrokClient(), a.style, a.lang, a.max_chars).summarize(text))
    except GrokError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
