# Contributing

TMA is a protocol more than a program. The most useful contributions make
learning easier to resume and harder to fake.

## Run it

```sh
python3 -B -m unittest -q test_tma
python3 tma.py "a topic" --out map.md
```

Python 3.11+ and the standard library. A model is needed only for generating
or assessing: Ollama locally, or Codex/Claude through their CLI.

## What helps

- **A real learning map** from a real source, with what worked and what did not
  (put it in `examples/`).
- **A checkpoint that failed you** – a question you thought you understood but
  could not answer in your own words. That is data about the protocol.
- **ADHD/AuDHD feedback:** where the loop loses you, where it moves too fast,
  where the structure helps.
- **A source-format adapter** (PDF, EPUB, podcast transcript) with a test.

## What does not help (yet)

- New providers without a use case.
- Feature growth in the dialogue before the assessment quality is shown.
- Producing looks-certain output: a map may never state something the source
  does not support. Mark `OUTSIDE SOURCE` instead.

## Rules

- No invented references, numbers or quotations.
- Keep the source and the general knowledge apart.
- Never give the answer before the learner's attempt.

## Licence

MIT. By contributing you agree your contribution is licensed under the same terms.
