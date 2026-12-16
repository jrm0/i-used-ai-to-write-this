#!/usr/bin/env python3
"""Cold runs for "I Used AI to Write This".

    export ANTHROPIC_API_KEY=...
    python3 prompts/run_cold.py             # all four runs
    python3 prompts/run_cold.py --dry-run   # show what would be sent; sends nothing
    python3 prompts/run_cold.py --only B    # one run

Each run is one request to the API with no system prompt, no history and no memory.
Run A sends a prompt alone. Runs B, C and D send the photo of page 1 with one prompt.

The first response is kept. If a result already exists, this script does not replace it:
it saves the new one beside it with a number, so a repeat is always visible.

Written by Claude on Dec 16, 2026, after the pattern of Jonathan's earlier probe scripts.
Only --dry-run has been tested. The live request has not.
"""
import argparse
import base64
import datetime
import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE.parent / "pages" / "page-1_2026-12-11.jpg"
OUT = HERE / "cold"
MODEL = "claude-fable-5-2"
MAX_TOKENS = 4000
RUNS = {  # run: (prompt file, send the page?)
    "A": ("prompt-0.txt", False),
    "B": ("prompt-1.txt", True),
    "C": ("prompt-2.txt", True),
    "D": ("prompt-3.txt", True),
}


def ssl_context():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def build_content(prompt, with_page):
    content = []
    if with_page:
        data = base64.standard_b64encode(PAGE.read_bytes()).decode("ascii")
        content.append({"type": "image",
                        "source": {"type": "base64", "media_type": "image/jpeg", "data": data}})
    content.append({"type": "text", "text": prompt})
    return content


def free_stem(run):
    stem, n = "run-%s" % run, 2
    while (OUT / (stem + ".json")).exists():
        stem, n = "run-%s-%d" % (run, n), n + 1
    return stem


def ask(model, key, content):
    body = {"model": model, "max_tokens": MAX_TOKENS,
            "messages": [{"role": "user", "content": content}]}
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode("utf-8"),
        headers={"x-api-key": key, "content-type": "application/json",
                 "anthropic-version": os.environ.get("ANTHROPIC_VERSION", "2023-06-01")})
    with urllib.request.urlopen(req, timeout=300, context=ssl_context()) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", choices=sorted(RUNS), help="make one run only")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key and not args.dry_run:
        sys.exit("Set ANTHROPIC_API_KEY first.")
    OUT.mkdir(exist_ok=True)

    for run in ([args.only] if args.only else sorted(RUNS)):
        prompt_file, with_page = RUNS[run]
        prompt = (HERE / prompt_file).read_text(encoding="utf-8").strip()
        stem = free_stem(run)
        print("Run %s -> cold/%s.json | %s | page 1: %s" % (run, stem, prompt_file, "yes" if with_page else "no"))
        if stem != "run-%s" % run:
            print("  A result for run %s already exists. This one is a repeat and is saved beside it." % run)
        if args.dry_run:
            print("  prompt (%d words): %s" % (len(prompt.split()), prompt[:90].replace("\n", " ")))
            if with_page:
                print("  image: %s (%d bytes)" % (PAGE.name, PAGE.stat().st_size))
            continue
        sent_at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        try:
            resp = ask(args.model, key, build_content(prompt, with_page))
        except urllib.error.HTTPError as e:
            sys.exit("Run %s failed: HTTP %s\n%s" % (run, e.code, e.read().decode("utf-8", "replace")))
        text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
        record = {"run": run, "sent_at": sent_at, "model_requested": args.model,
                  "model_reported": resp.get("model"), "prompt_file": prompt_file, "prompt": prompt,
                  "page_sent": PAGE.name if with_page else None, "system_prompt": None,
                  "max_tokens": MAX_TOKENS, "response": resp}
        (OUT / (stem + ".json")).write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
        (OUT / (stem + ".md")).write_text(
            "# Cold run %s\n\n- Sent: %s\n- Model: %s\n- Page 1 photo sent: %s\n- System prompt: none\n\n"
            "## Prompt\n\n%s\n\n## Response\n\n%s\n"
            % (run, sent_at, resp.get("model") or args.model, "yes" if with_page else "no", prompt, text),
            encoding="utf-8")
        print("  saved (%d words)" % len(text.split()))


if __name__ == "__main__":
    main()
