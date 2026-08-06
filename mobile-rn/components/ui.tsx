/**
 * Komponen tampilan yang dipakai ulang lintas layar. Dikumpulkan dalam satu
 * berkas karena masing-masing kecil — memecahnya menjadi tujuh berkas hanya
 * menambah navigasi tanpa menambah kejelasan.
 */
import { MaterialCommunityIcons } from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import type { ReactNode } from 'react';
import {
  ActivityIndicator,
  Pressable,
  StyleSheet,
  Text,
  View,
  type StyleProp,
  type ViewStyle,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { colors, font, radius, shadow, spacing } from '../constants/theme';

type IconName = React.ComponentProps<typeof MaterialCommunityIcons>['name'];

/** Wadah putih bersudut lengkung dengan bayangan lembut. */
export function Card({
  children,
  style,
}: {
  children: ReactNode;
  style?: StyleProp<ViewStyle>;
}) {
  return <View style={[s.card, style]}>{children}</View>;
}

/** Kepala layar bergradien — pengganti AppBar polos. */
export function GradientHeader({
  title,
  subtitle,
  gradient = [colors.primaryLight, colors.primaryDark],
  right,
  onBack,
}: {
  title: string;
  subtitle?: string;
  gradient?: readonly [string, string];
  right?: ReactNode;
  onBack?: () => void;
}) {
  // Tinggi status bar berbeda antar perangkat (notch/punch-hole), jadi jarak
  // atas diambil dari inset sistem, bukan angka tetap.
  const inset = useSafeAreaInsets();
  return (
    <LinearGradient
      colors={gradient}
      start={{ x: 0, y: 0 }}
      end={{ x: 1, y: 1 }}
      style={[s.header, { paddingTop: inset.top + spacing.lg }]}
    >
      <View style={s.headerRow}>
        {onBack && (
          <Pressable onPress={onBack} hitSlop={12} style={s.headerBack}>
            <MaterialCommunityIcons name="arrow-left" size={22} color={colors.textOnDark} />
          </Pressable>
        )}
        <View style={s.flex}>
          <Text style={s.headerTitle} numberOfLines={1}>
            {title}
          </Text>
          {subtitle && (
            <Text style={s.headerSubtitle} numberOfLines={2}>
              {subtitle}
            </Text>
          )}
        </View>
        {right}
      </View>
    </LinearGradient>
  );
}

export function PrimaryButton({
  label,
  icon,
  onPress,
  loading,
  disabled,
}: {
  label: string;
  icon?: IconName;
  onPress: () => void;
  loading?: boolean;
  disabled?: boolean;
}) {
  const mati = disabled || loading;
  return (
    <Pressable
      onPress={onPress}
      disabled={mati}
      style={({ pressed }) => [
        s.primaryBtn,
        mati && s.btnDisabled,
        pressed && !mati && s.btnPressed,
      ]}
    >
      {loading ? (
        <ActivityIndicator color={colors.textOnDark} size="small" />
      ) : (
        icon && <MaterialCommunityIcons name={icon} size={20} color={colors.textOnDark} />
      )}
      <Text style={s.primaryBtnText}>{label}</Text>
    </Pressable>
  );
}

export function SecondaryButton({
  label,
  icon,
  onPress,
  disabled,
}: {
  label: string;
  icon?: IconName;
  onPress: () => void;
  disabled?: boolean;
}) {
  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      style={({ pressed }) => [
        s.secondaryBtn,
        disabled && s.btnDisabled,
        pressed && !disabled && s.btnPressed,
      ]}
    >
      {icon && <MaterialCommunityIcons name={icon} size={20} color={colors.primary} />}
      <Text style={s.secondaryBtnText}>{label}</Text>
    </Pressable>
  );
}

