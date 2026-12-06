/**
 * use-subscription.ts
 *
 * Free paywall logic for an Expo app, using expo-iap (Apple StoreKit on iOS).
 * No RevenueCat, no server, no paid service.
 *
 * Flow: initConnection -> getSubscriptions -> requestPurchase ->
 * finishTransaction -> remember the result in AsyncStorage.
 * On every launch, getAvailablePurchases restores the subscription.
 *
 * SETUP: replace the two product IDs below with YOUR IDs from App Store
 * Connect. They must match exactly, or getSubscriptions returns nothing.
 * See paywall_guide.md Step 0.
 *
 * VERSION NOTE: expo-iap's API has changed between versions. This file
 * follows the API as documented in the expo-iap repo (v2.x). If your
 * installed version renames a function, check that version's own docs —
 * the flow stays the same.
 *
 * Purchases do NOT work in Expo Go or the simulator. Test on a real
 * device with a development build (npx expo run:ios --device).
 */

import { useCallback, useEffect, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import {
  initConnection,
  endConnection,
  getSubscriptions,
  getAvailablePurchases,
  requestPurchase,
  finishTransaction,
  purchaseUpdatedListener,
  purchaseErrorListener,
} from 'expo-iap';

// --- Replace these with your real product IDs from App Store Connect. ---
export const SUBSCRIPTION_SKUS = [
  'com.jessica.APPNAME.pro.monthly',
  'com.jessica.APPNAME.pro.yearly',
] as const;

export const MONTHLY_SKU = SUBSCRIPTION_SKUS[0];
export const YEARLY_SKU = SUBSCRIPTION_SKUS[1];

const STORAGE_KEY = 'isSubscribed';

export type SubscriptionStatus = 'loading' | 'free' | 'subscribed';

export interface SubscriptionProduct {
  productId: string;
  title: string;
  description: string;
  localizedPrice: string;
}

function isSubscriptionPurchase(productId: string): boolean {
  return (SUBSCRIPTION_SKUS as readonly string[]).includes(productId);
}

export function useSubscription() {
  const [status, setStatus] = useState<SubscriptionStatus>('loading');
  const [products, setProducts] = useState<SubscriptionProduct[]>([]);
  const [error, setError] = useState<string | null>(null);

  const markSubscribed = useCallback(async () => {
    await AsyncStorage.setItem(STORAGE_KEY, 'true');
    setStatus('subscribed');
  }, []);

  const markFree = useCallback(async () => {
    await AsyncStorage.removeItem(STORAGE_KEY);
    setStatus('free');
  }, []);

  // Connect to the store, load products, and check past purchases.
  useEffect(() => {
    let mounted = true;

    async function setup() {
      try {
        const connected = await initConnection();
        if (!connected || !mounted) return;

        const fetched = await getSubscriptions({ skus: [...SUBSCRIPTION_SKUS] });
        if (mounted) {
          setProducts(fetched as SubscriptionProduct[]);
        }

        // Restore: does this Apple ID already own one of our subscriptions?
        const owned = await getAvailablePurchases();
        const hasSubscription = owned.some((p) => isSubscriptionPurchase(p.productId));
        if (!mounted) return;
        if (hasSubscription) {
          await markSubscribed();
        } else {
          // Fall back to the on-device flag (e.g. bought, then offline).
          const saved = await AsyncStorage.getItem(STORAGE_KEY);
          setStatus(saved === 'true' ? 'subscribed' : 'free');
        }
      } catch (e) {
        if (mounted) {
          setError(e instanceof Error ? e.message : 'Could not connect to the store.');
          setStatus('free');
        }
      }
    }

    setup();
    return () => {
      mounted = false;
      endConnection();
    };
  }, [markSubscribed]);

  // Listen for purchase results. finishTransaction is mandatory:
  // without it, Apple keeps re-delivering the purchase on every launch.
  useEffect(() => {
    const purchaseSub = purchaseUpdatedListener(async (purchase) => {
      try {
        await finishTransaction({ purchase, isConsumable: false });
        if (isSubscriptionPurchase(purchase.productId)) {
          await markSubscribed();
        }
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Could not finish the purchase.');
      }
    });

    const errorSub = purchaseErrorListener((err) => {
      // A cancelled purchase also lands here. Don't scare the user with
      // an error message for simply changing their mind.
      if (err.message && /cancel/i.test(err.message)) return;
      setError(err.message || 'Purchase failed.');
    });

    return () => {
      purchaseSub.remove();
      errorSub.remove();
    };
  }, [markSubscribed]);

  // Buy one of the two subscriptions.
  const purchase = useCallback(
    async (sku: string) => {
      setError(null);
      try {
        await requestPurchase({
          request: {
            ios: { sku },
            android: { skus: [sku] },
          },
        });
        // The result arrives through purchaseUpdatedListener above.
      } catch (e) {
        if (e instanceof Error && /cancel/i.test(e.message)) return;
        setError(e instanceof Error ? e.message : 'Purchase failed.');
      }
    },
    [],
  );

  // Re-check past purchases (the "Restore Purchases" button).
  const restore = useCallback(async () => {
    setError(null);
    try {
      const owned = await getAvailablePurchases();
      if (owned.some((p) => isSubscriptionPurchase(p.productId))) {
        await markSubscribed();
      } else {
        await markFree();
        setError('No past purchase found for this Apple ID.');
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Restore failed.');
    }
  }, [markSubscribed, markFree]);

  return {
    status,
    isSubscribed: status === 'subscribed',
    products,
    error,
    purchase,
    restore,
  };
}
