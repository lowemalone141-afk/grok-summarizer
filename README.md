# grok-summarizer

Summarize articles, transcripts, meeting notes and long documents with **xAI Grok** — even when they are far longer than a single prompt.

It splits long input into overlapping chunks, summarizes each one (map), then merges the partial summaries into one final result (reduce).

## Features

- Map-reduce summarization for long texts
- Four styles: `bullets`, `tldr`, `paragraph`, `eli5`
- Output in any language (`--lang Spanish`)
- Reads a file or stdin, so it fits into shell pipelines
- Zero runtime dependencies (standard library HTTP client)

## Quick start

```bash
git clone https://github.com/lowemalone141-afk/grok-summarizer
cd grok-summarizer
export XAI_API_KEY="your-key"        # https://console.x.ai
python -m grok_summarizer article.txt --style bullets
cat notes.md | python -m grok_summarizer --style tldr --lang Spanish
```

## Example

```text
$ python -m grok_summarizer starship_update.txt --style tldr
[input] 2140 words, ~9 min read
Starship's latest flight test reached orbital velocity, the booster was caught by the tower,
and the team is now focused on ship reuse and propellant transfer.
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `XAI_API_KEY` | – | Your xAI API key (required) |
| `GROK_MODEL` | `grok-4` | Model to use |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | API base URL |

## Tests

```bash
pip install -r requirements.txt
pytest
```

The tests mock the API, so no key is needed.

## Roadmap

- [ ] Summarize URLs and PDFs directly
- [ ] Cache partial summaries
- [ ] Parallel chunk processing

## License

MIT © 2026 Lowe Malone
