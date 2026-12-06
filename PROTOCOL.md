# TMA – Teach Me Anything

Wide context, deeper learning.

A protocol for learning *anything* from a source (a topic, a book, a video, a podcast)
without getting stuck at the frontier or drowning in fundamentals.

## Source intake

Start from a topic/question, a local text/HTML/EPUB/PDF file, a caption transcript,
a public HTML page, or an RSS/Atom feed. YouTube captions can be fetched with `yt-dlp`;
PDFs require `pdftotext`. Podcast audio and scanned PDFs need a transcript/OCR step
before TMA can reason from their contents.

Imported text is split into stable passage markers (`P0001`, `P0002`, …). The teacher
should cite these markers and brief quotes for source claims, distinguish those claims
from outside knowledge, and say when an accessible page provides only metadata or a
summary rather than the underlying episode/book/video.

## Core principles

1. **The frontier first.** Start with why the subject exists, what is alive and contested,
   and what one can do with it. Fundamentals become motivated by the frontier, not the reverse.
2. **One question at a time.** Never a wall of text. Each step is a small surface with a clear goal.
3. **Descend on request.** Every concept in the frontier is a *gap* that can be opened down
   to a foundational level – only when the learner needs it.
4. **Retrieval before explanation.** A checkpoint requires the learner to formulate something
   themselves – recognition does not count as understanding.
5. **Source fidelity.** Claims about a source must be traceable to it. Uncertainty is marked.
   References are never invented.
6. **Adaptive depth.** A correct answer goes up (more nuance, more conflict), a wrong answer
   goes down (foundation, analogy, example). The learner's answer steers, not a fixed sequence.
7. **Small lessons.** One level per lesson, about 5–10 minutes in text, audio or image.
8. **Visuals carry structure.** A diagram shows a relation, not decoration.
9. **Everything is saved.** The learning map, answers and opened gaps are stored so work can resume.

## The learning map (format)

```markdown
# <Subject>

## 0. Source and scope
- Source: <file/URL/topic>
- What this is: <one line>
- What it is not: <one line>

## 1. Frontier (wide context)
- Why does this exist? <the problem it answers>
- What is alive? <questions that are not settled>
- What can one do with it? <use>
- Three anchors: <concept> – <concept> – <concept>

## 2. Concepts (deeper learning, per anchor)
### <concept 1>
- Short explanation:
- Analogy:
- Checkpoint: <a question that demands your own formulation>
- Gap that can be opened: <what is needed if the answer is wrong>

## 3. Foundations (on request)
<filled only when a checkpoint fails>

## 4. Dialogue material (for an AI persona)
- Questions to ask, in increasing difficulty:
- Common misconceptions:
- What is hard to understand, and why:

## 5. Next steps
- To read / listen to:
- To do:
```

## Content rules

- No invented references, numbers or quotations. Uncertainty is marked as uncertainty.
- When the source is a book, video or podcast: separate *what the source says* from
  *general knowledge* (`SOURCE` / `OUTSIDE SOURCE`).
- A checkpoint must be assessable: either the answer contains the central terms, or the
  learner decides for themselves whether it was right.
- A gap opens only when the learner asks, or misses their checkpoint.

## Deliverables

| File | Content |
|---|---|
| `learning-map.md` | frontier, anchors, checkpoints, dialogue material |
| `audio/*.wav` | narration per level (local TTS, optional) |
| `visuals/*.png` | one pixel card per level (optional) |
| `answers.jsonl` | the learner's checkpoint answers, for resuming and adaptation |

## Why the frontier first (rationale)

The goal is not to cover fundamentals, but to build curiosity with a **concrete insight
into what the end is**: what one can do, see or understand when finished.

- **ADHD:** driven by interest, novelty, challenge and urgency – not by "it is useful".
  An abstract foundation without a goal loses engagement; the frontier with a clear
  destination keeps it alive.
- **AuDHD:** the pull toward novelty (ADHD) coexists with a need for predictability and
  control (autism). Hence: **the same structure every time, new content every time** –
  a recognisable form, new material.
- **Working memory:** one level at a time, short loops and immediate feedback.
  No long chain before a checkpoint.
- **A descent should end in a win** – an opened gap is a completed small cycle, not the
  start of a long course.

Invariant: *entry = a high level with a concrete destination; every step = short and finished.*

This does not settle the question of prior knowledge – but for this learner, motivation
and working memory are the binding constraints, not competence level.
