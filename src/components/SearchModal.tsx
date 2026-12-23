import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, BookOpen, Search, X } from 'lucide-react';
import type { Chapter, ReadingTheme } from '../types/book';
import { searchBook } from '../lib/search';
import { getGroupTheme } from '../lib/themes';

interface SearchModalProps {
  open: boolean;
  onClose: () => void;
  chapters: Chapter[];
  theme: ReadingTheme;
}

const SUGGESTIONS = ['Gênesis', 'Salmo 23', '2 Timóteo', 'Graça', 'Davi', 'Apocalipse', 'Sermão do Monte', 'Aliança'];

export const SearchModal: React.FC<SearchModalProps> = ({ open, onClose, chapters, theme }) => {
  const [query, setQuery] = useState('');
  const [activeIdx, setActiveIdx] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  const results = useMemo(() => searchBook(chapters, query), [chapters, query]);

  useEffect(() => {
    if (open) {
      setActiveIdx(0);
      const t = setTimeout(() => inputRef.current?.focus(), 40);
      return () => clearTimeout(t);
    } else {
      setQuery('');
    }
  }, [open]);

  useEffect(() => {
    setActiveIdx(0);
  }, [query]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      } else if (e.key === 'ArrowDown' && results.length > 0) {
        e.preventDefault();
        setActiveIdx((i) => (i + 1) % results.length);
      } else if (e.key === 'ArrowUp' && results.length > 0) {
        e.preventDefault();
        setActiveIdx((i) => (i - 1 + results.length) % results.length);
      } else if (e.key === 'Enter' && results[activeIdx]) {
        e.preventDefault();
        navigate(`/livro/${results[activeIdx].chapter.slug}`);
        onClose();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, results, activeIdx, navigate, onClose]);

  if (!open) return null;

  const badgeLabel = (type: string) => {
    if (type === 'livro') return 'Livro';
    if (type === 'tema') return 'Tema / Autor';
    if (type === 'versiculo') return 'Versículo-Chave';
    return 'Trecho';
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center bg-black/50 p-4 pt-[10vh] backdrop-blur-xs"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Busca no Guia Panorâmico"
    >
      <div
        className="w-full max-w-2xl overflow-hidden rounded-2xl border shadow-2xl"
        style={{
          backgroundColor: 'var(--bg-surface)',
          borderColor: 'var(--border-hairline)',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Input bar */}
        <div
          className="flex items-center gap-3 border-b px-4 py-3.5"
          style={{ borderColor: 'var(--border-hairline)' }}
        >
          <Search className="h-5 w-5 shrink-0" style={{ color: 'var(--accent-gold)' }} />
          <input
            ref={inputRef}
            id="search-modal-input"
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Busque por livro, personagem, tema, versículo (ex.: Romanos 8:1, Moisés, graça)…"
            className="w-full bg-transparent text-sm outline-none sm:text-base"
            style={{ color: 'var(--ink-primary)' }}
          />
          {query && (
            <button
              type="button"
              onClick={() => setQuery('')}
              className="rounded-full p-1 text-xs transition hover:opacity-80 cursor-pointer"
              style={{ color: 'var(--ink-muted)' }}
              aria-label="Limpar busca"
            >
              <X className="h-4 w-4" />
            </button>
          )}
          <button
            type="button"
            onClick={onClose}
            className="rounded-md border px-2 py-0.5 text-[11px] font-medium cursor-pointer"
            style={{ borderColor: 'var(--border-hairline)', color: 'var(--ink-muted)' }}
          >
            Esc
          </button>
        </div>

        {/* Body */}
        <div className="max-h-[60vh] overflow-y-auto p-3">
          {query.trim().length < 2 ? (
            <div className="p-3">
              <div
                className="mb-2.5 text-[11px] font-semibold tracking-wider uppercase"
                style={{ color: 'var(--ink-muted)' }}
              >
                Sugestões rápidas
              </div>
              <div className="flex flex-wrap gap-2">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => setQuery(s)}
                    className="rounded-full border px-3 py-1.5 text-xs font-medium transition hover:opacity-90 cursor-pointer"
                    style={{
                      backgroundColor: 'var(--bg-subtle)',
                      borderColor: 'var(--border-hairline)',
                      color: 'var(--ink-secondary)',
                    }}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : results.length === 0 ? (
            <div className="py-10 text-center">
              <BookOpen className="mx-auto mb-2 h-8 w-8 opacity-40" style={{ color: 'var(--ink-muted)' }} />
              <p className="text-sm font-medium" style={{ color: 'var(--ink-secondary)' }}>
                Nenhum resultado encontrado para “{query}”.
              </p>
              <p className="mt-1 text-xs" style={{ color: 'var(--ink-muted)' }}>
                Tente buscar por nome de livro, personagem bíblico ou tema central.
              </p>
            </div>
          ) : (
            <ul className="space-y-1">
              {results.map((hit, idx) => {
                const gTheme = getGroupTheme(hit.chapter.group);
                const accent = theme === 'dark' ? gTheme.accentDark : gTheme.accent;
                const active = idx === activeIdx;
                return (
                  <li key={hit.chapter.id}>
                    <button
                      type="button"
                      onClick={() => {
                        navigate(`/livro/${hit.chapter.slug}`);
                        onClose();
                      }}
                      onMouseEnter={() => setActiveIdx(idx)}
                      className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition cursor-pointer"
                      style={{
                        backgroundColor: active ? 'var(--bg-subtle)' : 'transparent',
                      }}
                    >
                      <img
                        src={`/images/${hit.chapter.image}`}
                        alt={hit.chapter.title}
                        className="h-11 w-11 shrink-0 rounded-full border object-cover"
                        style={{ borderColor: gTheme.soft, backgroundColor: '#FAF3E1' }}
                      />
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span
                            className="text-[10px] font-bold tracking-wider uppercase"
                            style={{ color: accent }}
                          >
                            {hit.chapter.label}
                          </span>
                          <span
                            className="font-display text-base font-bold"
                            style={{ color: 'var(--ink-primary)' }}
                          >
                            {hit.chapter.title}
                          </span>
                          <span
                            className="rounded-full px-2 py-0.5 text-[10px] font-medium"
                            style={{
                              backgroundColor: 'var(--bg-page)',
                              color: 'var(--ink-muted)',
                            }}
                          >
                            {badgeLabel(hit.matchType)}
                          </span>
                        </div>
                        <p
                          className="mt-0.5 line-clamp-2 text-xs leading-relaxed"
                          style={{ color: 'var(--ink-secondary)' }}
                        >
                          {hit.snippet}
                        </p>
                      </div>
                      <ArrowRight
                        className="h-4 w-4 shrink-0 opacity-60"
                        style={{ color: accent }}
                      />
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
};
