#!/usr/bin/env python3
"""Generate one app idea per day with Google AI Studio (Gemini API), free tier.

This is the daily idea step for the app-idea automation. It replaces the
old TikTok scraper (idea_finder.py), which TikTok blocks — the scraper
found nothing, so ideas.csv stayed empty and no app was ever started.

What it does
------------
1. Calls the Gemini API (Google AI Studio, free tier, no card) to invent
   ONE simple, buildable app idea for today.
2. Calls the Gemini API again to turn that idea into a structured MVP
   spec (same structure as mvp_spec.py: problem, users, max 5 core
   features, screens, data model, out of scope).
3. Appends the idea to ideas.csv, records it in seen.json, and saves
   the spec as mvp-YYYY-MM-DD.md in this folder.

Setup (one time, free)
----------------------
1. Go to https://aistudio.google.com and sign in with a Google account.
2. Open "Get API key", click "Create API key", copy the key.
   No credit card, no billing setup — the key is live immediately.
3. In the GitHub repo, add it as a secret named GEMINI_API_KEY
   (Settings > Secrets and variables > Actions > New repository secret).
   The workflow passes it in as an environment variable; the key is
   never written to any file and never printed in logs.

Cost: $0. The Gemini API free tier covers input and output tokens for
Flash models. Rate limits apply per project (shown in AI Studio);
one idea + one spec a day is far below them.

Honest trade-off
----------------
Gemini invents the idea from what it knows — it cannot see today's
live TikTok trends the way the old scraper tried to. What you gain is
reliability: an idea (and a spec) every single day, in the cloud, with
no laptop needed. The old TikTok path (idea_finder.py --manual) still
exists if you ever want a real viral idea from TikTok instead.

Rules the script never breaks
------------------------------
* No invented numbers — no market size, no revenue, no download
  counts, no prices. If Gemini returns numbers anyway, the idea is
  still saved, but the spec prompt tells it not to invent them.
* No duplicate ideas: the seen list is sent in the prompt AND checked
  after. A duplicate is retried once, then the run stops cleanly.
* No crash: missing key, rate limit (429), unknown model (404), or
  network error all log clearly and exit 0. The run still passes.

Model names change fast (Gemini 2.5 Flash free access ended Dec 1,
2026). The script tries a short fallback list in order and uses the
first model that answers, so a rename does not kill the run. Set
GEMINI_MODEL to pin one model instead.
"""

import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE, "ideas.csv")
SEEN_PATH = os.path.join(BASE, "seen.json")

CSV_FIELDS = ["date", "idea", "source_url", "virality_signals", "status"]

# Free-tier Flash models, tried in order. First one that answers wins.
# (2.5 Flash free access ended Dec 1, 2026 — do not put it back.)
MODEL_FALLBACKS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
]

API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

# The MVP spec prompt — same structure as mvp_spec.py / mvp_prompt.md.
# Keep them in sync: if you change the wording here, change it there too.
SPEC_TEMPLATE = """Turn this app idea into a small, buildable MVP spec. Use plain, simple words. Do not invent any numbers — no market size, no revenue, no download counts, no prices. If you do not know something, say so instead of guessing.

App idea: {idea}
Source: Google AI Studio (Gemini) — idea generated for today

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

IDEA_PROMPT = """You are helping a beginner pick ONE small app idea to build today. The app will be built with a free no-code AI app builder, so it must be simple.

Rules for the idea:
- It solves a real, everyday problem for ordinary people — something they already struggle with or pay to fix.
- It is simple enough to build in 1 or 2 days: a few screens, local data, no sign-in, no social network, no AI chatbot, no clone of a big famous app.
- It has a clear way to charge money: a monthly subscription or a one-time purchase. Name how it charges in one short phrase.
- It must NOT be any of these ideas already tried:
{seen}
- Do not invent any numbers — no market size, no revenue, no download counts, no prices.

