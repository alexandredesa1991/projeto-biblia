import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { BookOpen, Download, Moon, Search, Sun, BookMarked } from 'lucide-react';
import type { ReadingTheme } from '../types/book';

interface TopNavProps {
  readCount: number;
  totalCount: number;
  theme: ReadingTheme;
  onSetTheme: (theme: ReadingTheme) => void;
  onOpenSearch: () => void;
  focusMode: boolean;
}

export const TopNav: React.FC<TopNavProps> = ({
  readCount,
  totalCount,
  theme,
  onSetTheme,
  onOpenSearch,
  focusMode,
}) => {
  const location = useLocation();
  const isHome = location.pathname === '/';

  if (focusMode) return null;

  return (
    <header
      className="sticky top-0 z-40 border-b backdrop-blur-md transition-colors"
      style={{
        backgroundColor: 'var(--nav-bg)',
        borderColor: 'var(--border-hairline)',
      }}
    >
      <div className="mx-auto flex h-15 max-w-6xl items-center justify-between gap-3 px-4 sm:px-6">
        {/* Brand */}
        <Link
          to="/"
          id="nav-brand-link"
          className="group flex min-w-0 items-center gap-2.5 text-left no-underline"
        >
          <span
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border overflow-hidden"
            style={{
              borderColor: 'var(--border-gold)',
              backgroundColor: 'var(--bg-cream)',
            }}
          >
            <img
              src="/icons/favicon.png"
              alt="Guia Panorâmico"
              className="h-full w-full object-cover"
            />
          </span>
          <div className="min-w-0">
            <div
              className="font-display truncate text-base font-bold leading-tight sm:text-lg"
              style={{ color: 'var(--ink-primary)' }}
            >
              Guia Panorâmico das Escrituras
            </div>
            <div
              className="hidden text-[11px] font-medium tracking-wider uppercase sm:block"
              style={{ color: 'var(--accent-gold)' }}
            >
              66 Livros · Alexandre de Sá
            </div>
          </div>
        </Link>

        {/* Actions */}
        <div className="flex items-center gap-1.5 sm:gap-2">
          {/* Search Trigger */}
          <button
            type="button"
            id="nav-search-btn"
            onClick={onOpenSearch}
            className="flex items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-medium transition hover:opacity-90 cursor-pointer"
            style={{
              backgroundColor: 'var(--bg-surface)',
              borderColor: 'var(--border-hairline)',
              color: 'var(--ink-secondary)',
            }}
            aria-label="Buscar livros, temas ou versículos"
          >
            <Search className="h-3.5 w-3.5" />
            <span className="hidden md:inline">Buscar livro, tema ou versículo…</span>
            <span className="hidden rounded border px-1.5 py-0.5 text-[10px] font-semibold lg:inline" style={{ borderColor: 'var(--border-hairline)', color: 'var(--ink-muted)' }}>
              Ctrl K
            </span>
          </button>

          {/* Progress pill */}
          {!isHome && (
            <Link
              to="/"
              className="hidden items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-medium no-underline transition hover:opacity-90 sm:flex"
              style={{
                backgroundColor: 'var(--bg-surface)',
                borderColor: 'var(--border-hairline)',
                color: 'var(--ink-secondary)',
              }}
              title="Ver todos os livros e progresso"
            >
              <BookMarked className="h-3.5 w-3.5" style={{ color: 'var(--accent-gold)' }} />
              <span>
                {readCount}/{totalCount}
              </span>
            </Link>
          )}

          {/* Theme switcher */}
          <div
            className="flex items-center rounded-full border p-0.5"
            style={{
              backgroundColor: 'var(--bg-subtle)',
              borderColor: 'var(--border-hairline)',
            }}
            role="group"
            aria-label="Tema de leitura"
          >
            {(
              [
                { id: 'sepia', label: 'Papel', icon: BookOpen },
                { id: 'light', label: 'Claro', icon: Sun },
                { id: 'dark', label: 'Escuro', icon: Moon },
              ] as const
            ).map(({ id, label, icon: Icon }) => {
              const active = theme === id;
              return (
                <button
                  key={id}
                  type="button"
                  id={`theme-btn-${id}`}
                  onClick={() => onSetTheme(id)}
                  title={`Tema ${label}`}
                  className="flex items-center gap-1 rounded-full px-2 py-1 text-[11px] font-medium transition cursor-pointer"
                  style={{
                    backgroundColor: active ? 'var(--bg-elevated)' : 'transparent',
                    color: active ? 'var(--ink-primary)' : 'var(--ink-muted)',
                    boxShadow: active ? '0 1px 3px rgba(0,0,0,0.08)' : 'none',
                  }}
                >
                  <Icon className="h-3.5 w-3.5" />
                  <span className="hidden xl:inline">{label}</span>
                </button>
              );
            })}
          </div>

          {/* PDF Download */}
          <a
            href="/Guia_Panoramico_das_Escrituras_Editorial.pdf"
            download="Guia_Panoramico_das_Escrituras_Editorial.pdf"
            id="nav-pdf-download"
            className="hidden items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-semibold text-white no-underline transition hover:opacity-90 sm:flex"
            style={{ backgroundColor: '#9a6b2f' }}
            title="Baixar PDF Editorial completo (205 páginas)"
          >
            <Download className="h-3.5 w-3.5" />
            <span className="hidden md:inline">PDF</span>
          </a>
        </div>
      </div>
    </header>
  );
};
