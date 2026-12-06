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
| (a) Find the idea | GitHub Actions (cloud, automatic) | `idea_finder.py` runs once a day, Sun–Fri. It searches TikTok's public pages for "steal my app idea" and related terms, and commits any new idea to `ideas.csv`. |
| (b) Turn the idea into an MVP spec | Her laptop | `mvp_spec.py` turns the idea into a build spec using local Ollama — or the printed prompt pasted into any local chat. |
| (c) Build the app | Her laptop | Paste the spec into Dyad and build. |
| (d) Add the paywall | Her laptop | Add the paywall to the built app (see `paywall_snippets/` in this folder). |

## Why steps (b)–(d) are on her laptop

Ollama runs locally on her own computer — it cannot run inside
GitHub Actions, and Dyad is a laptop app too. So the cloud part
(step a) is automatic, and the build part (steps b–d) happens on
her laptop when she is ready. That split is by design, not a gap.

## When TikTok blocks the finder (this will happen often)

TikTok blocks bots, so many days the automatic search will find
nothing. That is normal and the run still passes — the script never
invents an idea. The manual step is:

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

- `idea_finder.py` — the finder (Python stdlib only, no keys, no login).
- `ideas.csv` — one row per idea: `date, idea, source_url, virality_signals, status`.
- `seen.json` — the dedupe list (idea text already recorded).
- `.github/workflows/daily.yml` — the daily GitHub Action (cloud part only).
- `mvp_spec.py` — step (b), built by another worker.
- `paywall_snippets/` — step (d), built by another worker.

## Honest note

Nothing here promises money. A viral TikTok idea is only a starting
point — whether an app built from it earns anything depends on the
build, the paywall, and whether people actually want it.
