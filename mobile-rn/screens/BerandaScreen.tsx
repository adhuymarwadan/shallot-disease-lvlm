import { MaterialCommunityIcons } from '@expo/vector-icons';
import type { NativeStackScreenProps } from '@react-navigation/native-stack';
import * as Haptics from 'expo-haptics';
import * as ImagePicker from 'expo-image-picker';
import { useEffect, useRef, useState } from 'react';
import {
  Alert,
  Animated,
  Image,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';

import type { RootStackParamList } from '../App';
import { Card, GradientHeader, PrimaryButton, SecondaryButton } from '../components/ui';
import { colors, font, radius, shadow, spacing } from '../constants/theme';
import { cekKoneksi, predictDisease } from '../lib/api';
import { insertScan, simpanFoto } from '../lib/history';
import { recordFromPredict } from '../lib/types';

type Props = NativeStackScreenProps<RootStackParamList, 'Beranda'>;

export default function BerandaScreen({ navigation }: Props) {
  const [gambar, setGambar] = useState<string | null>(null);
  const [memuat, setMemuat] = useState(false);
  const [backendHidup, setBackendHidup] = useState<boolean | null>(null);

  // Cek sekali saat layar dibuka supaya pengguna tahu backend mati SEBELUM
  // memotret, bukan setelahnya.
  useEffect(() => {
    cekKoneksi().then(setBackendHidup);
  }, []);

  async function ambilDariKamera() {
    const izin = await ImagePicker.requestCameraPermissionsAsync();
    if (!izin.granted) {
      Alert.alert('Izin kamera diperlukan', 'Aktifkan izin kamera di pengaturan aplikasi.');
      return;
    }
    const hasil = await ImagePicker.launchCameraAsync({ quality: 0.85 });
    if (!hasil.canceled) setGambar(hasil.assets[0].uri);
  }

  async function ambilDariGaleri() {
    const hasil = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ['images'],
      quality: 0.85,
    });
    if (!hasil.canceled) setGambar(hasil.assets[0].uri);
  }

  async function deteksi() {
    if (!gambar) return;
    setMemuat(true);
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
    try {
      const hasil = await predictDisease(gambar);
      // Foto disalin ke direktori dokumen HANYA setelah deteksi berhasil,
      // supaya percobaan yang gagal tidak meninggalkan berkas yatim.
      const path = await simpanFoto(gambar);
      const record = recordFromPredict(hasil, path);
      record.id = await insertScan(record);

      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      navigation.navigate('Hasil', { record });
    } catch (e) {
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      Alert.alert('Deteksi gagal', e instanceof Error ? e.message : String(e));
    } finally {
      setMemuat(false);
    }
  }

  return (
    <View style={s.layar}>
      <GradientHeader
        title="Deteksi Bawang Merah"
        subtitle="Identifikasi penyakit daun berbasis AI"
        right={
          <Pressable
            onPress={() => navigation.navigate('Riwayat')}
            hitSlop={12}
            style={s.tombolRiwayat}
          >
            <MaterialCommunityIcons name="history" size={22} color={colors.textOnDark} />
          </Pressable>
        }
      />

      <ScrollView
        contentContainerStyle={s.isi}
        showsVerticalScrollIndicator={false}
      >
        <StatusBackend hidup={backendHidup} />

        <Card style={s.kartuGambar}>
          {gambar ? (
            <View>
              <Image source={{ uri: gambar }} style={s.pratinjau} resizeMode="cover" />
              <Pressable onPress={() => setGambar(null)} style={s.tombolHapusGambar}>
                <MaterialCommunityIcons name="close" size={18} color={colors.textOnDark} />
              </Pressable>
            </View>
          ) : (
            <View style={s.placeholder}>
              <MaterialCommunityIcons name="leaf-maple" size={54} color={colors.primaryLight} />
              <Text style={s.placeholderJudul}>Belum ada gambar</Text>
              <Text style={s.placeholderPesan}>
                Ambil foto daun bawang merah dari dekat, pastikan pencahayaan cukup
                dan daun terlihat jelas.
              </Text>
            </View>
          )}
        </Card>

        <View style={s.barisTombol}>
          <SecondaryButton
            label="Kamera"
            icon="camera-outline"
            onPress={ambilDariKamera}
            disabled={memuat}
          />
          <SecondaryButton
            label="Galeri"
            icon="image-outline"
            onPress={ambilDariGaleri}
            disabled={memuat}
          />
        </View>

        <PrimaryButton
          label={memuat ? 'Menganalisis...' : 'Deteksi Penyakit'}
          icon="magnify"
          onPress={deteksi}
          loading={memuat}
          disabled={!gambar}
        />

        <PanduanSingkat />
      </ScrollView>
    </View>
  );
}

