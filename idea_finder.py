#!/usr/bin/env python3
"""
idea_finder.py — find one viral app idea per day, for free.

What it does
------------
Tries to find app ideas from TikTok's public pages via a public web
search (no login, no API key, no paid service). TikTok blocks bots
most of the time, so this script is built to fail gracefully:

* If TikTok / the search is blocked or returns nothing usable, the
  script logs that clearly, does NOT invent an idea, does NOT crash,
  and exits 0. The run still passes.
* In that case the manual step is printed: open TikTok, search for
  "steal my app idea", pick the most viral video by views/likes, and
  add it with:
      python3 idea_finder.py --manual --idea "..." --url "..." --signals "..."
  The manual path is a real, first-class path — not an afterthought.

Output
------
ideas.csv in this same folder, one row per idea:
    date, idea, source_url, virality_signals, status
Deduping is by idea text (case/whitespace-insensitive), tracked in
seen.json next to the script.

Stdlib only — no third-party packages, no API keys, no login.
"""

import argparse
import csv
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV_PATH = BASE / "ideas.csv"
SEEN_PATH = BASE / "seen.json"

SEARCH_TERMS = [
    "steal my app idea",
    "app idea",
    "app idea nobody made",
]

CSV_FIELDS = ["date", "idea", "source_url", "virality_signals", "status"]

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)


def log(msg):
    print(f"[idea_finder] {msg}", flush=True)


def normalize(text):
    return re.sub(r"\s+", " ", text.strip().lower())


def load_seen():
    if not SEEN_PATH.exists():
        return set()
    try:
        data = json.loads(SEEN_PATH.read_text(encoding="utf-8"))
        return set(data) if isinstance(data, list) else set()
    except (json.JSONDecodeError, OSError) as exc:
        log(f"WARNING: could not read seen.json ({exc}); starting with an empty seen set.")
        return set()


def save_seen(seen):
    SEEN_PATH.write_text(
        json.dumps(sorted(seen), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def ensure_csv():
    """Create ideas.csv with a header if it does not exist yet."""
    if not CSV_PATH.exists():
        with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, fieldnames=CSV_FIELDS).writeheader()


def append_idea(idea, source_url, signals, status="new"):
    """Append one idea unless its text was already seen. Returns True if added."""
    seen = load_seen()
    key = normalize(idea)
    if not key:
        log("Skipping empty idea.")
        return False
    if key in seen:
        log(f"Duplicate — already seen, skipping: {idea[:80]}")
        return False

    ensure_csv()
    with CSV_PATH.open("a", newline="", encoding="utf-8") as fh:
        csv.DictWriter(fh, fieldnames=CSV_FIELDS).writerow(
            {
                "date": date.today().isoformat(),
                "idea": idea.strip(),
                "source_url": source_url or "",
                "virality_signals": signals or "",
                "status": status,
            }
        )
    seen.add(key)
    save_seen(seen)
    log(f"Added idea: {idea[:100]}")
    return True


def fetch(url, timeout=15):
    """Fetch a page as text. Returns (status_code, text) or (None, error)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception as exc:  # network down, DNS, timeout, blocked, etc.
        return None, str(exc)


def search_web_for_tiktok(term):
    """
    Public web search (DuckDuckGo HTML, no key) for TikTok videos
    matching the term. Returns a list of (title, url) pairs.
    """
    query = urllib.parse.quote_plus(f'site:tiktok.com "{term}"')
    url = f"https://html.duckduckgo.com/html/?q={query}"
    status, text = fetch(url)
    if status != 200:
        log(f"Web search for {term!r} unavailable (HTTP {status}).")
        return []
    results = []
    # DuckDuckGo HTML results look like: <a class="result__a" href="...">Title</a>
    for href, title in re.findall(
        r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', text, re.DOTALL
    ):
        title = html.unescape(re.sub(r"<[^>]+>", "", title)).strip()
        href = html.unescape(href)
        if "tiktok.com" in href and title:
            results.append((title, href))
    if not results:
        log(f"Web search for {term!r} returned no usable TikTok results.")
    return results


def try_tiktok_search_page(term):
    """
    Try TikTok's own public search page. Usually blocked (403 / empty
    page) because TikTok blocks bots — that is an expected outcome,
    not an error. Returns a list of (title, url) pairs, usually [].
    """
    query = urllib.parse.quote_plus(term)
    url = f"https://www.tiktok.com/search?q={query}"
    status, text = fetch(url)
    if status != 200:
        log(f"TikTok search page for {term!r} blocked/unavailable (HTTP {status}).")
        return []
    # Public TikTok pages are JS-heavy; pull any readable video captions.
    captions = re.findall(r'"desc"\s*:\s*"([^"]{20,200})"', text)
    results = []
    for caption in captions:
        caption = html.unescape(caption).strip()
        if any(word in caption.lower() for word in ("app", "idea")):
            results.append((caption, url))
    return results


def find_ideas():
    """Try the public sources. Returns a list of (idea, url, signals)."""
    found = []
    for term in SEARCH_TERMS:
        for title, url in search_web_for_tiktok(term):
            # Only keep results that actually read like an app idea.
            if "app" in title.lower() and "idea" in title.lower():
                found.append((title, url, f"search term: {term}"))
        if found:
            break  # one good term is enough for one idea a day
        for title, url in try_tiktok_search_page(term):
            found.append((title, url, f"TikTok search: {term}"))
        if found:
            break
    return found


def print_manual_step():
    print()
    print("MANUAL STEP (needed because TikTok blocks bots / no idea found):")
    print("  1. Open TikTok on your phone.")
    print('  2. Search for "steal my app idea".')
    print("  3. Pick the most viral video (most views / likes).")
    print("  4. Add it by hand with:")
    print('       python3 idea_finder.py --manual --idea "one-sentence app idea" \\')
    print('           --url "https://www.tiktok.com/@creator/video/..." \\')
    print('           --signals "e.g. 2.1M views, 180K likes"')
    print("  This is the normal path when TikTok is blocked — the run still passes.")
    print()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Find one viral app idea per day (free, no login, no API key)."
    )
    parser.add_argument("--manual", action="store_true",
                        help="Add an idea by hand instead of searching.")
    parser.add_argument("--idea", default="", help="The app idea in one sentence.")
    parser.add_argument("--url", default="", help="Source TikTok URL.")
    parser.add_argument("--signals", default="",
                        help="Virality signals, e.g. '2.1M views, 180K likes'.")
    args = parser.parse_args(argv)

    ensure_csv()

    if args.manual:
        if not args.idea.strip():
            parser.error("--manual needs --idea \"...\"")
        added = append_idea(args.idea, args.url, args.signals, status="manual")
        if added:
            log("Manual idea saved to ideas.csv.")
        else:
            log("Manual idea was a duplicate — nothing added.")
        return 0

    log("Searching public web / TikTok pages for app ideas...")
    ideas = find_ideas()
    added = 0
    for idea, url, signals in ideas:
        if append_idea(idea, url, signals, status="found"):
            added += 1
        if added >= 1:
            break  # one idea per day is the goal

    if added:
        log(f"Done: {added} new idea(s) in ideas.csv.")
    else:
        log("No new idea found automatically (TikTok blocks bots / no usable result).")
        log("No idea was invented. ideas.csv is unchanged apart from its header.")
        print_manual_step()
    return 0


if __name__ == "__main__":
    sys.exit(main())
