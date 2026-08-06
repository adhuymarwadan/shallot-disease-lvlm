import { MaterialCommunityIcons } from '@expo/vector-icons';
import type { NativeStackScreenProps } from '@react-navigation/native-stack';
import { useEffect, useRef, useState } from 'react';
import { Animated, Image, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import type { RootStackParamList } from '../App';
import { Card, Chip, GradientHeader, InfoRow } from '../components/ui';
import { isDisease, styleFor } from '../constants/diseaseStyle';
import { colors, font, radius, shadow, spacing } from '../constants/theme';
import { formatWaktu } from '../lib/types';

type Props = NativeStackScreenProps<RootStackParamList, 'Hasil'>;

export default function HasilScreen({ route, navigation }: Props) {
  const { record } = route.params;
  const gaya = styleFor(record.label);
  const info = record.info;
  const adaInfo = Boolean(info.patogen || info.penyebab || info.gejala || info.penanganan);

  // Animasi masuk lembut supaya hasil tidak muncul mendadak.
  const muncul = useRef(new Animated.Value(0)).current;
  useEffect(() => {
    Animated.timing(muncul, { toValue: 1, duration: 380, useNativeDriver: true }).start();
  }, [muncul]);

  return (
    <View style={s.layar}>
      <GradientHeader
        title="Hasil Deteksi"
        subtitle={formatWaktu(record.createdAt)}
        gradient={gaya.gradient}
        onBack={() => navigation.goBack()}
      />

      <ScrollView contentContainerStyle={s.isi} showsVerticalScrollIndicator={false}>
        <Animated.View
          style={{
            opacity: muncul,
            transform: [
              { translateY: muncul.interpolate({ inputRange: [0, 1], outputRange: [16, 0] }) },
            ],
            gap: spacing.md,
          }}
        >
          <Image source={{ uri: record.imagePath }} style={s.foto} resizeMode="cover" />

          <Card style={[s.kartuHero, { backgroundColor: gaya.soft }]}>
            <View style={[s.ikonHero, { backgroundColor: gaya.color }]}>
              <MaterialCommunityIcons name={gaya.icon} size={30} color="#FFFFFF" />
            </View>
            <View style={s.flex}>
              <Text style={[s.labelHero, { color: gaya.color }]}>{record.label}</Text>
              <View style={s.barisChip}>
                <Chip
                  label={isDisease(record.label) ? 'Terindikasi penyakit' : 'Kondisi sehat'}
                  color={gaya.color}
                  background="rgba(255,255,255,0.7)"
                  icon={isDisease(record.label) ? 'alert-circle-outline' : 'check-circle-outline'}
                />
                {record.confidence && (
                  <Chip
                    label={`Keyakinan ${record.confidence}`}
                    color={colors.textMuted}
                    background="rgba(255,255,255,0.7)"
                  />
                )}
              </View>
            </View>
          </Card>

          {adaInfo && (
            <Card>
              <Text style={s.judulKartu}>Informasi Penyakit</Text>
              <InfoRow icon="virus-outline" label="Patogen" value={info.patogen} />
              <InfoRow icon="weather-pouring" label="Penyebab" value={info.penyebab} />
              <InfoRow icon="magnify-scan" label="Gejala" value={info.gejala} />
              <InfoRow icon="medical-bag" label="Penanganan" value={info.penanganan} last />
            </Card>
          )}

          <View style={s.disclaimer}>
            <MaterialCommunityIcons name="information-outline" size={15} color={colors.textMuted} />
            <Text style={s.disclaimerTeks}>
              Hasil bersifat bantuan diagnosis, bukan keputusan akhir. Verifikasi
              dengan penyuluh atau sumber agronomi resmi sebelum menerapkan
              penanganan, terutama penggunaan fungisida.
            </Text>
          </View>

          <OutputMentah raw={record.raw} />
        </Animated.View>
      </ScrollView>
    </View>
  );
}

/** Output mentah model — bukti untuk lampiran skripsi, disembunyikan secara default. */
function OutputMentah({ raw }: { raw: string }) {
  const [terbuka, setTerbuka] = useState(false);
  return (
    <Card style={s.kartuMentah}>
      <Pressable onPress={() => setTerbuka((v) => !v)} style={s.barisMentah}>
        <MaterialCommunityIcons name="code-braces" size={18} color={colors.textMuted} />
        <Text style={s.judulMentah}>Output mentah model</Text>
        <MaterialCommunityIcons
          name={terbuka ? 'chevron-up' : 'chevron-down'}
          size={20}
          color={colors.textMuted}
        />
      </Pressable>
      {terbuka && <Text style={s.teksMentah}>{raw}</Text>}
    </Card>
  );
}

const s = StyleSheet.create({
  layar: { flex: 1, backgroundColor: colors.background },
  flex: { flex: 1 },
  isi: { padding: spacing.lg, paddingBottom: spacing.xxl },

  foto: { width: '100%', height: 230, borderRadius: radius.lg, ...shadow.soft },

  kartuHero: { flexDirection: 'row', alignItems: 'center', gap: spacing.lg },
  ikonHero: {
    width: 56,
    height: 56,
    borderRadius: radius.pill,
    alignItems: 'center',
    justifyContent: 'center',
  },
  labelHero: { ...font.title, marginBottom: spacing.sm },
  barisChip: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.sm },

  judulKartu: { ...font.subtitle, color: colors.text, marginBottom: spacing.lg },

  disclaimer: {
    flexDirection: 'row',
    gap: spacing.sm,
    backgroundColor: colors.accentSoft,
    borderRadius: radius.md,
    padding: spacing.md,
  },
  disclaimerTeks: { ...font.caption, color: colors.textMuted, flex: 1, lineHeight: 17 },

  kartuMentah: { paddingVertical: spacing.md },
  barisMentah: { flexDirection: 'row', alignItems: 'center', gap: spacing.sm },
  judulMentah: { ...font.label, color: colors.textMuted, flex: 1 },
  teksMentah: {
    ...font.caption,
    color: colors.text,
    marginTop: spacing.md,
    lineHeight: 19,
    fontFamily: 'monospace',
  },
});
