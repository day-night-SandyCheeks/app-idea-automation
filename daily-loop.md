# Daily loop — viral app idea automation

One app idea per day, built for free. No Claude, no Newly.app, no
RevenueCat — all of those are paid.

## Schedule

**Sunday–Friday only. Saturday is skipped** — Saturday is Jessica's
Sabbath rest day, no work. The GitHub Action runs at 6:00 AM PT,
Sunday through Friday (`cron: "0 14 * * 0-5"` in `daily.yml`).

## What runs where

| Step | Where | How |
|---|---|---|
| (a) Generate the idea | GitHub Actions (cloud, automatic) | `idea_generator.py` calls the Gemini API (Google AI Studio, free tier) once a day, Sun–Fri, and records the idea in `ideas.csv`. |
| (b) Turn the idea into an MVP spec | GitHub Actions (cloud, automatic) | Same run, second Gemini call. Writes `mvp-YYYY-MM-DD.md` and commits it. |
| (c) Build the app | Her laptop | Paste the spec into Dyad and build. |
| (d) Add the paywall | Her laptop | Add the paywall to the built app (see `paywall_snippets/` in this folder). |

## Why steps (c)–(d) are on her laptop

Dyad is a laptop app — it cannot run inside GitHub Actions. So the
cloud part (steps a–b) is automatic, and the build part (steps c–d)
happens on her laptop when she is ready. That split is by design, not
a gap. The idea and the spec no longer need her laptop at all.

## Setup: the free API key (one time)

1. Go to https://aistudio.google.com and sign in with Google.
2. Open "Get API key" and click "Create API key". Copy it.
   No credit card, no billing setup.
3. In the GitHub repo, add it as a secret named `GEMINI_API_KEY`
   (Settings > Secrets and variables > Actions > New repository secret).

Until the secret exists, the daily run logs the setup step and does
nothing — it never invents an idea.

## If the API cannot answer (rate limit, retired model, outage)

The run still passes. The script logs clearly and exits 0, and
nothing is invented. Model names change fast (Gemini 2.5 Flash free
access ended Dec 1, 2026), so the script tries a short fallback list
in order and uses the first model that answers.

## The old TikTok path (manual only now)

The TikTok scraper (`idea_finder.py`) is blocked by TikTok, so it is
no longer the daily path — but the manual step still works if you
ever want a real viral idea from TikTok instead of a Gemini one:

1. Open TikTok on her phone.
2. Search for "steal my app idea".
3. Pick the most viral video (most views / likes).
4. Add it by hand:
   ```bash
   python3 idea_finder.py --manual --idea "one-sentence app idea" \
       --url "https://www.tiktok.com/@creator/video/..." \
       --signals "e.g. 2.1M views, 180K likes"
   ```
   The script dedupes by idea text, so adding the same idea twice
   does nothing the second time.

## Files

- `idea_generator.py` — the daily idea + spec generator (Google AI Studio).
- `ideas.csv` — one row per idea: `date, idea, source_url, virality_signals, status`.
- `seen.json` — the dedupe list (idea text already recorded).
- `.github/workflows/daily.yml` — the daily GitHub Action (cloud part only).
- `idea_finder.py` — the old TikTok finder, manual path only now.
- `mvp_spec.py` — same spec prompt, local Ollama fallback.
- `paywall_snippets/` — step (d), built by another worker.

## Honest note

Nothing here promises money. An app idea is only a starting point —
whether an app built from it earns anything depends on the build, the
paywall, and whether people actually want it. And Gemini's ideas come
from what it knows, not from live TikTok trends — that is the trade
for having an idea every day.
