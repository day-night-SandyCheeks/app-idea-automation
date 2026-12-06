#!/usr/bin/env python3
"""Turn one app idea into a structured MVP spec using local Ollama (llama3.1).

Free, no account, no key, no paid API. Ollama runs on your own laptop at
http://localhost:11434.

Usage:
    python3 mvp_spec.py --idea "A simple habit tracker that..." [--source-url "https://..."]

On success, the spec is saved as mvp-YYYY-MM-DD.md in this folder.
If Ollama is not running or not reachable, the script does NOT crash and does
NOT fake a spec. It prints the prompt to stdout and writes it to
mvp-prompt-YYYY-MM-DD.txt so you can paste it into any local chat instead,
then exits 0.
"""

import argparse
import datetime
import json
import os
import sys
import urllib.error
import urllib.request

# The prompt below is the exact same prompt as in mvp_prompt.md
# (everything after the "---" line in that file). Keep them in sync:
# if you change the wording here, change it there too.
PROMPT_TEMPLATE = """Turn this app idea into a small, buildable MVP spec. Use plain, simple words. Do not invent any numbers — no market size, no revenue, no download counts, no prices. If you do not know something, say so instead of guessing.

App idea: {idea}
Source: {source}

Write the spec in exactly this structure, with these headings, in this order:

## Problem
One paragraph, in plain words. What problem does this app solve, and for whom? No numbers, no hype.

## Users
Who is this app for? Name the one main group of people first, then at most one second group. One or two short sentences each.

## Core features
At most 5 features. Each feature is one sentence. Only the features needed for the very first version — nothing extra.

## Screens
List the screens the app needs, at most 6. One short line per screen, saying what the user does on it.

## Data model
What the app stores. Local-first: data lives on the user's own phone or computer first. List each thing stored (for example: tasks, settings) and, in a few words, what is kept for each one. No cloud account, no server, no sign-in unless the idea cannot work without it — and if so, say so plainly.

## What is OUT of scope
An explicit list of things this first version will NOT do. Be specific — name the features, screens, or extras that are tempting but left out on purpose.
"""

DEFAULT_OLLAMA_URL = "http://localhost:11434"
MODEL = "llama3.1"


def build_prompt(idea, source):
    source_text = source if source else "(none given)"
    return PROMPT_TEMPLATE.format(idea=idea, source=source_text)


def dated_path(out_dir, prefix, ext, date_str):
    """Return a path like <prefix>-YYYY-MM-DD.<ext>, adding a time suffix
    if that file already exists so we never overwrite a previous spec."""
    path = os.path.join(out_dir, "%s-%s.%s" % (prefix, date_str, ext))
    if not os.path.exists(path):
        return path
    stamp = datetime.datetime.now().strftime("%H%M%S")
    return os.path.join(out_dir, "%s-%s-%s.%s" % (prefix, date_str, stamp, ext))


def ollama_generate(ollama_url, prompt, timeout=300):
    """POST the prompt to Ollama and return the generated text.

    Raises on any failure (not reachable, bad response, timeout).
    Uses only the standard library so no extra install is needed.
    """
    url = ollama_url.rstrip("/") + "/api/generate"
    body = json.dumps(
        {"model": MODEL, "prompt": prompt, "stream": False}
    ).encode("utf-8")
    request = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError("Ollama returned HTTP %s" % response.status)
        data = json.loads(response.read().decode("utf-8"))
    text = data.get("response", "")
    if not text.strip():
        raise RuntimeError("Ollama returned an empty response")
    return text


def fallback_no_ollama(prompt, out_dir, date_str):
    """Ollama is not reachable: print the prompt and save it as a .txt file
    so it can be pasted into any local chat instead. Never fake a spec."""
    txt_path = dated_path(out_dir, "mvp-prompt", "txt", date_str)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(prompt)
    print(prompt)
    print()
    print("=" * 60)
    print("Ollama was not reachable at %s" % DEFAULT_OLLAMA_URL)
    print("No spec was made up. The prompt above was saved to:")
    print("  %s" % txt_path)
    print("Start Ollama on your laptop (ollama serve, then")
    print("ollama pull llama3.1), or paste the prompt into any")
    print("local AI chat yourself, then run this script again.")
    print("=" * 60)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Turn one app idea into an MVP spec with local Ollama."
    )
    parser.add_argument("--idea", required=True, help="The app idea, in plain words.")
    parser.add_argument("--source-url", default="",
                        help="Link where the idea came from (optional).")
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL,
                        help="Ollama base URL (default: %(default)s).")
    parser.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)),
                        help="Folder to save the spec in (default: this script's folder).")
    args = parser.parse_args(argv)

    prompt = build_prompt(args.idea.strip(), args.source_url.strip())
    date_str = datetime.date.today().isoformat()

    try:
        spec = ollama_generate(args.ollama_url, prompt)
    except Exception as exc:  # not reachable, timeout, bad response, ...
        print("Could not reach Ollama (%s)." % exc, file=sys.stderr)
        return fallback_no_ollama(prompt, args.out_dir, date_str)

    spec_path = dated_path(args.out_dir, "mvp", "md", date_str)
    header = "# MVP Spec — %s\n\nIdea: %s\n" % (date_str, args.idea.strip())
    if args.source_url.strip():
        header += "Source: %s\n" % args.source_url.strip()
    header += "\n"
    with open(spec_path, "w", encoding="utf-8") as f:
        f.write(header + spec.strip() + "\n")
    print("MVP spec saved to:")
    print("  %s" % spec_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
