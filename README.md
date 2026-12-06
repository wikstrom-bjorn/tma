# TMA — Teach Me Anything

[![Tests](https://github.com/wikstrom-bjorn/tma/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/wikstrom-bjorn/tma/actions/workflows/tests.yml)
[![Project site](https://img.shields.io/badge/site-live-4f5db8)](https://wikstrom-bjorn.github.io/tma/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](https://www.python.org/)

**Wide context. Deeper learning.**

Bring a question or a source. TMA helps you see what is interesting at the frontier,
then learn through discussion and retrieval practice — with your materials and progress
saved locally.

<p align="center">
  <img src="docs/assets/learning-loop.svg" alt="TMA learning loop: bring a source, explore the frontier, learn through dialogue, create and resume" width="760">
</p>

> TMA is an early, local-first learning studio. It is not yet a universal source importer;
> see [current limitations](#current-limitations) and the [roadmap](ROADMAP.md).

## Try it in five minutes

```sh
git clone https://github.com/wikstrom-bjorn/tma.git
cd tma
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
tma --studio
```

Open the local address printed in the terminal. By default TMA uses Ollama at
`http://127.0.0.1:11434`; install Ollama and pull a chat model before generating or
assessing learning material:

```sh
ollama pull qwen3.5
```

Or configure another provider with the
[model routing guide](#choose-models-per-task).

To explore the included example map without generating a new one:

```sh
tma --serve examples/penrose-interview/learning-map.md
```

The studio binds to localhost only. Imported source material is sent to the configured
provider for the tasks you run; with a cloud provider, that means it leaves your device.

## Install

```sh
uv tool install .  # from this folder; alternatively: python -m pip install .
```

Requires Python 3.11+. Generating maps and model-assessed learning require a model;
opening a prepared map does not.

## Use

```sh
tma "black hole edge physics"                    # a learning map
tma --from chapter.epub --depth 2                 # from EPUB, PDF, HTML, text or transcript
tma --url "https://example.org/article"            # from a public web page or RSS/Atom feed
tma --url "https://www.youtube.com/watch?v=..."    # captions via optional yt-dlp
tma --provider codex "topic"                      # frontier model via CLI
tma --studio                                       # web studio + library in ~/TMA
tma --config ~/.config/tma/config.toml --studio   # per-task model routing
tma --dialog learning-map-2026-12-05.md           # resumes completed anchors
tma --status learning-map-2026-12-05.md           # show saved progress
tma --reset-session learning-map-2026-12-05.md    # start a map again
tma --serve learning-map-2026-12-05.md --provider claude  # local learning app + discussion
```

## Learning studio

- Import paths: a topic/question, local Markdown/text/HTML/EPUB/PDF, transcript files
  (`.vtt`/`.srt`), public HTML pages, and RSS/Atom feeds.
- The local studio accepts a topic, public URL, uploaded source file, or pasted text
  from its start page. Maps and progress are stored in the selected library folder.
- Model routes are independent for `map`, `extract`, `assess`, and `discuss`.
  The default is local Ollama; configure Codex, Claude, OpenAI-compatible endpoints,
  or a custom CLI adapter in `~/.config/tma/config.toml`. Custom commands run as the
  current user and must be explicitly configured.
- YouTube captions can be imported if `yt-dlp` is installed. PDF text extraction
  requires `pdftotext` (Poppler). Podcast audio needs a transcript for now.
- Source-based maps are saved with a `.source.md` copy and stable passage markers;
  the model is instructed to distinguish source claims from outside context.
- In the web app, use **Continue exploring** to discuss the source with the selected
  model. In the terminal, enter `? your question` during a checkpoint.
- Wrong answers open the anchor's foundation gap and allow one retry; partial
  answers invite refinement; correct answers save completion.
- `*.session.json` stores progress and discussion; `answers.jsonl` is the append-only
  record of answers and discussion turns.

### Current limitations

- YouTube captions require `yt-dlp` and available English or Swedish captions.
- PDF text extraction requires `pdftotext` (Poppler); scanned/image-only PDFs need OCR.
- Podcast audio needs a transcript; TMA does not transcribe raw audio yet.
- Source passage markers are included in the prompt but citations are not independently
  verified against the source.
- Audio narration, generated visuals, spaced-repetition scheduling, and mobile apps are
  not implemented yet.
- Model answers can be wrong. Treat generated material as a study aid, not an authority.

### Choose models per task

Example model routing:

```toml
[defaults]
provider = "ollama"
model = "qwen3.5"

[tasks.map]
provider = "codex"

[tasks.assess]
provider = "ollama"
model = "qwen3.5"

[providers.copilot]
command = ["copilot", "-p"]
prompt_mode = "argument"

[tasks.discuss]
provider = "copilot"
```

For an OpenAI-compatible service, set `[providers.openai-compatible] base_url = "..."`
and keep credentials in an environment variable (default `OPENAI_API_KEY`), not in
the TOML file. The Copilot command shown is an example shape: configure it to match
the supported CLI and authentication available on your machine.

## Contributing

Bug reports and focused feature proposals are welcome. Read
[CONTRIBUTING.md](CONTRIBUTING.md), see the [roadmap](ROADMAP.md), and use the issue
templates. Changes should preserve source fidelity, local-first defaults, and the
one-question-at-a-time learning flow.

## Test

```sh
python3 -B -m unittest -q test_tma
```

See [PROTOCOL.md](PROTOCOL.md) for the principles, the map format and deliverables,
and [WORKFLOW.md](WORKFLOW.md) for the six stages of one run.

## Project links

- [Project homepage](https://wikstrom-bjorn.github.io/tma/)
- [Roadmap](ROADMAP.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Releases](https://github.com/wikstrom-bjorn/tma/releases)
