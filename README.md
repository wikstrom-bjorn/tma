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
tma --from document.md --depth 2                  # from a file
tma --provider codex "topic"                      # frontier model via CLI
tma --dialog learning-map-2026-12-05.md           # run the dialogue loop
```

## Test

```sh
python3 -B -m unittest -q test_tma
```

See [PROTOCOL.md](PROTOCOL.md) for the principles, the map format and deliverables,
and [WORKFLOW.md](WORKFLOW.md) for the six stages of one run.
