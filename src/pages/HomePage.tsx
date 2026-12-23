import React, { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Clock,
  Download,
  Sparkles,
} from 'lucide-react';
import type { BookData, Chapter, ReadingTheme } from '../types/book';
import type { LastReadRecord } from '../hooks/useReadingState';
import { getGroupTheme } from '../lib/themes';

interface HomePageProps {
  book: BookData;
  readSlugs: string[];
  lastRead: LastReadRecord | null;
  theme: ReadingTheme;
  onToggleRead: (slug: string) => void;
}

type TestamentFilter = 'ALL' | 'AT' | 'INTERLUDIO' | 'NT';
type StatusFilter = 'ALL' | 'UNREAD' | 'READ';

export const HomePage: React.FC<HomePageProps> = ({
  book,
  readSlugs,
  lastRead,
  theme,
  onToggleRead,
}) => {
  const [testamentFilter, setTestamentFilter] = useState<TestamentFilter>('ALL');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('ALL');
  const [showMethod, setShowMethod] = useState(false);

  const readSet = useMemo(() => new Set(readSlugs), [readSlugs]);

  // Count canonical books read (chapter 64 covers 3 books: 2 João, 3 João, Judas; Interlude is bonus)
  const readCanonicalCount = useMemo(() => {
    let count = 0;
    for (const ch of book.chapters) {
      if (!readSet.has(ch.slug) || ch.is_interlude) continue;
      count += ch.seq === 64 ? 3 : 1;
    }
    return count;
  }, [book.chapters, readSet]);

  const progressPct = Math.round((readCanonicalCount / 66) * 100);

  // Daily rotating spotlight chapter based on day of year
  const dailyChapter: Chapter = useMemo(() => {
    const now = new Date();
    const dayOfYear = Math.floor(
      (now.getTime() - new Date(now.getFullYear(), 0, 0).getTime()) / 86400000
    );
    return book.chapters[dayOfYear % book.chapters.length];
  }, [book.chapters]);

  const chaptersByGroup = useMemo(() => {
    const map = new Map<string, Chapter[]>();
    for (const ch of book.chapters) {
      if (testamentFilter !== 'ALL' && ch.testament !== testamentFilter) continue;
      if (statusFilter === 'READ' && !readSet.has(ch.slug)) continue;
      if (statusFilter === 'UNREAD' && readSet.has(ch.slug)) continue;
      const list = map.get(ch.group) ?? [];
      list.push(ch);
      map.set(ch.group, list);
    }
    return map;
  }, [book.chapters, testamentFilter, statusFilter, readSet]);

  const totalByGroup = useMemo(() => {
    const map = new Map<string, { total: number; read: number }>();
    for (const ch of book.chapters) {
      const cur = map.get(ch.group) ?? { total: 0, read: 0 };
      cur.total += 1;
      if (readSet.has(ch.slug)) cur.read += 1;
      map.set(ch.group, cur);
    }
    return map;
  }, [book.chapters, readSet]);

  const visibleParts = book.parts.filter((p) => (chaptersByGroup.get(p.group)?.length ?? 0) > 0);
  const dailyTheme = getGroupTheme(dailyChapter.group);
  const dailyAccent = theme === 'dark' ? dailyTheme.accentDark : dailyTheme.accent;

  return (
    <main className="mx-auto max-w-6xl px-4 pb-20 pt-6 sm:px-6 sm:pt-10">
      {/* ===== EDITORIAL COVER HERO ===== */}
      <section
        className="relative overflow-hidden rounded-3xl border p-6 sm:p-10"
        style={{
          backgroundColor: 'var(--bg-cream)',
          borderColor: 'var(--border-gold)',
          boxShadow: 'var(--shadow-card)',
        }}
      >
        <div
          className="pointer-events-none absolute inset-3 rounded-2xl border opacity-60"
          style={{ borderColor: 'var(--border-gold)' }}
        />

        <div className="relative z-10 grid items-center gap-8 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <div
              className="text-[11px] font-bold tracking-[0.22em] uppercase"
              style={{ color: 'var(--accent-gold)' }}
            >
              Edição Editorial Completa · 66 Livros + Interlúdio
            </div>
            <h1
              className="font-display mt-3 text-4xl font-bold leading-[1.08] tracking-tight sm:text-5xl"
              style={{ color: 'var(--ink-primary)' }}
            >
              Guia Panorâmico das Escrituras
            </h1>
            <p
              className="font-editorial mt-3 text-lg italic leading-relaxed sm:text-xl"
              style={{ color: 'var(--ink-secondary)' }}
            >
              Síntese estruturada e ilustrada de toda a Bíblia — de Gênesis a Apocalipse — unindo
              contexto histórico, narrativa passo a passo e aplicação prática para hoje.
            </p>

            {/* Primary CTAs */}
            <div className="mt-6 flex flex-wrap items-center gap-3">
              <Link
                to={lastRead ? `/livro/${lastRead.slug}` : '/livro/genesis'}
                id="hero-primary-cta"
                className="inline-flex items-center gap-2 rounded-full px-6 py-3 text-sm font-semibold text-white no-underline shadow-sm transition hover:opacity-92"
                style={{ backgroundColor: '#9a6b2f' }}
              >
                <BookOpen className="h-4 w-4" />
                {lastRead ? `Continuar: ${lastRead.title}` : 'Começar por Gênesis'}
                <ArrowRight className="h-4 w-4" />
              </Link>

              <a
                href="/Guia_Panoramico_das_Escrituras_Editorial.pdf"
                download="Guia_Panoramico_das_Escrituras_Editorial.pdf"
                id="hero-pdf-download"
                className="inline-flex items-center gap-2 rounded-full border px-5 py-3 text-sm font-semibold no-underline transition hover:opacity-90"
                style={{
                  backgroundColor: 'var(--bg-surface)',
                  borderColor: 'var(--border-gold)',
                  color: 'var(--ink-primary)',
                }}
              >
                <Download className="h-4 w-4" style={{ color: 'var(--accent-gold)' }} />
                Baixar PDF Editorial (205 págs.)
              </a>
            </div>

            {/* Journey progress bar */}
            <div
              className="mt-7 rounded-2xl border p-4"
              style={{
                backgroundColor: 'var(--bg-surface)',
                borderColor: 'var(--border-hairline)',
              }}
            >
              <div className="flex items-center justify-between text-xs font-semibold">
                <span style={{ color: 'var(--ink-secondary)' }}>Sua jornada pelas Escrituras</span>
                <span style={{ color: 'var(--accent-gold)' }}>
                  {readCanonicalCount} de 66 livros ({progressPct}%)
                </span>
              </div>
              <div
                className="mt-2 h-2 w-full overflow-hidden rounded-full"
                style={{ backgroundColor: 'var(--bg-subtle)' }}
              >
                <div
                  className="h-full rounded-full transition-all duration-500"
                  style={{
                    width: `${progressPct}%`,
                    backgroundColor: '#9a6b2f',
                  }}
                />
              </div>
            </div>
          </div>

          {/* Cover Illustration */}
          <div className="flex flex-col items-center lg:col-span-5">
            <div
              className="overflow-hidden rounded-2xl border p-2 shadow-md"
              style={{
                backgroundColor: '#FAF3E1',
                borderColor: 'var(--border-gold)',
              }}
            >
              <img
                src="/images/image1.jpg"
                alt="Ilustração de capa — Guia Panorâmico das Escrituras"
                className="h-auto w-full max-w-sm rounded-xl object-cover"
              />
            </div>
            <div className="mt-3 text-center">
              <span
                className="text-[10px] font-semibold tracking-[0.2em] uppercase"
                style={{ color: 'var(--accent-gold)' }}
              >
                Desenvolvido por
              </span>
              <div
                className="font-display text-lg font-bold"
                style={{ color: 'var(--ink-primary)' }}
              >
                {book.author}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ===== DISCOVERY STRIP: CONTINUE READING + DAILY SPOTLIGHT ===== */}
      <section className="mt-6 grid gap-4 md:grid-cols-2">
        {/* Card 1: Continue Reading OR Method */}
        {lastRead ? (
          <Link
            to={`/livro/${lastRead.slug}`}
            className="editorial-card flex items-center gap-4 rounded-2xl p-4 no-underline"
          >
            <img
              src={`/images/${lastRead.image}`}
              alt={lastRead.title}
              className="h-16 w-16 shrink-0 rounded-full border-2 object-cover"
              style={{ borderColor: 'var(--border-gold)', backgroundColor: '#FAF3E1' }}
            />
            <div className="min-w-0 flex-1">
              <div
                className="text-[10px] font-bold tracking-widest uppercase"
                style={{ color: 'var(--accent-gold)' }}
              >
                Continuar de onde parei
              </div>
              <div
                className="font-display truncate text-xl font-bold"
                style={{ color: 'var(--ink-primary)' }}
              >
                {lastRead.title}
              </div>
              <div className="mt-1 flex items-center gap-2 text-xs" style={{ color: 'var(--ink-muted)' }}>
                <span>{lastRead.label}</span>
                <span>·</span>
                <span>{Math.max(5, Math.min(100, Math.round(lastRead.scrollPct)))}% lido</span>
              </div>
            </div>
            <ArrowRight className="h-5 w-5 shrink-0" style={{ color: 'var(--accent-gold)' }} />
          </Link>
        ) : (
          <Link
            to="/livro/ponte-do-antigo-para-o-novo-testamento"
            className="editorial-card flex items-center gap-4 rounded-2xl p-4 no-underline"
          >
            <img
              src="/images/image41.jpg"
              alt="Ponte do Antigo para o Novo Testamento"
              className="h-16 w-16 shrink-0 rounded-full border-2 object-cover"
              style={{ borderColor: '#A7F3D0', backgroundColor: '#FAF3E1' }}
            />
            <div className="min-w-0 flex-1">
              <div
                className="text-[10px] font-bold tracking-widest uppercase"
                style={{ color: theme === 'dark' ? '#34D399' : '#047857' }}
              >
                Destaque Especial · Interlúdio
              </div>
              <div
                className="font-display truncate text-xl font-bold"
                style={{ color: 'var(--ink-primary)' }}
              >
                Ponte entre os Testamentos
              </div>
              <div className="mt-0.5 text-xs" style={{ color: 'var(--ink-muted)' }}>
                O que aconteceu nos 400 anos de silêncio entre Malaquias e Mateus
              </div>
            </div>
            <ArrowRight className="h-5 w-5 shrink-0" style={{ color: '#047857' }} />
          </Link>
        )}

        {/* Card 2: Daily Reading Suggestion */}
        <Link
          to={`/livro/${dailyChapter.slug}`}
          className="editorial-card flex items-center gap-4 rounded-2xl p-4 no-underline"
        >
          <img
            src={`/images/${dailyChapter.image}`}
            alt={dailyChapter.title}
            className="h-16 w-16 shrink-0 rounded-full border-2 object-cover"
            style={{ borderColor: dailyTheme.soft, backgroundColor: '#FAF3E1' }}
          />
          <div className="min-w-0 flex-1">
            <div
              className="flex items-center gap-1.5 text-[10px] font-bold tracking-widest uppercase"
              style={{ color: dailyAccent }}
            >
              <Sparkles className="h-3 w-3" />
              Leitura sugerida de hoje · {dailyChapter.label}
            </div>
            <div
              className="font-display truncate text-xl font-bold"
              style={{ color: 'var(--ink-primary)' }}
            >
              {dailyChapter.title}
            </div>
            <div className="mt-0.5 truncate text-xs italic" style={{ color: 'var(--ink-secondary)' }}>
              {dailyChapter.meta.theme} · ~{dailyChapter.meta.reading_min} min
            </div>
          </div>
          <ArrowRight className="h-5 w-5 shrink-0" style={{ color: dailyAccent }} />
        </Link>
      </section>

      {/* Collapsible 5-step method banner */}
      <div className="mt-4">
        <button
          type="button"
          onClick={() => setShowMethod((v) => !v)}
          className="flex w-full items-center justify-between rounded-xl border px-4 py-2.5 text-left text-xs font-semibold transition hover:opacity-90 cursor-pointer"
          style={{
            backgroundColor: 'var(--bg-surface)',
            borderColor: 'var(--border-hairline)',
            color: 'var(--ink-secondary)',
          }}
        >
          <span>Como funciona este guia? O método editorial em 5 etapas por livro</span>
          {showMethod ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
        </button>

        {showMethod && (
          <div
            className="mt-2 grid gap-2.5 rounded-2xl border p-4 sm:grid-cols-5"
            style={{
              backgroundColor: 'var(--bg-surface)',
              borderColor: 'var(--border-hairline)',
            }}
          >
            {[
              ['01', 'O Cenário', 'Autor, época, contexto histórico e propósito do livro.'],
              ['02', 'A Narrativa', 'Enredo dividido em Atos passo a passo com referências.'],
              ['03', 'Pausa', 'Explicação clara dos conceitos, símbolos e perguntas difíceis.'],
              ['04', 'Conexão', 'Encaixe na história bíblica e o Gancho para o próximo livro.'],
              ['05', 'Lição', 'Aplicação prática e contemporânea para viver hoje.'],
            ].map(([n, t, d]) => (
              <div key={n} className="rounded-xl p-2.5" style={{ backgroundColor: 'var(--bg-subtle)' }}>
                <div className="text-[11px] font-bold" style={{ color: 'var(--accent-gold)' }}>
                  {n} · {t}
                </div>
                <p className="mt-1 text-xs leading-relaxed" style={{ color: 'var(--ink-secondary)' }}>
                  {d}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* ===== FILTER & QUICK-JUMP BAR ===== */}
      <section className="mt-10">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          {/* Testament filter */}
          <div className="flex flex-wrap items-center gap-1.5" role="tablist" aria-label="Filtrar por Testamento">
            {(
              [
                { id: 'ALL', label: 'Toda a Bíblia (66)' },
                { id: 'AT', label: 'Antigo Testamento (39)' },
                { id: 'INTERLUDIO', label: 'Interlúdio' },
                { id: 'NT', label: 'Novo Testamento (27)' },
              ] as const
            ).map((tab) => {
              const active = testamentFilter === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setTestamentFilter(tab.id)}
                  className="rounded-full border px-3.5 py-1.5 text-xs font-semibold transition cursor-pointer"
                  style={{
                    backgroundColor: active ? '#1f242d' : 'var(--bg-surface)',
                    borderColor: active ? '#1f242d' : 'var(--border-hairline)',
                    color: active ? '#FFFFFF' : 'var(--ink-secondary)',
                  }}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>

          {/* Read status filter */}
          <div className="flex items-center gap-1.5">
            {(
              [
                { id: 'ALL', label: 'Todos' },
                { id: 'UNREAD', label: 'Faltam ler' },
                { id: 'READ', label: 'Lidos' },
              ] as const
            ).map((st) => {
              const active = statusFilter === st.id;
              return (
                <button
                  key={st.id}
                  type="button"
                  onClick={() => setStatusFilter(st.id)}
                  className="rounded-full border px-3 py-1 text-xs font-medium transition cursor-pointer"
                  style={{
                    backgroundColor: active ? 'var(--accent-gold-soft)' : 'transparent',
                    borderColor: active ? 'var(--border-gold)' : 'var(--border-hairline)',
                    color: active ? 'var(--ink-primary)' : 'var(--ink-muted)',
                  }}
                >
                  {st.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* 7 Part jump pills */}
        {testamentFilter === 'ALL' && statusFilter === 'ALL' && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {book.parts.map((part) => {
              const gTheme = getGroupTheme(part.group);
              const accent = theme === 'dark' ? gTheme.accentDark : gTheme.accent;
              return (
                <a
                  key={part.id}
                  href={`#${part.id}`}
                  className="rounded-lg border px-2.5 py-1 text-[11px] font-semibold no-underline transition hover:opacity-85"
                  style={{
                    backgroundColor: theme === 'dark' ? 'var(--bg-surface)' : gTheme.bg,
                    borderColor: theme === 'dark' ? 'var(--border-hairline)' : gTheme.soft,
                    color: accent,
                  }}
                >
                  {part.roman} · {part.title}
                </a>
              );
            })}
          </div>
        )}
      </section>

      {/* ===== 7 PANORAMIC PART SECTIONS ===== */}
      <div className="mt-8 space-y-12">
        {visibleParts.length === 0 ? (
          <div
            className="rounded-2xl border py-14 text-center"
            style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-hairline)' }}
          >
            <CheckCircle2 className="mx-auto mb-2 h-8 w-8" style={{ color: 'var(--accent-gold)' }} />
            <p className="font-display text-xl font-bold" style={{ color: 'var(--ink-primary)' }}>
              Nenhum livro corresponde a este filtro.
            </p>
            <button
              type="button"
              onClick={() => {
                setTestamentFilter('ALL');
                setStatusFilter('ALL');
              }}
              className="mt-3 rounded-full border px-4 py-1.5 text-xs font-semibold cursor-pointer"
              style={{ borderColor: 'var(--border-gold)', color: 'var(--accent-gold)' }}
            >
              Mostrar todos os 66 livros
            </button>
          </div>
        ) : (
          visibleParts.map((part) => {
            const chs = chaptersByGroup.get(part.group) ?? [];
            const gTheme = getGroupTheme(part.group);
            const accent = theme === 'dark' ? gTheme.accentDark : gTheme.accent;
            const stats = totalByGroup.get(part.group) ?? { total: chs.length, read: 0 };

            return (
              <section key={part.id} id={part.id} className="scroll-mt-20">
                {/* Part Opener Header (faithful to PDF Part Openers) */}
                <div
                  className="tinted-part-header mb-5 rounded-2xl border p-5 sm:p-6"
                  style={{
                    backgroundColor: gTheme.bg,
                    borderColor: gTheme.soft,
                    borderLeft: `4px solid ${accent}`,
                  }}
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <div
                        className="text-[11px] font-bold tracking-[0.18em] uppercase"
                        style={{ color: accent }}
                      >
                        {part.testament} · {part.roman} · {part.range}
                      </div>
                      <h2
                        className="font-display mt-1 text-2xl font-bold sm:text-3xl"
                        style={{ color: 'var(--ink-primary)' }}
                      >
                        {part.title}
                      </h2>
                      <p
                        className="font-editorial text-sm italic sm:text-base"
                        style={{ color: 'var(--ink-secondary)' }}
                      >
                        {part.subtitle}
                      </p>
                    </div>
                    <span
                      className="rounded-full border px-3 py-1 text-xs font-semibold"
                      style={{
                        backgroundColor: 'var(--bg-surface)',
                        borderColor: 'var(--border-hairline)',
                        color: accent,
                      }}
                    >
                      {stats.read}/{stats.total} concluídos
                    </span>
                  </div>
                  <p
                    className="mt-3 max-w-4xl text-sm leading-relaxed"
                    style={{ color: 'var(--ink-secondary)' }}
                  >
                    {part.description}
                  </p>
                </div>

                {/* Illustrated Book Cards Grid */}
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {chs.map((ch) => {
                    const isRead = readSet.has(ch.slug);
                    return (
                      <div
                        key={ch.id}
                        className="editorial-card group relative flex flex-col justify-between rounded-2xl p-4"
                      >
                        <Link
                          to={`/livro/${ch.slug}`}
                          id={`card-${ch.slug}`}
                          className="flex flex-1 flex-col no-underline"
                        >
                          <div className="flex items-start gap-3.5">
                            {/* Circular medallion emblem */}
                            <div
                              className="h-16 w-16 shrink-0 overflow-hidden rounded-full border-2 shadow-xs transition-transform duration-200 group-hover:scale-105"
                              style={{
                                borderColor: theme === 'dark' ? 'var(--border-gold)' : gTheme.soft,
                                backgroundColor: '#FAF3E1',
                              }}
                            >
                              <img
                                src={`/images/${ch.image}`}
                                alt={ch.title}
                                loading="lazy"
                                className="h-full w-full object-cover"
                              />
                            </div>

                            <div className="min-w-0 flex-1 pr-7">
                              <div
                                className="text-[10px] font-bold tracking-wider uppercase"
                                style={{ color: accent }}
                              >
                                {ch.label}
                              </div>
                              <h3
                                className="font-display mt-0.5 text-xl font-bold leading-snug"
                                style={{ color: 'var(--ink-primary)' }}
                              >
                                {ch.title}
                              </h3>
                              <p
                                className="font-editorial mt-0.5 line-clamp-2 text-sm italic leading-snug"
                                style={{ color: 'var(--ink-secondary)' }}
                              >
                                {ch.meta.theme}
                              </p>
                            </div>
                          </div>

                          <div
                            className="mt-3.5 flex items-center justify-between border-t pt-2.5 text-[11px]"
                            style={{
                              borderColor: 'var(--border-hairline)',
                              color: 'var(--ink-muted)',
                            }}
                          >
                            <span className="truncate pr-2">{ch.meta.author}</span>
                            <span className="flex shrink-0 items-center gap-1 font-medium">
                              <Clock className="h-3 w-3" />~{ch.meta.reading_min} min
                            </span>
                          </div>
                        </Link>

                        {/* Quick check button */}
                        <button
                          type="button"
                          onClick={() => onToggleRead(ch.slug)}
                          title={isRead ? 'Desmarcar como lido' : 'Marcar como lido'}
                          aria-label={isRead ? `Desmarcar ${ch.title} como lido` : `Marcar ${ch.title} como lido`}
                          className="absolute right-3.5 top-3.5 flex h-7 w-7 items-center justify-center rounded-full border transition cursor-pointer"
                          style={{
                            backgroundColor: isRead ? accent : 'var(--bg-page)',
                            borderColor: isRead ? accent : 'var(--border-hairline)',
                            color: isRead ? '#FFFFFF' : 'var(--ink-muted)',
                          }}
                        >
                          <Check className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    );
                  })}
                </div>
              </section>
            );
          })
        )}
      </div>

      {/* Editorial Footer */}
      <footer
        className="mt-16 border-t pt-8 text-center text-xs"
        style={{ borderColor: 'var(--border-hairline)', color: 'var(--ink-muted)' }}
      >
        <div className="font-display text-lg font-bold" style={{ color: 'var(--ink-primary)' }}>
          Guia Panorâmico das Escrituras
        </div>
        <p className="mt-1">
          Desenvolvido por <strong>{book.author}</strong> · 66 livros canônicos + Interlúdio · 66 ilustrações originais.
        </p>
      </footer>
    </main>
  );
};