/** Indikator koneksi backend — muncul hanya bila ada masalah. */
function StatusBackend({ hidup }: { hidup: boolean | null }) {
  if (hidup !== false) return null;
  return (
    <View style={s.peringatan}>
      <MaterialCommunityIcons name="wifi-off" size={18} color={colors.danger} />
      <Text style={s.peringatanTeks}>
        Server tidak terjangkau. Pastikan backend berjalan dan HP berada di Wi-Fi
        yang sama dengan laptop.
      </Text>
    </View>
  );
}

/** Tiga tips memotret — menaikkan kualitas masukan, bukan sekadar hiasan. */
function PanduanSingkat() {
  const muncul = useRef(new Animated.Value(0)).current;
  useEffect(() => {
    Animated.timing(muncul, {
      toValue: 1,
      duration: 420,
      delay: 120,
      useNativeDriver: true,
    }).start();
  }, [muncul]);

  const tips = [
    { icon: 'white-balance-sunny' as const, teks: 'Cahaya cukup, hindari bayangan' },
    { icon: 'image-filter-center-focus' as const, teks: 'Fokus pada satu helai daun' },
    { icon: 'eye-outline' as const, teks: 'Bercak terlihat jelas dan tajam' },
  ];

  return (
    <Animated.View
      style={{
        opacity: muncul,
        transform: [
          { translateY: muncul.interpolate({ inputRange: [0, 1], outputRange: [12, 0] }) },
        ],
      }}
    >
      <Text style={s.judulPanduan}>Tips agar hasil akurat</Text>
      {tips.map((t) => (
        <View key={t.teks} style={s.barisTips}>
          <MaterialCommunityIcons name={t.icon} size={16} color={colors.primary} />
          <Text style={s.teksTips}>{t.teks}</Text>
        </View>
      ))}
    </Animated.View>
  );
}

const s = StyleSheet.create({
  layar: { flex: 1, backgroundColor: colors.background },
  isi: { padding: spacing.lg, paddingBottom: spacing.xxl, gap: spacing.md },

  tombolRiwayat: {
    width: 40,
    height: 40,
    borderRadius: radius.pill,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(255,255,255,0.18)',
  },

  peringatan: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: spacing.sm,
    backgroundColor: colors.dangerSoft,
    borderRadius: radius.md,
    padding: spacing.md,
  },
  peringatanTeks: { ...font.caption, color: colors.danger, flex: 1, lineHeight: 17 },

  kartuGambar: { padding: spacing.sm, overflow: 'hidden' },
  pratinjau: { width: '100%', height: 280, borderRadius: radius.md },
  tombolHapusGambar: {
    position: 'absolute',
    top: spacing.sm,
    right: spacing.sm,
    width: 32,
    height: 32,
    borderRadius: radius.pill,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(0,0,0,0.55)',
  },
  placeholder: {
    height: 280,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: spacing.xl,
    backgroundColor: colors.surfaceAlt,
    borderRadius: radius.md,
    gap: spacing.sm,
  },
  placeholderJudul: { ...font.subtitle, color: colors.text },
  placeholderPesan: {
    ...font.caption,
    color: colors.textMuted,
    textAlign: 'center',
    lineHeight: 18,
  },

  barisTombol: { flexDirection: 'row', gap: spacing.md },

  judulPanduan: {
    ...font.label,
    color: colors.textMuted,
    marginTop: spacing.md,
    marginBottom: spacing.sm,
  },
  barisTips: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.sm,
    backgroundColor: colors.surface,
    borderRadius: radius.sm,
    paddingVertical: spacing.sm + 2,
    paddingHorizontal: spacing.md,
    marginBottom: spacing.sm,
    ...shadow.soft,
  },
  teksTips: { ...font.caption, color: colors.text },
});
