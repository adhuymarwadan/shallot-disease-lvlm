/**
 * Ikon, warna, dan gradien per kelas penyakit. Port dari disease_style.dart
 * versi Flutter supaya bahasa visualnya tetap sama antar implementasi.
 *
 * Label harus sama persis dengan VALID_CLASSES di src/utils/parser.py — nilai
 * inilah yang dikirim backend pada field `label`.
 */
import type { ComponentProps } from 'react';
import type { MaterialCommunityIcons } from '@expo/vector-icons';

type IconName = ComponentProps<typeof MaterialCommunityIcons>['name'];

export type DiseaseStyle = {
  icon: IconName;
  color: string;
  /** Dipakai sebagai latar hero pada layar hasil. */
  gradient: readonly [string, string];
  /** Latar lembut untuk chip/badge. */
  soft: string;
  /** Nama pendek untuk ringkasan statistik yang sempit. */
  short: string;
};

const STYLES: Record<string, DiseaseStyle> = {
  'Purple Blotch': {
    icon: 'blur',
    color: '#8E24AA',
    gradient: ['#9C3AB8', '#6A1B87'],
    soft: '#F5EAF8',
    short: 'Purple Blotch',
  },
  'Botrytis Leaf Blight': {
    icon: 'grain',
    color: '#6D4C41',
    gradient: ['#8A6355', '#523830'],
    soft: '#F2EDEB',
    short: 'Botrytis',
  },
  'Downy Mildew': {
    icon: 'weather-fog',
    color: '#5E35B1',
    gradient: ['#7048C4', '#452680'],
    soft: '#EEEAF8',
    short: 'Downy Mildew',
  },
  Rust: {
    icon: 'fire',
    color: '#E64A19',
    gradient: ['#F26430', '#B8350F'],
    soft: '#FDEDE7',
    short: 'Rust',
  },
  'Healthy Leaf': {
    icon: 'leaf',
    color: '#2E7D32',
    gradient: ['#3C9A42', '#1F5C23'],
    soft: '#E9F4EA',
    short: 'Sehat',
  },
};

const UNKNOWN: DiseaseStyle = {
  icon: 'help-circle-outline',
  color: '#6B7280',
  gradient: ['#7C8794', '#4B5563'],
  soft: '#EFF1F3',
  short: 'Tidak dikenali',
};

/** Urutan tetap untuk ringkasan statistik agar tidak berubah-ubah tiap render. */
export const DISEASE_ORDER = [
  'Purple Blotch',
  'Botrytis Leaf Blight',
  'Downy Mildew',
  'Rust',
  'Healthy Leaf',
] as const;

export function styleFor(label: string): DiseaseStyle {
  return STYLES[label] ?? UNKNOWN;
}

/** Kelas selain 'Healthy Leaf' dianggap temuan penyakit. */
export function isDisease(label: string): boolean {
  return label !== 'Healthy Leaf' && label in STYLES;
}
