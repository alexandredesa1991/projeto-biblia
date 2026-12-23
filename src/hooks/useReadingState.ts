import { useCallback, useEffect, useState } from 'react';
import type { FontSizeScale, ReadingTheme } from '../types/book';

export interface LastReadRecord {
  slug: string;
  title: string;
  label: string;
  group: string;
  image: string;
  scrollPct: number;
  updatedAt: number;
}

interface PersistedState {
  readSlugs: string[];
  lastRead: LastReadRecord | null;
  theme: ReadingTheme;
  fontSize: FontSizeScale;
}

const STORAGE_KEY = 'guia_escrituras_state_v1';

const DEFAULT_STATE: PersistedState = {
  readSlugs: [],
  lastRead: null,
  theme: 'sepia',
  fontSize: 'md',
};

function loadState(): PersistedState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return DEFAULT_STATE;
    const parsed = JSON.parse(raw) as Partial<PersistedState>;
    return {
      readSlugs: Array.isArray(parsed.readSlugs) ? parsed.readSlugs : [],
      lastRead: parsed.lastRead ?? null,
      theme: parsed.theme === 'light' || parsed.theme === 'dark' || parsed.theme === 'sepia' ? parsed.theme : 'sepia',
      fontSize:
        parsed.fontSize === 'sm' || parsed.fontSize === 'md' || parsed.fontSize === 'lg' || parsed.fontSize === 'xl'
          ? parsed.fontSize
          : 'md',
    };
  } catch {
    return DEFAULT_STATE;
  }
}

export function useReadingState() {
  const [state, setState] = useState<PersistedState>(() => loadState());
  const [focusMode, setFocusMode] = useState(false);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      // Ignore storage quota errors in restricted browsing modes
    }
  }, [state]);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', state.theme);
    const metaTheme = document.querySelector('meta[name="theme-color"]');
    if (metaTheme) {
      metaTheme.setAttribute(
        'content',
        state.theme === 'dark' ? '#141311' : state.theme === 'light' ? '#FFFFFF' : '#FAF3E1'
      );
    }
  }, [state.theme]);

  const toggleRead = useCallback((slug: string) => {
    setState((prev) => {
      const exists = prev.readSlugs.includes(slug);
      return {
        ...prev,
        readSlugs: exists ? prev.readSlugs.filter((s) => s !== slug) : [...prev.readSlugs, slug],
      };
    });
  }, []);

  const markAsRead = useCallback((slug: string) => {
    setState((prev) => {
      if (prev.readSlugs.includes(slug)) return prev;
      return { ...prev, readSlugs: [...prev.readSlugs, slug] };
    });
  }, []);

  const setLastRead = useCallback((record: Omit<LastReadRecord, 'updatedAt'>) => {
    setState((prev) => ({
      ...prev,
      lastRead: { ...record, updatedAt: Date.now() },
    }));
  }, []);

  const setTheme = useCallback((theme: ReadingTheme) => {
    setState((prev) => ({ ...prev, theme }));
  }, []);

  const cycleTheme = useCallback(() => {
    setState((prev) => ({
      ...prev,
      theme: prev.theme === 'sepia' ? 'light' : prev.theme === 'light' ? 'dark' : 'sepia',
    }));
  }, []);

  const setFontSize = useCallback((fontSize: FontSizeScale) => {
    setState((prev) => ({ ...prev, fontSize }));
  }, []);

  return {
    readSlugs: state.readSlugs,
    lastRead: state.lastRead,
    theme: state.theme,
    fontSize: state.fontSize,
    focusMode,
    setFocusMode,
    toggleRead,
    markAsRead,
    setLastRead,
    setTheme,
    cycleTheme,
    setFontSize,
  };
}
