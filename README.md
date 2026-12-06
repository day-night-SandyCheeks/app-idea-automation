# Viral App Idea Automation — the free version

One app idea per day, Sunday–Friday (Saturday is skipped — Sabbath rest day),
built for free. No Claude, no Newly.app, no RevenueCat.

## Where this came from

A reel by Sarah (@sarah.createsthings) claims $5K/week building apps as a
beginner using TikTok trends + Claude AI + Newly.app + RevenueCat paywalls.
This is Jessica's version, with every paid piece swapped for a free one:

| Reel's version | This version (free) |
|---|---|
| Claude AI (paid) | Google AI Studio — Gemini API, free tier, no card |
| Newly.app (paid) | Dyad, free local AI app builder |
| RevenueCat paywalls (paid) | Native StoreKit via expo-iap / react-native-iap (free) |
| TikTok trends | Gemini generates the idea (from what it knows — see the trade-off below) |

## The daily loop

1. **Generate the idea + the MVP spec** — GitHub Actions runs
   `idea_generator.py` every morning (6:00 AM PT, Sun–Fri). It calls the
   Gemini API (Google AI Studio, free tier) twice: once to invent one
   simple, buildable app idea for today, once to turn it into a structured
   spec (`mvp-YYYY-MM-DD.md`): problem, users, max 5 core features,
   screens, data model, out of scope. The idea is recorded in `ideas.csv`
   and deduped in `seen.json`. No key, rate limit, or API error ever fails
   the run, and nothing is ever invented when the API cannot answer.
2. **Build it** — paste the spec into Dyad (see `dyad_pack.md`) and build.
3. **Add the paywall** — follow `paywall_guide.md` with the snippets in
   `paywall_snippets/` (monthly + yearly subscription, restore purchases).

Steps 2–3 run on her laptop because Dyad is local — it cannot run in
GitHub Actions. The idea and the spec now run in the cloud, so no laptop
is needed for those. See `daily-loop.md` for the full what-runs-where.

**Trade-off, stated plainly:** Gemini invents the idea from what it
knows — it cannot see today's live TikTok trends the way the old scraper
tried to. What you gain is reliability: an idea and a spec every single
day, with no laptop needed. The old TikTok path still exists
(`idea_finder.py --manual`) if you ever want a real viral idea from
TikTok instead.

## Files

- `idea_generator.py` — generates the daily idea + MVP spec via Google AI
  Studio (Gemini API, free tier). Needs the `GEMINI_API_KEY` secret.
  Python stdlib only, no installs.
- `ideas.csv` — one row per idea: date, idea, source_url, virality_signals, status.
- `seen.json` — dedupe list for the generator.
- `.github/workflows/daily.yml` — the daily GitHub Action (cloud part only).
- `idea_finder.py` — the old TikTok finder, now the manual path only:
  `python3 idea_finder.py --manual --idea "..." --url "..." --signals "..."`.
- `mvp_spec.py` — the same spec prompt, for local Ollama (fallback only).
- `mvp_prompt.md` — the same prompt, copy-paste, for any local chat.
- `dyad_pack.md` — copy-paste Dyad prompt template + build steps.
- `paywall_guide.md` — subscription paywall without RevenueCat.
- `paywall_snippets/` — `paywall-screen.tsx`, `use-subscription.ts`,
  `storekit-notes.md`.
- `daily-loop.md` — what runs where and why.

## What you need first (her steps, not automated)

- **A free Google AI Studio API key** (about a minute, no card): go to
  https://aistudio.google.com, sign in with Google, open "Get API key",
  click "Create API key", copy it. Then in the GitHub repo add it as a
  secret named `GEMINI_API_KEY` (Settings > Secrets and variables >
  Actions > New repository secret). Until the secret exists, the daily
  run logs the setup step and does nothing — it never invents an idea.
- **Dyad on her laptop** (free): install from dyad.sh. Note: Dyad's
  built-in templates are web apps (React/Vite, Next.js) — it does not ship
  an Expo/React Native template. The prompt asks for Expo anyway, and the
  pack says to build the web version first if the Expo scaffold fails.
- **Apple Developer Program — $99/year.** Required to publish anything on
  the App Store. There is no free way around it. Until she has it, she can
  build and test everything except a real purchase.
- **App Store review** — Apple reviews every app before it goes live.
- **Promotion** — getting users is the hard part and is NOT automated here.

## The honest money picture (read this before believing the reel)

- The reel's $5K/week is the creator's claim. It is unverified. Never treat
  it as a promise.
- Most apps make $0. A viral TikTok idea is only a starting point — whether
  an app earns anything depends on the build, the paywall, and whether
  people actually want it.
- First money, if it ever comes, is months away at best: build the app,
  pass App Store review, then find users. The paywall lets people pay; it
  does not make people pay.
- Costs: $99/year Apple Developer is the only unavoidable cost. Everything
  in this folder is free. Apple takes its normal store cut of each sale.
- In-app purchases do NOT work in Expo Go — testing a real purchase needs a
  dev build on a real device (`npx expo run:ios --device`).
- Privacy policy + terms of service are required for the App Store. A free
  generator is named in `paywall_guide.md` (app-privacy-policy-generator);
  it is a template, not legal advice.
- Do not copy another app's code, name, or assets. The idea is a starting
  point — the build must be hers.

## Tested

- `idea_generator.py` (Dec 6, 2026): with no `GEMINI_API_KEY` it exits 0
  and prints the setup step, nothing invented; `parse_idea` extracts
  IDEA/WHY/CHARGE lines; model fallback list tries
  gemini-3.6-flash → gemini-3.5-flash-lite → gemini-3.8-flash on 404.
  Live API call not tested here (no key on this machine) — the first
  real run is the next daily run after the secret is added. (Note:
  Gemini 2.5 Flash free access ended Dec 1, 2026 — it is deliberately
  NOT in the fallback list.)
- `idea_finder.py`: plain run exits 0 with the TikTok block logged and
  nothing invented; `--manual` adds an idea; a second identical add is
  correctly deduped. (Verified Dec 5, 2026.) Now the manual path only.
- `mvp_spec.py`: with Ollama unavailable it exits 0, prints the prompt,
  and writes the prompt file; happy path verified against a fake local
  Ollama server (request used model llama3.1, spec file written with all
  six sections); the prompt in `mvp_prompt.md` is character-for-character
  the prompt the script sends. (Verified Dec 5, 2026.) Now a local
  fallback only — the daily run uses Gemini instead.
- Paywall snippets: both `.ts`/`.tsx` files parse cleanly with esbuild.
  (Verified Dec 5, 2026.)
- `daily.yml`: valid YAML, cron `0 14 * * 0-5` (6:00 AM PT, Sun–Fri).
  Now calls `idea_generator.py` with `GEMINI_API_KEY` from secrets and
  commits `ideas.csv`, `seen.json`, and `mvp-*.md`.
- Real Ollama happy path on her laptop is untested (no Ollama on the build
  machine) — the fallback covers her until Ollama is installed.
