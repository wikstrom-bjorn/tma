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
import html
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


def extract_items(text: str, model: str, provider: str, cache: Path | None = None) -> list[dict]:
    if cache and cache.exists():
        try:
            return json.loads(cache.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    items = json_ask(
        "Read this TMA learning map. Return ONLY a JSON list of objects with the keys "
        "anchor, checkpoint and gap – one per anchor, using the map's own words.\n\n" + text,
        model, provider, EXTRACT_SYSTEM,
    )
    if cache and isinstance(items, list):
        cache.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    return items


def assess(anchor: str, checkpoint: str, answer: str, model: str, provider: str) -> dict:
    return json_ask(
        f"Anchor: {anchor}\nCheckpoint: {checkpoint}\nLearner's answer: {answer}\n\n"
        "Judge only whether the learner's own formulation shows understanding. "
        'Return ONLY JSON: {"verdict":"right|partial|wrong","feedback":"one or two sentences in English","next":"up|refine|down"}',
        model, provider, ASSESS_SYSTEM,
    )


def serve(map_path: Path, model: str, provider: str, port: int = 8765) -> int:
    """Lokal HTML-yta: visar ankare, tar emot svar, bedömer och loggar."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs

    text = map_path.read_text(encoding="utf-8")
    items = extract_items(text, model, provider, cache=map_path.with_suffix(".anchors.json"))
    if not isinstance(items, list) or not items:
        print("no checkpoints found in the map", file=sys.stderr)
        return 1
    log = map_path.parent / "answers.jsonl"
    last: dict = {}

    page_style = ("font:17px/1.6 Georgia,serif;max-width:46rem;margin:3rem auto;"
                  "padding:0 1rem;background:#fbfaf7;color:#1b1b1b")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parts = [f"<!doctype html><html lang='en'><meta charset='utf-8'><title>TMA</title>",
                     f"<body style='{page_style}'>",
                     f"<h1>{html.escape(map_path.stem)}</h1>"]
            if last:
                parts.append(
                    f"<div style='border-left:3px solid #19418c;padding:.5rem 1rem;margin:1rem 0'>"
                    f"<strong>{html.escape(str(last.get('verdict', '')))}</strong> "
                    f"{html.escape(str(last.get('feedback', '')))}</div>"
                )
            for i, item in enumerate(items):
                parts.append(
                    f"<h2>{html.escape(str(item.get('anchor', '')))}</h2>"
                    f"<p>{html.escape(str(item.get('checkpoint', '')))}</p>"
                    f"<form method='post' action='/answer'>"
                    f"<input type='hidden' name='i' value='{i}'>"
                    f"<textarea name='answer' rows='3' style='width:100%;font:inherit'></textarea>"
                    f"<button style='font:inherit;margin-top:.3rem'>Answer</button></form>"
                )
            parts.append("</body></html>")
            data = "".join(parts).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            form = parse_qs(self.rfile.read(length).decode())
            try:
                index = int(form.get("i", ["0"])[0])
            except ValueError:
                index = 0
            answer = (form.get("answer", [""])[0]).strip()
            if answer and 0 <= index < len(items):
                item = items[index]
                try:
                    verdict = assess(str(item.get("anchor", "")), str(item.get("checkpoint", "")),
                                     answer, model, provider)
                except SystemExit as error:
                    verdict = {"verdict": "error", "feedback": str(error), "next": "refine"}
                last.clear()
                last.update(verdict)
                record = {"anchor": item.get("anchor"), "checkpoint": item.get("checkpoint"),
                          "answer": answer, "verdict": verdict.get("verdict"),
                          "next": verdict.get("next"),
                          "gap_opened": verdict.get("verdict") == "wrong"}
                with log.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            self.send_response(303)
            self.send_header("Location", "/")
            self.end_headers()

        def log_message(self, *args):
            pass

    print(f"http://localhost:{port}", file=sys.stderr)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
    return 0


def dialog(map_path: Path, model: str, provider: str) -> int:
    text = map_path.read_text(encoding="utf-8")
    items = extract_items(text, model, provider)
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
        verdict = assess(anchor, checkpoint, answer, model, provider)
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
    parser.add_argument("--serve", type=Path, metavar="MAP",
                        help="serve the dialogue as a local HTML page")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    if args.serve:
        return serve(args.serve, args.model, args.provider, args.port)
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
