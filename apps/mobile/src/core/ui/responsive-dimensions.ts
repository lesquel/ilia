import { useSyncExternalStore } from 'react';
import { Platform, useWindowDimensions as useNativeWindowDimensions } from 'react-native';

import type { ScaledSize } from 'react-native';

const STATIC_WEB_DIMENSIONS: ScaledSize = {
  fontScale: 1,
  height: 0,
  scale: 1,
  width: 0,
};

const subscribeHydration = () => () => {};
const getHydratedSnapshot = () => true;
const getServerSnapshot = () => false;

/**
 * Keep web's first render identical to Expo's static HTML. React Native Web
 * reads the real browser width during the first client render, while static
 * export has no viewport and renders at 0 × 0. Wait until hydration completes
 * before exposing those live dimensions to responsive component branches.
 */
export function useWindowDimensions() {
  const dimensions = useNativeWindowDimensions();
  const hydrated = useSyncExternalStore(
    subscribeHydration,
    getHydratedSnapshot,
    getServerSnapshot,
  );

  return Platform.OS === 'web' && !hydrated ? STATIC_WEB_DIMENSIONS : dimensions;
}
