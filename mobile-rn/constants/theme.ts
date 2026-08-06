/**
 * Sistem desain bertema pertanian. Satu-satunya sumber warna, jarak, dan
 * tipografi — layar tidak boleh menulis nilai warna/ukuran sendiri supaya
 * tampilannya konsisten.
 */

export const colors = {
  // Hijau daun sebagai warna utama, dipilih agar sejalan dengan objek penelitian
  primary: '#1B7A3E',
  primaryDark: '#14602F',
  primaryLight: '#2E9D57',

  // Aksen kuning panen — kontras hangat terhadap hijau
  accent: '#E8A33D',
  accentSoft: '#FDF3E0',

  background: '#F6F9F4',
  surface: '#FFFFFF',
  surfaceAlt: '#EDF3EA',

  text: '#17251A',
  textMuted: '#5D6E5C',
  textOnDark: '#F3F8F1',

  border: '#DCE6D7',
  danger: '#C43D3D',
  dangerSoft: '#FBEAEA',
} as const;

export const spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 24,
  xxl: 32,
} as const;

export const radius = {
  sm: 8,
  md: 12,
  lg: 18,
  xl: 26,
  pill: 999,
} as const;

export const font = {
  display: { fontSize: 26, fontWeight: '700' },
  title: { fontSize: 20, fontWeight: '700' },
  subtitle: { fontSize: 16, fontWeight: '600' },
  body: { fontSize: 15, fontWeight: '400' },
  label: { fontSize: 13, fontWeight: '600' },
  caption: { fontSize: 12, fontWeight: '400' },
} as const;

/**
 * Bayangan lintas platform: iOS memakai shadow*, Android memakai elevation.
 * Keduanya diisi sekaligus supaya komponen tidak perlu bercabang.
 */
export const shadow = {
  soft: {
    shadowColor: '#1B3A22',
    shadowOpacity: 0.07,
    shadowRadius: 12,
    shadowOffset: { width: 0, height: 4 },
    elevation: 2,
  },
  lifted: {
    shadowColor: '#1B3A22',
    shadowOpacity: 0.14,
    shadowRadius: 20,
    shadowOffset: { width: 0, height: 8 },
    elevation: 6,
  },
} as const;
