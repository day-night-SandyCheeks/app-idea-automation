# Viral App Idea Automation — the free version

One app idea per day, Sunday–Friday (Saturday is skipped — Sabbath rest day),
built for free. No Claude, no Newly.app, no RevenueCat.

## Where this came from

A reel by Sarah (@sarah.createsthings) claims $5K/week building apps as a
beginner using TikTok trends + Claude AI + Newly.app + RevenueCat paywalls.
This is Jessica's version, with every paid piece swapped for a free one:

| Reel's version | This version (free) |
|---|---|
| Claude AI (paid) | Ollama llama3.1, local on her laptop (free) |
| Newly.app (paid) | Dyad, free local AI app builder |
| RevenueCat paywalls (paid) | Native StoreKit via expo-iap / react-native-iap (free) |
| TikTok trends | Same — TikTok search for "steal my app idea" |

## The daily loop

1. **Find the idea** — GitHub Actions runs `idea_finder.py` every morning
   (6:00 AM PT, Sun–Fri). It searches TikTok's public pages for
   "steal my app idea" and related terms and records the most viral idea in
   `ideas.csv`. TikTok blocks bots, so many days it finds nothing — that is
   normal, the run still passes, and nothing is ever invented. On those days
   the manual step is: open TikTok on her phone, search the phrase, pick the
   most viral video, add it with
   `python3 idea_finder.py --manual --idea "..." --url "..." --signals "..."`.
2. **Make the MVP spec** — on her laptop, `mvp_spec.py --idea "..."` sends
   the idea to local Ollama (llama3.1) and writes a structured spec
   (`mvp-YYYY-MM-DD.md`): problem, users, max 5 core features, screens,
   data model, out of scope. If Ollama is not running, it prints the prompt
   instead (same prompt is in `mvp_prompt.md` to paste into any local chat).
3. **Build it** — paste the spec into Dyad (see `dyad_pack.md`) and build.
4. **Add the paywall** — follow `paywall_guide.md` with the snippets in
   `paywall_snippets/` (monthly + yearly subscription, restore purchases).

Steps 2–4 run on her laptop because Ollama and Dyad are local — they cannot
run in GitHub Actions. See `daily-loop.md` for the full what-runs-where.

## Files

- `idea_finder.py` — finds the daily idea (Python stdlib only, no keys).
- `ideas.csv` — one row per idea: date, idea, source_url, virality_signals, status.
- `seen.json` — dedupe list for the finder.
- `.github/workflows/daily.yml` — the daily GitHub Action (cloud part only).
- `mvp_spec.py` — turns the idea into an MVP spec via local Ollama.
- `mvp_prompt.md` — the same prompt, copy-paste, for any local chat.
- `dyad_pack.md` — copy-paste Dyad prompt template + build steps.
- `paywall_guide.md` — subscription paywall without RevenueCat.
- `paywall_snippets/` — `paywall-screen.tsx`, `use-subscription.ts`,
  `storekit-notes.md`.
- `daily-loop.md` — what runs where and why.

## What you need first (her steps, not automated)

- **Ollama on her laptop** (free): install Ollama, then run `ollama serve`
  and `ollama pull llama3.1`. Until then, `mvp_spec.py` prints the prompt
  and she pastes it into a local chat instead.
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

- `idea_finder.py`: plain run exits 0 with the TikTok block logged and
  nothing invented; `--manual` adds an idea; a second identical add is
  correctly deduped. (Verified Dec 5, 2026.)
- `mvp_spec.py`: with Ollama unavailable it exits 0, prints the prompt,
  and writes the prompt file; happy path verified against a fake local
  Ollama server (request used model llama3.1, spec file written with all
  six sections); the prompt in `mvp_prompt.md` is character-for-character
  the prompt the script sends. (Verified Dec 5, 2026.)
- Paywall snippets: both `.ts`/`.tsx` files parse cleanly with esbuild.
  (Verified Dec 5, 2026.)
- `daily.yml`: valid YAML, cron `0 14 * * 0-5` (6:00 AM PT, Sun–Fri).
- Real Ollama happy path on her laptop is untested (no Ollama on the build
  machine) — the fallback covers her until Ollama is installed.
