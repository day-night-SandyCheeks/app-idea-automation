# Paywall Guide — add a subscription without RevenueCat or any paid service

Part 3 of the viral-app-idea automation. Your app is built in Dyad (see
`dyad_pack.md`). This guide adds the paywall: the screen that asks the user to
subscribe, and the code that checks whether they have paid.

**The free way:** Apple's own StoreKit (on iOS) through the free `expo-iap`
library. No RevenueCat, no server, no paid service. Apple takes its normal
store cut of each sale, but you pay nothing extra to run this.

## What this does NOT do (plainly)

- No RevenueCat, no third-party paywall service, no monthly fee to anyone.
- No server-side receipt validation. The app checks the purchase on the device
  itself, using Apple's own system. That is simpler and free, and it is also
  easier to fake than server validation — for a small first app, that trade-off
  is fine. If an app ever makes real money, server validation is the upgrade.
- No Android setup in this guide. The same `expo-iap` code also works with
  Google Play Billing on Android, but the store setup steps below are iOS only.
  Do Android later, one store at a time.
- No guarantee of sales or income. A paywall is just the thing that lets people
  pay you. It does not make people pay you.

## The one cost you cannot avoid

**Apple Developer Program — $99/year.** You need this to sell anything on the
App Store. It is Apple's fee, not ours, and there is no free way around it.
This is your step, not something the automation does: enroll at
developer.apple.com, pay $99/year, and use that account for the steps below.
Until you have it, you can build and test everything except a real purchase.

## Step 0 — Decide the products (5 minutes, do this first)

Two subscriptions. Keep the names boring and clear:

| Product ID | Type | Price (suggested) |
|---|---|---|
| `com.jessica.APPNAME.pro.monthly` | Auto-renewable subscription, 1 month | $4.99/month |
| `com.jessica.APPNAME.pro.yearly` | Auto-renewable subscription, 1 year | $29.99/year |

Replace `APPNAME` with your app's name in lowercase, no spaces — for example
`com.jessica.waterbuddy.pro.monthly`. **Write these two IDs down.** The exact
same IDs must appear in App Store Connect (Step 1) and in the code
(`paywall_snippets/use-subscription.ts`). If they don't match exactly, the app
will never find the products and the paywall will show nothing.

What the subscription unlocks is your call — one clear thing, for example
"unlimited entries" or "all features". Free users keep the basic version; the
paywall only gates the extra. Decide this before Step 1.

## Step 1 — Create the products in App Store Connect (your step, needs the $99 account)

1. Go to App Store Connect → your app → **Monetization → Subscriptions**.
2. Create a **Subscription Group** (e.g. "Pro"). Put both products in the same
   group — Apple requires this so a user can't buy both at once.
3. Create the **monthly** subscription: paste the monthly product ID from
   Step 0, set the duration to 1 month, set the price.
4. Create the **yearly** subscription: paste the yearly product ID, duration
   1 year, set the price.
5. Fill in the subscription's display name and description (what the user sees
   in the App Store).
6. You do **not** need to submit the app to create these. But Apple will not
   let a real person buy anything until the products are approved with an app
   submission, so test purchases happen in the sandbox (Step 5).

## Step 2 — Install expo-iap

In your app's project folder (the one Dyad made), run:

```bash
npx expo install expo-iap
```

Then add the plugin to `app.json` (or `app.config.js`), inside the `expo`
section:

```json
{
  "expo": {
    "plugins": ["expo-iap"]
  }
}
```

**Two things that trip people up:**

- `expo-iap` works with Expo SDK 51 and newer. If Dyad scaffolded an older
  SDK, upgrade Expo first — don't try to force an old SDK to work.
- In-app purchases **do not work in Expo Go**. To test a purchase you need a
  development build on a real iPhone (`npx expo run:ios --device`). Expo Go is
  fine for testing the app itself, just not the buying part.

If Dyad built you a plain React Native app instead of Expo (it sometimes does),
use `react-native-iap` instead of `expo-iap` — same flow, same function names,
but it needs native setup (`npx pod-install`). This guide only covers the Expo
path.

## Step 3 — The code flow (the files in `paywall_snippets/`)

Four steps, always in this order. The snippet files implement them — you are
not expected to write this from scratch, just to wire the files in:

1. **Connect.** On launch, the app opens a connection to the store
   (`initConnection`). The hook `use-subscription.ts` does this.
