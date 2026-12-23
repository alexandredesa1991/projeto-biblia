export interface GroupTheme {
  bg: string;
  accent: string;
  accentDark: string;
  soft: string;
  border: string;
}

export const GROUP_THEMES: Record<string, GroupTheme> = {
  PENTATEUCO: {
    bg: '#FFFBEB',
    accent: '#B45309',
    accentDark: '#F59E0B',
    soft: '#FDE68A',
    border: '#F59E0B',
  },
  HISTÓRICOS: {
    bg: '#F0FDFA',
    accent: '#0F766E',
    accentDark: '#2DD4BF',
    soft: '#99F6E4',
    border: '#14B8A6',
  },
  'POÉTICOS E SABEDORIA': {
    bg: '#F5F3FF',
    accent: '#6D28D9',
    accentDark: '#C4B5FD',
    soft: '#DDD6FE',
    border: '#8B5CF6',
  },
  'PROFETAS MAIORES': {
    bg: '#FFF1F2',
    accent: '#BE123C',
    accentDark: '#FB7185',
    soft: '#FECDD3',
    border: '#F43F5E',
  },
  'PROFETAS MENORES': {
    bg: '#F0F9FF',
    accent: '#0369A1',
    accentDark: '#38BDF8',
    soft: '#BAE6FD',
    border: '#0EA5E9',
  },
  'PONTE, EVANGELHOS E ATOS': {
    bg: '#ECFDF5',
    accent: '#047857',
    accentDark: '#34D399',
    soft: '#A7F3D0',
    border: '#10B981',
  },
  'CARTAS E APOCALIPSE': {
    bg: '#EEF2FF',
    accent: '#3730A3',
    accentDark: '#818CF8',
    soft: '#C7D2FE',
    border: '#6366F1',
  },
};

export function getGroupTheme(group: string): GroupTheme {
  return GROUP_THEMES[group] ?? GROUP_THEMES.PENTATEUCO;
}
