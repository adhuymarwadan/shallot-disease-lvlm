import { NavigationContainer, type Theme } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { colors } from './constants/theme';
import type { ScanRecord } from './lib/types';
import BerandaScreen from './screens/BerandaScreen';
import HasilScreen from './screens/HasilScreen';
import RiwayatScreen from './screens/RiwayatScreen';

/** Parameter tiap layar — dipakai untuk mengetikkan navigation dan route. */
export type RootStackParamList = {
  Beranda: undefined;
  Hasil: { record: ScanRecord };
  Riwayat: undefined;
};

const Stack = createNativeStackNavigator<RootStackParamList>();

const tema: Theme = {
  dark: false,
  colors: {
    primary: colors.primary,
    background: colors.background,
    card: colors.surface,
    text: colors.text,
    border: colors.border,
    notification: colors.accent,
  },
  fonts: {
    regular: { fontFamily: 'System', fontWeight: '400' },
    medium: { fontFamily: 'System', fontWeight: '500' },
    bold: { fontFamily: 'System', fontWeight: '700' },
    heavy: { fontFamily: 'System', fontWeight: '900' },
  },
};

export default function App() {
  return (
    // SafeAreaProvider wajib ada: GradientHeader memakai useSafeAreaInsets
    // untuk menyesuaikan jarak atas dengan tinggi status bar tiap perangkat.
    <SafeAreaProvider>
      <NavigationContainer theme={tema}>
        <StatusBar style="light" />
        {/* Header bawaan dimatikan: tiap layar memakai GradientHeader sendiri. */}
        <Stack.Navigator screenOptions={{ headerShown: false }}>
          <Stack.Screen name="Beranda" component={BerandaScreen} />
          <Stack.Screen name="Hasil" component={HasilScreen} />
          <Stack.Screen name="Riwayat" component={RiwayatScreen} />
        </Stack.Navigator>
      </NavigationContainer>
    </SafeAreaProvider>
  );
}
