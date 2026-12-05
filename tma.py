#!/usr/bin/env python3
"""tma – Teach Me Anything: wide context, deeper learning.

    tma.py "svarta håls kantfysik"
    tma.py --from dokument.md
    tma.py "ämne" --model qwen3.5 --out larkarta.md

Kräver Ollama på localhost. Inga andra beroenden.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

OLLAMA = "http://127.0.0.1:11434"
HERE = Path(__file__).resolve().parent

SYSTEM = """Du är en lärare som arbetar enligt TMA-protokollet:
wide context först, deeper learning på begäran.
- Börja i frontlinjen: varför ämnet finns, vad som är levande och omtvistat, vad man kan göra med det.
- Välj tre ankare (begrepp) från frontlinjen och förklara varje kort.
- Varje ankare har en checkpoint: en fråga som kräver att användaren formulerar sig själv.
- Varje ankare har en lucka: vad som ska förklaras om svaret blir fel.
- Skriv ett dialogunderlag för en AI-persona: frågor i ökande svårighet, vanliga missförstånd.
- Hitta ALDRIG på referenser, siffror eller citat. Om du är osäker, skriv att det är osäkert.
- Om en källa ges: skilj mellan KÄLLA (vad källan säger) och UTANFÖR KÄLLA (allmän kunskap).
- Svara på svenska, i markdown, enligt strukturen i TMA-protokollet (avsnitt 0-5)."""


def ask(model: str, prompt: str) -> str:
    body = {
        "model": model, "stream": False, "think": False,
        "options": {"temperature": 0.2, "num_predict": 4096},
        "messages": [
            {"role": "system", "content": SYSTEM},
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
        raise SystemExit(f"kunde inte nå Ollama ({OLLAMA}): {error}")
    if data.get("done_reason") != "stop":
        raise SystemExit("modellsvaret avbröts – försök igen med ett kortare ämne")
    return data["message"]["content"].strip()


def main() -> int:
    parser = argparse.ArgumentParser(prog="tma", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("topic", nargs="?", help="ämne eller fråga")
    parser.add_argument("--from", dest="source", type=Path, help="läs från en .md/.txt-fil")
    parser.add_argument("--model", default="qwen3.5")
    parser.add_argument("--out", type=Path, help="skriv till fil (standard: larkarta-<datum>.md)")
    parser.add_argument("--depth", type=int, default=2, choices=(1, 2, 3),
                        help="hur många grundnivåer som förbereds per ankare (standard 2)")
    args = parser.parse_args()

    if args.source:
        try:
            text = args.source.read_text(encoding="utf-8")
        except OSError as error:
            print(f"kunde inte läsa {args.source}: {error}", file=sys.stderr)
            return 2
        prompt = (f"Lär mig detta dokument. Avgränsa till det som står i det.\n"
                  f"Fil: {args.source.name}\n\n{text[:12000]}")
    elif args.topic:
        prompt = f"Lär mig om: {args.topic}"
    else:
        parser.print_help()
        return 1

    prompt += f"\n\nFörbered {args.depth} grundnivå(er) per ankare i avsnitt 3."

    print("# arbetar …", file=sys.stderr)
    try:
        answer = ask(args.model, prompt)
    except SystemExit as error:
        print(str(error), file=sys.stderr)
        return 1
    header = f"<!-- TMA · modell {args.model} · {date.today().isoformat()} -->\n\n"
    out = args.out or Path(f"larkarta-{date.today().isoformat()}.md")
    out.write_text(header + answer + "\n", encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
