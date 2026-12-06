# Dyad Build Pack — turn an MVP spec into a working app

Part 3 of the viral-app-idea automation. One app idea per day: idea → MVP spec
(from a local AI) → build in Dyad → add a paywall (see `paywall_guide.md`).

No Claude, no Newly.app, no RevenueCat, no paid service anywhere in this pack.
Dyad is free and open source. You pay nothing to Dyad itself.

## What Dyad is (verified by web search, Dec 5, 2026)

- A free, open-source desktop app from dyad.sh. It runs on your own computer
  (Windows, Mac, Linux). No account, no sign-up, no email needed to use it.
- You describe an app in a chat box, a language model writes the code, and Dyad
  shows a live preview next to the chat. The code lives as normal files in a
  folder on your computer (by default under a `dyad-apps` folder), so you own it.
- You bring your own model: paste an API key (Google Gemini has a free tier),
  or run a model locally with Ollama — fully free, nothing leaves your machine.
  Dyad needs Node.js installed on your computer to run the apps it builds.
- Every change Dyad makes is saved as a version, so you can undo a bad change
  with one click.
- Dyad Pro exists as an optional paid extra (hosted model credits and Pro
  modes). You do not need it. The free core does the building.

## One honest limit — read this before you start

Dyad's built-in templates are **web apps** (React + Vite, or Next.js). It does
not ship a React Native / Expo template. The prompt below asks Dyad to scaffold
an **Expo** app anyway, because that is what you need for the App Store — and
Dyad can often do it — but if the Expo scaffold comes out broken or Dyad keeps
fighting you, **build the web version first** with the same spec (just delete
the "React Native / Expo" line from the prompt). A working web app of the same
idea beats a stuck mobile build, and the idea, screens and paywall logic all
carry over when you move to Expo later.

## Exact steps in Dyad

1. **Install Dyad.** Go to dyad.sh, download the Windows installer
   (Setup.exe), run it. No account to create.
2. **Connect a model.** Open Dyad → Settings → add your model:
   - Free option: a Google Gemini API key (Gemini has a free tier), or
   - Fully local and free: Ollama running on your computer
     (`http://localhost:11434`). No key, no account, nothing leaves your machine.
   - If either of these screens looks different from this description, stop and
     check dyad.sh/docs — Dyad's settings screens change between versions, and
     this pack does not guess at them.
3. **Start a new project.** In Dyad, create a new app. Give it the app's name.
4. **Paste the prompt.** Copy the whole prompt template below, replace
   `[MVP SPEC]` with today's MVP spec (and `[APP NAME]` with the app name),
   and paste it as your first message. A detailed first prompt matters — it is
   much easier to fix a good first build than to rescue a vague one.
5. **Watch the preview.** Dyad writes the code and shows the app running next
   to the chat. Wait for it to finish before judging it.
6. **Iterate with short follow-up messages.** One fix at a time, in plain
   words, for example:
   - "The home screen button does nothing — make it save the entry."
   - "Make the text bigger and the buttons easier to tap."
   - "Add a settings screen with a button to clear all my data."
   - If a change makes things worse, use the version history at the top of the
     chat to restore the previous version. Nothing is lost.
7. **When the app works, add the paywall.** Follow `paywall_guide.md` in this
   same folder, and use the snippets in `paywall_snippets/`.

## The prompt template (copy-paste)

Copy everything between the lines. Replace the two placeholders.

---

Build an app called [APP NAME] using React Native and Expo (TypeScript).

Here is the MVP spec for this app:

[MVP SPEC]

Follow these rules:

1. **Screens:** Build exactly the screens described in the spec above, no more
   and no fewer. Add bottom-tab or stack navigation so the user can move
   between them.
2. **Local data first:** Store all user data on the device with AsyncStorage.
   No backend, no paid service, no account, no sign-in. The app must work
   fully offline.
3. **Simple, clean design:** Plain, readable layout. Big enough text and
   buttons to tap easily. One accent colour used consistently. No clutter.
4. **Real content only:** Never use placeholder text like "lorem ipsum" or
   "coming soon". Every screen must show real words and working buttons from
   the spec. If the spec does not say what goes on a screen, ask me instead
   of inventing filler.
5. **No paid services:** Do not add RevenueCat, Firebase, Supabase, analytics,
   ads, or any library that needs an account or a key. Only free, local
   libraries.
6. **Keep it small:** Build the smallest version that does what the spec says.
   Do not add extra features I did not ask for.

When you are done, tell me in plain words: what screens the app has, what each
button does, and what to tap first to try it.

---

## After the first build — checklist

- [ ] **Run it.** The preview in Dyad should show the app. If it shows an
      error instead, read the error, then send Dyad one short message with the
      error text and ask it to fix that one error. Fix errors one at a time —
      never paste five errors at once.
- [ ] **Tap through every screen.** Check every button does what the spec says.
      If a button does nothing, tell Dyad exactly which button, on which
      screen, and what it should do.
- [ ] **Check the data saves.** Add something, close the app preview, reopen
      it. Your entry should still be there (AsyncStorage). If it is gone, tell
      Dyad "data does not save after restart — fix it".
- [ ] **Test on your phone.** If Dyad built an Expo app, run it on your phone
      with the Expo Go app (scan the QR code). This tests the look and the taps
      only — **in-app purchases do NOT work in Expo Go**. Purchases need a
      development build on a real device; see `paywall_guide.md`.
- [ ] **No placeholder text anywhere.** Search the app for "lorem", "coming
      soon", "placeholder" or "TODO". If any shows up, tell Dyad to replace it
      with real content.
- [ ] **Save your work.** Dyad already versions every change, but also keep a
      copy of the project folder somewhere safe. The code is yours — do not
      lose it.
- [ ] **Only then, add the paywall.** See `paywall_guide.md`.

## Placeholders in this file

- `[APP NAME]` — the app's name, e.g. "Daily Water Buddy".
- `[MVP SPEC]` — the full MVP spec from the previous step of the daily loop
  (screens, what each screen does, what data is stored). Paste the whole spec,
  don't summarise it.
