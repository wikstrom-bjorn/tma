# Workflow – one TMA run

One run moves through six stages. Every stage writes a file, and a human check sits
between them. The learner is always the one who decides whether to descend.

| Stage | Input | Action | Output | Check |
|---|---|---|---|---|
| `00 source` | topic, file, video, podcast | quote and delimit the source | `source.md` | Is it clear what is source and what is not? |
| `01 frontier` | `source.md` | why it exists, what is alive, what one can do | section 1 of the map | Three anchors that a learner would actually wonder about |
| `02 anchors` | frontier | one block per anchor: explanation, analogy, checkpoint, gap | section 2 of the map | Does each checkpoint require the learner's own words? |
| `03 material` | map | text first; audio and visuals only as derivatives | `learning-map.md`, `audio/`, `visuals/` | Does the material carry the same level ID? |
| `04 dialogue` | map | one question at a time, answer, verdict, move | `answers.jsonl` | Is every answer recorded with verdict and next move? |
| `05 close` | answers | summary: what was learned, what is still open | end of `answers.jsonl` + next steps | Can the learner name what they can now do? |

## Roles

- **Learner (human):** decides depth, answers checkpoints, may stop at any time.
- **Teacher (model):** writes the map, assesses answers, never invents sources.
- **System (files):** keeps the record. The map and the answers are the state – not the chat.

## The dialogue loop (04)

```
show level (short)  →  ask the checkpoint  →  wait for the answer
        ↑                                            │
        │                                            ▼
   move up / refine  ←  verdict  ←  assess the answer
```

Verdicts and moves:

| Verdict | Move | What is shown |
|---|---|---|
| `right` | up | one more nuance, or a harder checkpoint on the same anchor |
| `partial` | refine | one clarifying question – no new material yet |
| `wrong` | down | the gap: the foundation the anchor depends on |

Rules:

- **Never give the answer before the attempt.** The learner's formulation is the evidence.
- **One question at a time.** No second question while one is unanswered.
- **Descend only on a miss** (or on request). A right answer is not a reason to explain more.
- **Retest after two levels.** A missed checkpoint is asked again, in a new wording, later.
- **Stop on fatigue.** Two misses in a row: offer a break or end the run with an open gap.
- **Record everything:** question, answer, verdict, move, and which gap was opened.

## Material production (03)

One level, three forms – all with the same ID (`A1`, `A1-gap`, …):

1. **Text** (always): the map.
2. **Audio** (optional): local TTS of the level text.
3. **Visual** (optional): one pixel card per level.

Derivatives never add claims the text does not have. If the audio and the text differ,
the text wins and the audio is regenerated.

## Folder layout

```
runs/<date>-<subject>/
  source.md
  learning-map.md
  audio/
  visuals/
  answers.jsonl
```

## Stop rules

- The source is unclear or contested: say so in `source.md` and continue with the uncertainty marked.
- The model answer is cut off: retry with a shorter subject (never use a partial map).
- A claim cannot be traced to the source: mark it `OUTSIDE SOURCE` or remove it.