2. **Fetch products.** The app asks the store for your two product IDs and gets
   back their real prices and titles (`getSubscriptions`). If this returns
   nothing, your product IDs don't match App Store Connect — check Step 0.
3. **Show the paywall.** `paywall-screen.tsx` shows the two options, the price
   of each, a subscribe button per option, and a "Restore Purchases" link.
4. **Purchase and check.** Tapping subscribe calls `requestPurchase`. When
   Apple confirms it, the app finishes the transaction (`finishTransaction`)
   and saves "subscribed" on the device (AsyncStorage). Every launch, the app
   checks past purchases (`getAvailablePurchases`) so a paying user stays
   unlocked after reinstalling or switching phones.

File map:

- `paywall_snippets/use-subscription.ts` — the hook: connect, fetch products,
  buy, restore, remember the subscription on the device. Use it anywhere you
  need to know "has this user paid?".
- `paywall_snippets/paywall-screen.tsx` — the paywall screen itself. Drop it
  into your app and show it when a free user taps a locked feature.
- `paywall_snippets/storekit-notes.md` — the same flow in native Swift/StoreKit
  terms, for later, if you ever leave Expo.

**One version warning:** `expo-iap`'s function names have changed between
versions (for example `requestPurchase`'s options shape). The snippets follow
the API as documented in the `expo-iap` repo (v2.x). If your installed version
complains about a function name, check that version's own docs — the flow
above stays the same, only a name may differ. Do not guess; read the error.

## Step 4 — Paywall screen copy (use this wording)

Short and plain. Replace `[APP NAME]` and the feature line with yours. Put the
price exactly as Apple returns it — never hard-code a price in the text, or it
will be wrong in other countries.

> **Go Pro**
>
> Unlock everything in [APP NAME]: [one line — e.g. "unlimited entries,
> all themes, and no limits, ever."]
>
> Monthly — $4.99/month
> Yearly — $29.99/year (save 50%)
>
> [Subscribe Monthly]  [Subscribe Yearly]
>
> Payment is charged to your Apple ID account when you confirm. Your
> subscription renews automatically unless you cancel at least 24 hours before
> the end of the current period. Manage or cancel anytime in your iPhone
> Settings → Apple ID → Subscriptions.
>
> [Restore Purchases]
>
> [Terms of Use]  [Privacy Policy]

Apple requires the Restore Purchases link, the Terms link, and the Privacy
Policy link on any paywall. Do not ship without all three.

## Step 5 — Privacy Policy and Terms of Use (required before you submit)

Apple will reject your app without a privacy policy URL and a terms URL. You
need both as real web pages you can link to.

Free option (verified by search, Dec 5, 2026): **app-privacy-policy-generator**
— a free, open-source generator that makes a privacy policy *and* terms of use
for mobile apps. Its code is on GitHub at
`github.com/nisrulz/app-privacy-policy-generator` and the web app is linked
from that page. Fill in the wizard, answer honestly about what your app
collects (for these apps: almost nothing — data stays on the device), and host
the result somewhere public. A generated policy is a template, not legal
advice — read it before you publish it, and make sure it matches what your app
actually does.

Hosting the page for free: any free static host works (for example a GitHub
Pages page in your repo). The URL just has to be public and stay up.

## Step 6 — Test before you ship

1. In Xcode, add a **sandbox tester** account (App Store Connect → Users and
   Access → Sandbox Testers). This is a fake Apple ID that can "buy" without
   real money.
2. Build the app to your real iPhone with `npx expo run:ios --device`.
3. Open the paywall, tap Subscribe Monthly, sign in with the sandbox tester.
   The purchase should go through and the app should unlock.
4. Kill the app, reopen it — it should still be unlocked (the launch check).
5. Delete the app, reinstall, tap **Restore Purchases** — it should unlock
   again without paying twice.
6. If any step fails, check in this order: (a) product IDs match exactly,
   (b) products exist in App Store Connect, (c) you are on a real device, not
   Expo Go or a simulator.

## Steps in order (checklist)

- [ ] Step 0 — product IDs decided and written down
- [ ] Step 1 — products created in App Store Connect ($99 account needed)
- [ ] Step 2 — `expo-iap` installed, plugin added to `app.json`
- [ ] Step 3 — `use-subscription.ts` and `paywall-screen.tsx` added to the app
- [ ] Step 4 — paywall copy in place, with Restore / Terms / Privacy links
- [ ] Step 5 — privacy policy + terms generated and hosted at public URLs
- [ ] Step 6 — sandbox purchase, relaunch check, and restore all tested
