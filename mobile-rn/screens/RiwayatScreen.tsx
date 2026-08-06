import { MaterialCommunityIcons } from '@expo/vector-icons';
import { useFocusEffect } from '@react-navigation/native';
import type { NativeStackScreenProps } from '@react-navigation/native-stack';
import { useCallback, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  FlatList,
  Image,
  Pressable,
  StyleSheet,
  Text,
  View,
} from 'react-native';

import type { RootStackParamList } from '../App';
import { Card, Chip, EmptyState, GradientHeader } from '../components/ui';
import { DISEASE_ORDER, styleFor } from '../constants/diseaseStyle';
import { colors, font, radius, shadow, spacing } from '../constants/theme';
import { deleteScan, getAllScans, getStats } from '../lib/history';
import { formatWaktu, type ScanRecord } from '../lib/types';

type Props = NativeStackScreenProps<RootStackParamList, 'Riwayat'>;

export default function RiwayatScreen({ navigation }: Props) {
  const [data, setData] = useState<ScanRecord[]>([]);
  const [statistik, setStatistik] = useState<Record<string, number>>({});
  const [memuat, setMemuat] = useState(true);

  // useFocusEffect, bukan useEffect: daftar harus segar kembali setelah
  // pengguna menambah pemindaian baru lalu menekan tombol kembali.
  useFocusEffect(
    useCallback(() => {
      let aktif = true;
      (async () => {
        const [rekaman, stat] = await Promise.all([getAllScans(), getStats()]);
        if (!aktif) return;
        setData(rekaman);
        setStatistik(stat);
        setMemuat(false);
      })();
      return () => {
        aktif = false;
      };
    }, []),
  );

  function konfirmasiHapus(record: ScanRecord) {
    Alert.alert('Hapus riwayat ini?', 'Foto dan hasil deteksinya akan dihapus permanen.', [
      { text: 'Batal', style: 'cancel' },
      {
        text: 'Hapus',
        style: 'destructive',
        onPress: async () => {
          if (record.id == null) return;
          await deleteScan(record.id);
          setData((lama) => lama.filter((r) => r.id !== record.id));
          setStatistik(await getStats());
        },
      },
    ]);
  }

  return (
    <View style={s.layar}>
      <GradientHeader
        title="Riwayat Pemantauan"
        subtitle={`${data.length} pemindaian tersimpan di perangkat ini`}
        onBack={() => navigation.goBack()}
      />

      {memuat ? (
        <ActivityIndicator style={s.pemuat} color={colors.primary} />
      ) : (
        <FlatList
          data={data}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={s.isi}
          showsVerticalScrollIndicator={false}
          ListHeaderComponent={data.length > 0 ? <Ringkasan statistik={statistik} /> : null}
          ListEmptyComponent={
            <EmptyState
              icon="clipboard-text-clock-outline"
              title="Belum ada riwayat"
              message="Setiap hasil deteksi tersimpan otomatis di sini, sehingga perkembangan kondisi tanaman dapat dipantau dari waktu ke waktu."
            />
          }
          renderItem={({ item }) => (
            <KartuRiwayat
              record={item}
              onBuka={() => navigation.navigate('Hasil', { record: item })}
              onHapus={() => konfirmasiHapus(item)}
            />
          )}
        />
      )}
    </View>
  );
}

/**
 * Ringkasan jumlah pemindaian per kelas. Inilah sisi "pemantauan" pada judul
 * penelitian: bukan sekadar daftar, melainkan sebaran temuan di lahan.
 */
function Ringkasan({ statistik }: { statistik: Record<string, number> }) {
  const total = Object.values(statistik).reduce((a, b) => a + b, 0);
  if (total === 0) return null;

  const terbanyak = DISEASE_ORDER.filter((k) => (statistik[k] ?? 0) > 0).sort(
    (a, b) => (statistik[b] ?? 0) - (statistik[a] ?? 0),
  );

  return (
    <Card style={s.kartuRingkasan}>
      <Text style={s.judulRingkasan}>Sebaran Temuan</Text>
      {terbanyak.map((kelas) => {
        const jumlah = statistik[kelas] ?? 0;
        const gaya = styleFor(kelas);
        const persen = Math.round((jumlah / total) * 100);
        return (
          <View key={kelas} style={s.barisStat}>
            <MaterialCommunityIcons name={gaya.icon} size={16} color={gaya.color} />
            <Text style={s.namaStat} numberOfLines={1}>
              {gaya.short}
            </Text>
            <View style={s.jalurBar}>
              <View
                style={[s.isiBar, { width: `${persen}%`, backgroundColor: gaya.color }]}
              />
            </View>
            <Text style={s.angkaStat}>{jumlah}</Text>
          </View>
        );
      })}
    </Card>
  );
}

function KartuRiwayat({
  record,
  onBuka,
  onHapus,
}: {
  record: ScanRecord;
  onBuka: () => void;
  onHapus: () => void;
}) {
  const gaya = styleFor(record.label);
  return (
    <Pressable
      onPress={onBuka}
      style={({ pressed }) => [s.kartuRiwayat, pressed && s.kartuDitekan]}
    >
      <Image source={{ uri: record.imagePath }} style={s.thumbnail} resizeMode="cover" />
      <View style={s.flex}>
        <Chip label={record.label} color={gaya.color} background={gaya.soft} icon={gaya.icon} />
        <Text style={s.waktu}>{formatWaktu(record.createdAt)}</Text>
      </View>
      <Pressable onPress={onHapus} hitSlop={10} style={s.tombolHapus}>
        <MaterialCommunityIcons name="trash-can-outline" size={19} color={colors.textMuted} />
      </Pressable>
    </Pressable>
  );
}

const s = StyleSheet.create({
  layar: { flex: 1, backgroundColor: colors.background },
  flex: { flex: 1 },
  isi: { padding: spacing.lg, paddingBottom: spacing.xxl, gap: spacing.md },
  pemuat: { marginTop: spacing.xxl },

  kartuRingkasan: { gap: spacing.md },
  judulRingkasan: { ...font.subtitle, color: colors.text },
  barisStat: { flexDirection: 'row', alignItems: 'center', gap: spacing.sm },
  namaStat: { ...font.caption, color: colors.text, width: 96 },
  jalurBar: {
    flex: 1,
    height: 7,
    borderRadius: radius.pill,
    backgroundColor: colors.surfaceAlt,
    overflow: 'hidden',
  },
  isiBar: { height: '100%', borderRadius: radius.pill },
  angkaStat: { ...font.label, color: colors.textMuted, width: 22, textAlign: 'right' },

  kartuRiwayat: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.md,
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    padding: spacing.md,
    ...shadow.soft,
  },
  kartuDitekan: { opacity: 0.7 },
  thumbnail: { width: 56, height: 56, borderRadius: radius.md },
  waktu: { ...font.caption, color: colors.textMuted, marginTop: spacing.xs },
  tombolHapus: {
    width: 34,
    height: 34,
    borderRadius: radius.pill,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: colors.surfaceAlt,
  },
});
