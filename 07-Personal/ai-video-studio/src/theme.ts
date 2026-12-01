export const theme = {
  colors: {
    bg: '#FFFBF2',
    bgSurface: '#FFFFFF',
    bgSubtle: '#FEF3C7',
    bgDarkTerminal: '#0F172A',
    ink: '#0F172A',
    border: '#0F172A',
    borderSoft: '#CBD5E1',
    borderStrong: '#0F172A',
    textPrimary: '#0F172A',
    textSecondary: '#334155',
    textMuted: '#64748B',
    primary: '#2563EB',
    primarySoft: '#DBEAFE',
    primaryBorder: '#3B82F6',
    danger: '#E11D48',
    dangerSoft: '#FFE4E6',
    dangerBorder: '#FB7185',
    success: '#059669',
    successSoft: '#D1FAE5',
    successBorder: '#34D399',
    warning: '#EA580C',
    warningSoft: '#FFEDD5',
    warningBorder: '#FB923C',
    popYellow: '#FACC15',
    popYellowSoft: '#FEF9C3',
    popPurple: '#7C3AED',
    popPurpleSoft: '#EDE9FE',
  },
  fonts: {
    sans: '"PingFang TC", "Noto Sans TC", "SF Pro Display", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    mono: '"JetBrains Mono", "SF Mono", Menlo, Monaco, Consolas, monospace',
  },
  shadows: {
    card: '7px 7px 0px #0F172A',
    cardSm: '4px 4px 0px #0F172A',
    floating: '10px 10px 0px #0F172A',
  },
  radius: {
    md: 16,
    lg: 22,
    xl: 28,
    pill: 999,
  },
  chapterPalettes: {
    news: {
      gradient: 'linear-gradient(135deg, #E0E7FF 0%, #FEF3C7 52%, #FFE4E6 100%)',
      blob1: 'rgba(99, 102, 241, 0.22)',
      blob2: 'rgba(244, 63, 94, 0.18)',
      blob3: 'rgba(250, 204, 21, 0.28)',
      accent: '#E11D48',
    },
    anatomy: {
      gradient: 'linear-gradient(135deg, #FFEDD5 0%, #FEF9C3 50%, #DBEAFE 100%)',
      blob1: 'rgba(249, 115, 22, 0.22)',
      blob2: 'rgba(59, 130, 246, 0.18)',
      blob3: 'rgba(250, 204, 21, 0.30)',
      accent: '#EA580C',
    },
    handson: {
      gradient: 'linear-gradient(135deg, #D1FAE5 0%, #E0F2FE 55%, #FEF9C3 100%)',
      blob1: 'rgba(16, 185, 129, 0.22)',
      blob2: 'rgba(14, 165, 233, 0.20)',
      blob3: 'rgba(250, 204, 21, 0.24)',
      accent: '#059669',
    },
    ops: {
      gradient: 'linear-gradient(135deg, #EDE9FE 0%, #FEF3C7 55%, #D1FAE5 100%)',
      blob1: 'rgba(124, 58, 237, 0.20)',
      blob2: 'rgba(16, 185, 129, 0.20)',
      blob3: 'rgba(250, 204, 21, 0.28)',
      accent: '#7C3AED',
    },
  },
} as const;

export type AccentKey = 'primary' | 'danger' | 'success' | 'warning';

export const accentMap: Record<
  AccentKey,
  { main: string; soft: string; border: string }
> = {
  primary: {
    main: theme.colors.primary,
    soft: theme.colors.primarySoft,
    border: theme.colors.primaryBorder,
  },
  danger: {
    main: theme.colors.danger,
    soft: theme.colors.dangerSoft,
    border: theme.colors.dangerBorder,
  },
  success: {
    main: theme.colors.success,
    soft: theme.colors.successSoft,
    border: theme.colors.successBorder,
  },
  warning: {
    main: theme.colors.warning,
    soft: theme.colors.warningSoft,
    border: theme.colors.warningBorder,
  },
};
