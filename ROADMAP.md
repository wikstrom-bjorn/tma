# TMA roadmap

The roadmap describes direction, not a promise or release schedule. Priorities may
change as people try TMA and report where learning breaks down.

## Current: 0.1 — local-first learning studio

- [x] Import a topic, supported local text sources, public pages, feeds, and available captions.
- [x] Create and resume learning maps from a local library.
- [x] Practice checkpoints and save answers and progress.
- [x] Route learning tasks to configured local or external model providers.
- [ ] Validate model-created citations against source passages.
- [ ] Test real map generation across providers and document quality limitations.

## Next: make learning dependable

- [ ] Store normalized source passages with stable page, paragraph, or timestamp locations.
- [ ] Add citation inspection: select a claim and open the exact supporting passage.
- [ ] Add a small, versioned evaluation set for source fidelity and assessment quality.
- [ ] Make `right / partial / wrong` change the actual next activity, not only the feedback.
- [ ] Add spaced review and revisit weak or previously missed concepts.
- [ ] Improve interruption handling, resume behavior, and session summaries.

## Then: local knowledge studio

- [ ] Add audio transcription and scanned-PDF OCR through optional, replaceable local adapters.
- [ ] Generate concept maps, flashcards, and short audio scripts from the same sourced lesson.
- [ ] Explore VoiceStudio integration for transcription and narration, without requiring it.
- [ ] Add a library view with search, tags, and source-level privacy controls.
- [ ] Offer portable export/import for maps, citations, sessions, and learning history.

## Later: broader access

- [ ] Improve mobile and keyboard-first experiences.
- [ ] Add localization, starting with Swedish and English.
- [ ] Document provider capabilities, data flows, model licenses, and setup per platform.
- [ ] Explore sync only as an explicit opt-in; local storage remains the default.

## Not a priority yet

- More providers without a clear learner benefit.
- Social feeds, streaks, or gamification that reward activity instead of understanding.
- Cloud accounts or telemetry as a requirement for using the core product.
- Generated audio/visual formats before source fidelity and learning quality are evaluated.

## Help shape the roadmap

Use the [feature request form](https://github.com/wikstrom-bjorn/tma/issues/new?template=feature_request.yml)
to describe a learner problem, who experiences it, and how success could be observed.