Reply with exactly these three lines and nothing else:
IDEA: <the app idea in one sentence>
WHY: <why people would want it, in one sentence>
CHARGE: <how it charges, one short phrase>
"""


def log(msg):
    print(f"[idea_generator] {msg}", flush=True)


def normalize(text):
    return re.sub(r"\s+", " ", text.strip().lower())


def load_seen():
    if not os.path.exists(SEEN_PATH):
        return []
    try:
        data = json.loads(open(SEEN_PATH, encoding="utf-8").read())
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError) as exc:
        log(f"WARNING: could not read seen.json ({exc}); starting empty.")
        return []


def save_seen(seen):
    with open(SEEN_PATH, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(sorted(seen), indent=2, ensure_ascii=False) + "\n")


def ensure_csv():
    import csv

    if not os.path.exists(CSV_PATH):
        with open(CSV_PATH, "w", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, fieldnames=CSV_FIELDS).writeheader()


def append_idea(idea, charge, why):
    """Append one idea unless it was already seen. Returns True if added."""
    import csv

    seen = load_seen()
    key = normalize(idea)
    if not key:
        log("Skipping empty idea.")
        return False
    if key in seen:
        log(f"Duplicate — already seen, skipping: {idea[:80]}")
        return False
    ensure_csv()
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as fh:
        csv.DictWriter(fh, fieldnames=CSV_FIELDS).writerow(
            {
                "date": datetime.date.today().isoformat(),
                "idea": idea.strip(),
                "source_url": "google-ai-studio",
                "virality_signals": f"gemini-generated; charge: {charge}; {why}",
                "status": "gemini",
            }
        )
    seen.append(key)
    save_seen(seen)
    log(f"Added idea: {idea[:100]}")
    return True


def gemini_call(api_key, model, prompt, timeout=120):
    """One generateContent call. Returns the model's text.

    Raises urllib.error.HTTPError (with .code) on HTTP failures so the
    caller can tell a 404 (unknown model) from a 429 (rate limit).
    """
    url = f"{API_BASE}/{model}:generateContent?key={api_key}"
    body = json.dumps(
        {"contents": [{"parts": [{"text": prompt}]}]}
    ).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError(f"Unexpected Gemini response: {str(data)[:200]}")


def generate_with_fallback(api_key, prompt):
    """Try each model in turn; use the first that answers.

    Returns (model_used, text). Raises RuntimeError if none works.
    A 404 moves to the next model; a 429 or other error stops the run
    cleanly instead of burning through the list.
    """
    pinned = os.environ.get("GEMINI_MODEL", "").strip()
    models = [pinned] if pinned else MODEL_FALLBACKS
    last_error = None
    for model in models:
        try:
            text = gemini_call(api_key, model, prompt)
            if text.strip():
                log(f"Model answered: {model}")
                return model, text
            log(f"Model {model} returned empty text; trying next.")
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code} from {model}"
            log(f"Model {model} failed: HTTP {exc.code}.")
            if exc.code == 404:
                continue  # unknown/retired model — try the next one
            raise RuntimeError(last_error)
        except Exception as exc:
            raise RuntimeError(f"{model}: {exc}")
    raise RuntimeError(last_error or "no model answered")


def parse_idea(text):
    """Pull IDEA / WHY / CHARGE lines out of the model's reply."""
    idea = why = charge = ""
    for line in text.splitlines():
        line = line.strip()
        if line.upper().startswith("IDEA:"):
            idea = line.split(":", 1)[1].strip()
        elif line.upper().startswith("WHY:"):
            why = line.split(":", 1)[1].strip()
        elif line.upper().startswith("CHARGE:"):
            charge = line.split(":", 1)[1].strip()
    return idea, why, charge


def dated_path(prefix, ext, date_str):
    path = os.path.join(BASE, f"{prefix}-{date_str}.{ext}")
    if not os.path.exists(path):
        return path
    stamp = datetime.datetime.now().strftime("%H%M%S")
    return os.path.join(BASE, f"{prefix}-{date_str}-{stamp}.{ext}")


def print_setup_step():
    print()
    print("SETUP NEEDED (free, one time, about a minute):")
    print("  1. Go to https://aistudio.google.com and sign in with Google.")
    print('  2. Open "Get API key" and click "Create API key". Copy it.')
    print("     No credit card, no billing setup.")
    print("  3. In the GitHub repo, add it as a secret named GEMINI_API_KEY")
    print("     (Settings > Secrets and variables > Actions).")
    print("  The workflow passes the key in as an environment variable.")
    print("  No idea was generated and nothing was invented.")
    print()


def main(argv=None):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        log("No GEMINI_API_KEY in the environment — nothing to call.")
        print_setup_step()
        return 0

    seen = load_seen()
    seen_text = "\n".join(f"- {s}" for s in seen[-30:]) or "(none yet)"

    # --- Step 1: generate today's idea ---
    try:
        _, idea_text = generate_with_fallback(
            api_key, IDEA_PROMPT.format(seen=seen_text)
        )
    except Exception as exc:
        log(f"Could not generate an idea: {exc}")
        log("Nothing was invented. Try again tomorrow — the run still passes.")
        return 0

    idea, why, charge = parse_idea(idea_text)
    if not idea:
        log("Gemini's reply did not contain an IDEA: line. Raw reply:")
        print(idea_text[:500])
        log("Nothing was saved. Try again tomorrow — the run still passes.")
        return 0

    # Duplicate? Ask once for a different idea, then stop cleanly.
    if normalize(idea) in seen:
        log("Gemini repeated an old idea — asking once for a different one.")
        try:
            _, idea_text = generate_with_fallback(
                api_key,
                IDEA_PROMPT.format(seen=seen_text)
                + "\nGive a DIFFERENT idea from the one you just gave.\n",
            )
            idea, why, charge = parse_idea(idea_text)
        except Exception as exc:
            log(f"Retry failed: {exc}")
            return 0
        if not idea or normalize(idea) in seen:
            log("Still a duplicate — nothing saved. Try again tomorrow.")
            return 0

    if not append_idea(idea, charge or "not stated", why or ""):
        return 0

    # --- Step 2: turn the idea into an MVP spec ---
    date_str = datetime.date.today().isoformat()
    try:
        _, spec = generate_with_fallback(
            api_key, SPEC_TEMPLATE.format(idea=idea)
        )
    except Exception as exc:
        log(f"Spec generation failed ({exc}) — idea is saved, spec is not.")
        log("The spec prompt is in mvp_prompt.md; it can be pasted anywhere.")
        return 0

    spec_path = dated_path("mvp", "md", date_str)
    header = (
        f"# MVP Spec — {date_str}\n\nIdea: {idea}\n"
        f"Source: Google AI Studio (Gemini)\n"
        f"Why: {why}\nCharge: {charge}\n\n"
    )
    with open(spec_path, "w", encoding="utf-8") as fh:
        fh.write(header + spec.strip() + "\n")
    log(f"MVP spec saved to {os.path.basename(spec_path)}")
    print()
    print(f"Today's idea: {idea}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
