# TMA – Teach Me Anything

Wide context, deeper learning.

A protocol (and a small implementation) for learning anything from a topic, a book,
a video or a podcast: start at the frontier, pick three anchors, open the foundations
only when a checkpoint shows they are needed.

## Install

```sh
uv tool install .        # from this folder – puts `tma` on PATH
```

Requires Python 3.11+. A model is optional: Ollama locally, or Codex/Claude via their CLI.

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

This is the first source-ingestion slice, not yet a universal connector layer:
paywalled books, scanned/image-only PDFs, podcast audio transcription, automatic
web citation verification, and generated audio/visual assets are not included yet.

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

## Test

```sh
python3 -B -m unittest -q test_tma
```

See [PROTOCOL.md](PROTOCOL.md) for the principles, the map format and deliverables,
and [WORKFLOW.md](WORKFLOW.md) for the six stages of one run.
