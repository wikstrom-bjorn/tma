#!/usr/bin/env python3
"""tma – Teach Me Anything: wide context, deeper learning.

    tma.py "black hole edge physics"
    tma.py --from document.md
    tma.py "topic" --provider codex --out learning-map.md

Runs on a local Ollama model, or on a frontier model through the
Codex or Claude CLI (no API key needed).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
from datetime import date
from pathlib import Path

OLLAMA = "http://127.0.0.1:11434"
HERE = Path(__file__).resolve().parent

SYSTEM = """You are a teacher working according to the TMA protocol:
wide context first, deeper learning on request.
- Start at the frontier: why the subject exists, what is alive and contested, what one can do with it.
- Choose three anchors (concepts) from the frontier and explain each briefly.
- Every anchor has a checkpoint: a question that requires the learner to formulate something themselves.
- Every anchor has a gap: what to explain if the answer is wrong.
- Write dialogue material for an AI persona: questions of increasing difficulty, common misconceptions.
- NEVER invent references, numbers or quotations. If unsure, say it is uncertain.
- If a source is given: separate SOURCE (what the source says) from OUTSIDE SOURCE (general knowledge).
- Answer in English, in markdown, following the TMA protocol structure (sections 0-5)."""


def ask(prompt: str, model: str, provider: str, system: str = SYSTEM) -> str:
    if provider in ("codex", "claude"):
        folder = Path("/tmp/opencode/tma-cli")
        folder.mkdir(parents=True, exist_ok=True)
        full = system + "\n\n" + prompt + "\n\nAnswer with the markdown text only. Do not create any files."
        if provider == "codex":
            cmd = ["codex", "exec", "-s", "read-only", "--skip-git-repo-check", "-C", str(folder), full]
        else:
            cmd = ["claude", "-p", full]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
        if proc.returncode != 0:
            raise SystemExit(f"{provider} failed: {(proc.stderr or proc.stdout).strip()[-500:]}")
        return proc.stdout.strip()
    body = {
        "model": model, "stream": False, "think": False,
        "options": {"temperature": 0.2, "num_predict": 4096},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    }
    request = urllib.request.Request(
        f"{OLLAMA}/api/chat", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=600) as response:
            data = json.load(response)
    except OSError as error:
        raise SystemExit(f"could not reach Ollama ({OLLAMA}): {error}")
    if data.get("done_reason") != "stop":
        raise SystemExit("the model answer was cut off – try a shorter subject")
    return data["message"]["content"].strip()


def strip_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text
        text = text.rsplit("```", 1)[0]
    return text.strip()


def json_ask(prompt: str, model: str, provider: str, system: str):
    raw = ask(prompt, model, provider, system=system)
    try:
        return json.loads(strip_fence(raw))
    except json.JSONDecodeError as error:
        raise SystemExit(f"the model did not return valid JSON: {error}\n{raw[:300]}")


EXTRACT_SYSTEM = "You extract structure from a document. Answer with JSON only."
ASSESS_SYSTEM = "You are a strict but fair teacher assessing a learner's own formulation. Answer with JSON only."


def dialog(map_path: Path, model: str, provider: str) -> int:
    text = map_path.read_text(encoding="utf-8")
    items = json_ask(
        "Read this TMA learning map. Return ONLY a JSON list of objects with the keys "
        "anchor, checkpoint and gap – one per anchor, using the map's own words.\n\n" + text,
        model, provider, EXTRACT_SYSTEM,
    )
    if not isinstance(items, list) or not items:
        print("no checkpoints found in the map", file=sys.stderr)
        return 1
    records = []
    for n, item in enumerate(items, 1):
        anchor = item.get("anchor", f"Anchor {n}")
        checkpoint = item.get("checkpoint", "")
        gap = item.get("gap", "")
        print(f"\n## {anchor}\n\n{checkpoint}\n")
        try:
            answer = input("> ").strip()
        except EOFError:
            break
        if not answer:
            continue
        verdict = json_ask(
            f"Anchor: {anchor}\nCheckpoint: {checkpoint}\nLearner's answer: {answer}\n\n"
            "Judge only whether the learner's own formulation shows understanding. "
            'Return ONLY JSON: {"verdict":"right|partial|wrong","feedback":"one or two sentences in English","next":"up|refine|down"}',
            model, provider, ASSESS_SYSTEM,
        )
        print(f"\n[{verdict.get('verdict', '?')}] {verdict.get('feedback', '')}")
        if verdict.get("verdict") == "wrong" and gap:
            print(f"\nGap: {gap}")
        records.append({
            "anchor": anchor, "checkpoint": checkpoint, "answer": answer,
            "verdict": verdict.get("verdict"), "next": verdict.get("next"),
            "gap_opened": bool(verdict.get("verdict") == "wrong" and gap),
        })
    if records:
        log = map_path.parent / "answers.jsonl"
        with log.open("a", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"\n{len(records)} answers recorded in {log}")
    right = sum(1 for r in records if r["verdict"] == "right")
    print(f"Summary: {right}/{len(records)} right, "
          f"{sum(1 for r in records if r['gap_opened'])} gaps opened.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="tma", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("topic", nargs="?", help="subject or question")
    parser.add_argument("--from", dest="source", type=Path, help="read from a .md/.txt file")
    parser.add_argument("--model", default="qwen3.5")
    parser.add_argument("--provider", choices=("ollama", "codex", "claude"), default="ollama",
                        help="who runs the model (default: ollama)")
    parser.add_argument("--out", type=Path, help="write to file (default: learning-map-<date>.md)")
    parser.add_argument("--depth", type=int, default=2, choices=(1, 2, 3),
                        help="how many foundation levels to prepare per anchor (default 2)")
    parser.add_argument("--dialog", type=Path, metavar="MAP",
                        help="run the dialogue loop on an existing learning map")
    args = parser.parse_args()

    if args.dialog:
        return dialog(args.dialog, args.model, args.provider)

    if args.source:
        try:
            text = args.source.read_text(encoding="utf-8")
        except OSError as error:
            print(f"could not read {args.source}: {error}", file=sys.stderr)
            return 2
        prompt = (f"Teach me this document. Stay within what it says.\n"
                  f"File: {args.source.name}\n\n{text[:12000]}")
    elif args.topic:
        prompt = f"Teach me about: {args.topic}"
    else:
        parser.print_help()
        return 1

    prompt += f"\n\nPrepare {args.depth} foundation level(s) per anchor in section 3."

    print("# working …", file=sys.stderr)
    try:
        answer = ask(prompt, args.model, args.provider)
    except SystemExit as error:
        print(str(error), file=sys.stderr)
        return 1
    label = f"ollama {args.model}" if args.provider == "ollama" else args.provider
    header = f"<!-- TMA · {label} · {date.today().isoformat()} -->\n\n"
    out = args.out or Path(f"learning-map-{date.today().isoformat()}.md")
    out.write_text(header + answer + "\n", encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
