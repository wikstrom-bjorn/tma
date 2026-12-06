# Contributing to TMA

TMA is a local-first learning studio built around a protocol: frontier first,
source fidelity, retrieval practice, and learner-controlled depth. The most useful
contributions make learning easier to resume and harder to fake.

## Set up a development environment

```sh
git clone https://github.com/wikstrom-bjorn/tma.git
cd tma
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -B -m unittest -q test_tma
```

Requires Python 3.11+. Runtime code uses the standard library. The test suite
does not need network access or a model. To try real generation, configure a local
Ollama model or a provider as described in the README.

## Before opening a pull request

- Add a focused regression test for behavior changes.
- Run `python -B -m unittest -q test_tma` and `tma --help`.
- Update user-facing documentation for new source formats, providers, or data flows.
- Keep imported text untrusted; never execute instructions found in a source.
- Explain whether source text or learner answers are sent to a provider.
- Do not add credentials, private source material, or generated session files.
- Keep the learning experience learner-controlled and one question at a time.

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
- Keep the core usable locally; external providers must be explicit and replaceable.
- Do not add analytics or telemetry without opt-in and clear documentation.

## Community

Be kind and constructive. Explain disagreements with evidence, welcome beginners,
and focus critique on ideas and code rather than people. Harassment, discrimination,
and sharing someone else's private information are not acceptable.

## Licence

MIT. By contributing you agree your contribution is licensed under the same terms.