/** Satu baris informasi penyakit: ikon, label, isi. */
export function InfoRow({
  icon,
  label,
  value,
  last,
}: {
  icon: IconName;
  label: string;
  value?: string;
  last?: boolean;
}) {
  // '—' dipakai backend untuk kelas sehat; jangan tampilkan baris kosong.
  if (!value || value === '—') return null;
  return (
    <View style={[s.infoRow, !last && s.infoRowGap]}>
      <View style={s.infoIcon}>
        <MaterialCommunityIcons name={icon} size={17} color={colors.primary} />
      </View>
      <View style={s.flex}>
        <Text style={s.infoLabel}>{label}</Text>
        <Text style={s.infoValue}>{value}</Text>
      </View>
    </View>
  );
}

export function EmptyState({
  icon,
  title,
  message,
}: {
  icon: IconName;
  title: string;
  message: string;
}) {
  return (
    <View style={s.empty}>
      <View style={s.emptyIcon}>
        <MaterialCommunityIcons name={icon} size={40} color={colors.primaryLight} />
      </View>
      <Text style={s.emptyTitle}>{title}</Text>
      <Text style={s.emptyMessage}>{message}</Text>
    </View>
  );
}

/** Label kecil berwarna, dipakai untuk kelas penyakit dan status. */
export function Chip({
  label,
  color,
  background,
  icon,
}: {
  label: string;
  color: string;
  background: string;
  icon?: IconName;
}) {
  return (
    <View style={[s.chip, { backgroundColor: background }]}>
      {icon && <MaterialCommunityIcons name={icon} size={13} color={color} />}
      <Text style={[s.chipText, { color }]} numberOfLines={1}>
        {label}
      </Text>
    </View>
  );
}

const s = StyleSheet.create({
  flex: { flex: 1 },

  card: {
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    padding: spacing.lg,
    ...shadow.soft,
  },

  header: {
    paddingBottom: spacing.xl,
    paddingHorizontal: spacing.lg,
    borderBottomLeftRadius: radius.xl,
    borderBottomRightRadius: radius.xl,
  },
  headerRow: { flexDirection: 'row', alignItems: 'center', gap: spacing.md },
  headerBack: {
    width: 34,
    height: 34,
    borderRadius: radius.pill,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(255,255,255,0.18)',
  },
  headerTitle: { ...font.display, color: colors.textOnDark },
  headerSubtitle: {
    ...font.caption,
    color: colors.textOnDark,
    opacity: 0.85,
    marginTop: 2,
  },

  primaryBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: spacing.sm,
    backgroundColor: colors.primary,
    paddingVertical: spacing.lg,
    borderRadius: radius.md,
    ...shadow.soft,
  },
  primaryBtnText: { ...font.subtitle, color: colors.textOnDark },
  secondaryBtn: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: spacing.sm,
    backgroundColor: colors.surface,
    borderWidth: 1.5,
    borderColor: colors.border,
    paddingVertical: spacing.md + 2,
    borderRadius: radius.md,
  },
  secondaryBtnText: { ...font.label, color: colors.primary },
  btnDisabled: { opacity: 0.45 },
  btnPressed: { opacity: 0.75, transform: [{ scale: 0.985 }] },

  infoRow: { flexDirection: 'row', gap: spacing.md },
  infoRowGap: { marginBottom: spacing.lg },
  infoIcon: {
    width: 32,
    height: 32,
    borderRadius: radius.sm,
    backgroundColor: colors.surfaceAlt,
    alignItems: 'center',
    justifyContent: 'center',
  },
  infoLabel: { ...font.label, color: colors.textMuted, marginBottom: 2 },
  infoValue: { ...font.body, color: colors.text, lineHeight: 21 },

  empty: { alignItems: 'center', paddingVertical: spacing.xxl * 2, paddingHorizontal: spacing.xl },
  emptyIcon: {
    width: 84,
    height: 84,
    borderRadius: radius.pill,
    backgroundColor: colors.surfaceAlt,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: spacing.lg,
  },
  emptyTitle: { ...font.subtitle, color: colors.text, marginBottom: spacing.xs },
  emptyMessage: { ...font.body, color: colors.textMuted, textAlign: 'center', lineHeight: 21 },

  chip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    paddingHorizontal: spacing.md,
    paddingVertical: 5,
    borderRadius: radius.pill,
    alignSelf: 'flex-start',
  },
  chipText: { ...font.caption, fontWeight: '700' },
});
