# StoreKit notes — the same paywall flow in native Swift terms

Use this only if you ever leave Expo and build the app natively in Swift.
For the Expo app, use `use-subscription.ts` and `paywall-screen.tsx` instead
— they do all of this for you through `expo-iap`.

## The flow (StoreKit 2, iOS 15+)

Same four steps as the Expo guide, with the Swift names:

1. **Fetch products.** The product IDs must match App Store Connect exactly —
   the same IDs from `paywall_guide.md` Step 0
   (`com.jessica.APPNAME.pro.monthly`, `com.jessica.APPNAME.pro.yearly`).

   ```swift
   let products = try await Product.products(for: [
       "com.jessica.APPNAME.pro.monthly",
       "com.jessica.APPNAME.pro.yearly"
   ])
   ```

2. **Show the paywall.** Display each product's `displayPrice` (never a
   hard-coded price) with a subscribe button, plus Restore Purchases, Terms,
   and Privacy Policy links. Same copy as in `paywall_guide.md` Step 4.

3. **Purchase.** One line per product:

   ```swift
   let result = try await product.purchase()
   // result is .success(let verification) on a completed purchase.
   // .userCancelled and .pending are not errors — handle them quietly.
   ```

   On `.success`, check the verification result, then **finish** the
   transaction. An unfinished transaction is re-delivered on every launch.

4. **Check entitlement on launch.** Do not trust a flag you saved yourself
   alone — ask the store what this Apple ID currently owns:

   ```swift
   for await result in Transaction.currentEntitlements {
       // Each verified transaction has a productID.
       // If it matches one of your two IDs, the user is subscribed.
   }
   ```

   Also listen for `Transaction.updates` while the app runs, so a purchase
   made (or a renewal, refund, or cancellation) outside the paywall screen
   is picked up.

## Testing

- In-app purchases do **not** work in the simulator for real products.
  Test on a real iPhone, signed in with a **sandbox tester** account
  (App Store Connect → Users and Access → Sandbox Testers).
- For fast local testing, add a **StoreKit Configuration file** in Xcode
  (File → New → File → StoreKit Configuration File) with the same two
  product IDs. That lets you "buy" without the sandbox and without
  App Store Connect.
- Restore check: delete the app, reinstall, and confirm
  `Transaction.currentEntitlements` still finds the subscription.

## What this does NOT do

Same limits as the Expo version: no RevenueCat, no paid service, and no
server-side receipt validation. The check happens on the device. If the app
ever makes real money, add server-side validation of the signed transaction
(`JWSRepresentation`) later.
