/**
 * paywall-screen.tsx
 *
 * The paywall screen for an Expo app. Shows the monthly and yearly
 * subscriptions fetched from the store, lets the user buy one, and offers
 * a Restore Purchases button. Uses the useSubscription hook from
 * ./use-subscription.ts — keep both files in the same folder.
 *
 * Replace the TERMS_URL and PRIVACY_URL with YOUR hosted pages before you
 * submit to the App Store (see paywall_guide.md Step 5). Apple requires
 * all three links on a paywall: Restore, Terms, Privacy.
 *
 * Prices come from the store (localizedPrice), never hard-coded, so they
 * are right in every country.
 */

import React from 'react';
import {
  ActivityIndicator,
  Button,
  Linking,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import {
  MONTHLY_SKU,
  YEARLY_SKU,
  useSubscription,
} from './use-subscription';

// --- Replace these with your real hosted pages. ---
const TERMS_URL = 'https://example.com/terms';
const PRIVACY_URL = 'https://example.com/privacy';

export default function PaywallScreen({ onClose }: { onClose: () => void }) {
  const { status, products, error, purchase, restore } = useSubscription();

  const monthly = products.find((p) => p.productId === MONTHLY_SKU);
  const yearly = products.find((p) => p.productId === YEARLY_SKU);

  if (status === 'loading') {
    return (
      <View style={styles.container}>
        <ActivityIndicator size="large" />
        <Text style={styles.body}>Loading subscription options…</Text>
      </View>
    );
  }

  if (status === 'subscribed') {
    return (
      <View style={styles.container}>
        <Text style={styles.title}>You already have Pro.</Text>
        <Text style={styles.body}>Everything is unlocked. Enjoy the app.</Text>
        <Button title="Back to the app" onPress={onClose} />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Go Pro</Text>
      <Text style={styles.body}>
        Unlock everything: unlimited entries, all features, no limits.
      </Text>

      {products.length === 0 ? (
        <Text style={styles.body}>
          Subscription options are not available right now. Check your
          connection and try again later.
        </Text>
      ) : (
        <>
          {monthly ? (
            <View style={styles.option}>
              <Text style={styles.optionTitle}>Monthly</Text>
              <Text style={styles.body}>{monthly.localizedPrice} / month</Text>
              <Button title="Subscribe Monthly" onPress={() => purchase(MONTHLY_SKU)} />
            </View>
          ) : null}

          {yearly ? (
            <View style={styles.option}>
              <Text style={styles.optionTitle}>Yearly</Text>
              <Text style={styles.body}>{yearly.localizedPrice} / year</Text>
              <Button title="Subscribe Yearly" onPress={() => purchase(YEARLY_SKU)} />
            </View>
          ) : null}
        </>
      )}

      <Text style={styles.small}>
        Payment is charged to your Apple ID account when you confirm. Your
        subscription renews automatically unless you cancel at least 24 hours
        before the end of the current period. Manage or cancel anytime in your
        iPhone Settings → Apple ID → Subscriptions.
      </Text>

      {error ? <Text style={styles.error}>{error}</Text> : null}

      <View style={styles.links}>
        <Button title="Restore Purchases" onPress={restore} />
        <Button title="Terms of Use" onPress={() => Linking.openURL(TERMS_URL)} />
        <Button title="Privacy Policy" onPress={() => Linking.openURL(PRIVACY_URL)} />
        <Button title="Not now" onPress={onClose} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 24,
    justifyContent: 'center',
    gap: 16,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    textAlign: 'center',
  },
  body: {
    fontSize: 16,
    textAlign: 'center',
  },
  small: {
    fontSize: 13,
    textAlign: 'center',
  },
  error: {
    fontSize: 14,
    textAlign: 'center',
    color: 'red',
  },
  option: {
    padding: 16,
    borderWidth: 1,
    borderColor: '#ccc',
    borderRadius: 12,
    gap: 8,
  },
  optionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    textAlign: 'center',
  },
  links: {
    gap: 4,
  },
});
