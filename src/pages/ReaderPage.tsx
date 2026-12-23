import React, { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Check,
  Maximize2,
  Minimize2,
  Moon,
  Share2,
  Sun,
  Type,
} from 'lucide-react';
import type { BookData, ContentBlock, FontSizeScale, ReadingTheme } from '../types/book';
import type { LastReadRecord } from '../hooks/useReadingState';
import { getGroupTheme } from '../lib/themes';
import { renderInlineMarkdown, smartQuotes } from '../lib/text';
import { ShareCardModal, type ShareCardKind } from '../components/ShareCardModal';

interface ReaderPageProps {
  book: BookData;
  readSlugs: string[];
  theme: ReadingTheme;
  fontSize: FontSizeScale;
  focusMode: boolean;
  onToggleRead: (slug: string) => void;
  onMarkAsRead: (slug: string) => void;
  onSetLastRead: (record: Omit<LastReadRecord, 'updatedAt'>) => void;
  onSetTheme: (theme: ReadingTheme) => void;
  onSetFontSize: (size: FontSizeScale) => void;
  onSetFocusMode: (focus: boolean) => void;
}

interface ParsedSection {
  id: string;
  h2: string | null;
  items: ContentBlock[];
}

const FONT_SCALES: FontSizeScale[] = ['sm', 'md', 'lg', 'xl'];

export const ReaderPage: React.FC<ReaderPageProps> = ({
  book,
  readSlugs,
  theme,
  fontSize,
  focusMode,
  onToggleRead,
  onMarkAsRead,
  onSetLastRead,
  onSetTheme,
  onSetFontSize,
  onSetFocusMode,
}) => {
  const { slug } = useParams<{ slug: string }>();
  const navigate = useNavigate();

  const [scrollPct, setScrollPct] = useState(0);
  const [shareOpen, setShareOpen] = useState(false);
  const [shareKind, setShareKind] = useState<ShareCardKind>('verse');

  const chIndex = book.chapters.findIndex((c) => c.slug === slug);
  const chapter = chIndex >= 0 ? book.chapters[chIndex] : book.chapters[0];
  const prevChapter = chIndex > 0 ? book.chapters[chIndex - 1] : null;
  const nextChapter = chIndex >= 0 && chIndex < book.chapters.length - 1 ? book.chapters[chIndex + 1] : null;

  const isRead = readSlugs.includes(chapter.slug);
  const gTheme = getGroupTheme(chapter.group);
  const accent = theme === 'dark' ? gTheme.accentDark : gTheme.accent;

  // Sibling chapters in the same group for quick sidebar navigation
  const groupSiblings = useMemo(
    () => book.chapters.filter((c) => c.group === chapter.group),
    [book.chapters, chapter.group]
  );

  // Partition blocks into sections by heading2
  const sections: ParsedSection[] = useMemo(() => {
    const out: ParsedSection[] = [];
    let cur: ParsedSection = { id: 'intro', h2: null, items: [] };
    let secIdx = 0;
    for (const b of chapter.blocks) {
      if (b.type === 'heading2') {
        out.push(cur);
        secIdx += 1;
        cur = { id: `sec-${secIdx}`, h2: b.text, items: [] };
      } else {
        cur.items.push(b);
      }
    }
    out.push(cur);
    return out;
  }, [chapter.blocks]);

  // Update document title & scroll to top on chapter change
  useEffect(() => {
    document.title = `${chapter.title} — Guia Panorâmico das Escrituras`;
    window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior });
    setScrollPct(0);
    onSetLastRead({
      slug: chapter.slug,
      title: chapter.title,
      label: chapter.label,
      group: chapter.group,
      image: chapter.image,
      scrollPct: 5,
    });
  }, [chapter.slug, chapter.title, chapter.label, chapter.group, chapter.image, onSetLastRead]);

  // Track scroll progress
  useEffect(() => {
    let ticking = false;
    const onScroll = () => {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(() => {
        const docEl = document.documentElement;
        const max = docEl.scrollHeight - window.innerHeight;
        const pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 100;
        setScrollPct(pct);
        if (pct > 10) {
          onSetLastRead({
            slug: chapter.slug,
            title: chapter.title,
            label: chapter.label,
            group: chapter.group,
            image: chapter.image,
            scrollPct: pct,
          });
        }
        ticking = false;
      });
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, [chapter, onSetLastRead]);

  // Exit focus mode on unmount
  useEffect(() => {
    return () => onSetFocusMode(false);
  }, [onSetFocusMode]);

  const openShare = (kind: ShareCardKind) => {
    setShareKind(kind);
    setShareOpen(true);
  };

  const stepFont = (dir: -1 | 1) => {
    const idx = FONT_SCALES.indexOf(fontSize);
    const next = FONT_SCALES[Math.min(FONT_SCALES.length - 1, Math.max(0, idx + dir))];
    onSetFontSize(next);
  };

  const renderStandardStream = (items: ContentBlock[], isIntro = false) => {
    const nodes: React.ReactNode[] = [];
    let i = 0;
    let firstP = true;

    while (i < items.length) {
      const b = items[i];
      if (b.type === 'heading3') {
        nodes.push(
          <h3
            key={`h3-${i}`}
            className="font-editorial mt-7 mb-2.5 text-xl font-bold leading-snug"
            style={{ color: 'var(--ink-primary)' }}
          >
            {renderInlineMarkdown(b.text)}
          </h3>
        );
        i += 1;
      } else if (b.type === 'bullet') {
        const listItems: ContentBlock[] = [];
        const startIdx = i;
        while (i < items.length && items[i].type === 'bullet') {
          listItems.push(items[i]);
          i += 1;
        }
        nodes.push(
          <ul key={`ul-${startIdx}`} className="my-4 list-disc space-y-2 pl-6">
            {listItems.map((li, j) => (
              <li key={j} className="leading-relaxed">
                {renderInlineMarkdown(li.text)}
              </li>
            ))}
          </ul>
        );
      } else if (b.type === 'numbered') {
        const listItems: ContentBlock[] = [];
        const startIdx = i;
        while (i < items.length && items[i].type === 'numbered') {
          listItems.push(items[i]);
          i += 1;
        }
        nodes.push(
          <ol key={`ol-${startIdx}`} className="my-4 list-decimal space-y-2 pl-6">
            {listItems.map((li, j) => (
              <li key={j} className="leading-relaxed">
                {renderInlineMarkdown(li.text.replace(/^(\*\*)?\d+\.\s+/, '$1'))}
              </li>
            ))}
          </ol>
        );
      } else {
        const txt = b.text;
        if (txt.startsWith('**O Gancho:**') || txt.startsWith('**O gancho:**')) {
          const clean = txt.replace(/^\*\*O [Gg]ancho:\*\*\s*/, '');
          nodes.push(
            <aside
              key={`gancho-${i}`}
              className="my-6 border-y py-4"
              style={{ borderColor: theme === 'dark' ? 'var(--border-hairline)' : gTheme.soft }}
            >
              <div
                className="mb-1.5 flex items-center justify-between text-[11px] font-bold tracking-[0.14em] uppercase"
                style={{ color: accent }}
              >
                <span>→ O Gancho · Próximo Capítulo</span>
                {nextChapter && (
                  <Link
                    to={`/livro/${nextChapter.slug}`}
                    className="inline-flex items-center gap-1 text-[11px] font-bold no-underline hover:underline"
                    style={{ color: accent }}
                  >
                    Ir para {nextChapter.title}
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                )}
              </div>
              <p className="font-editorial italic leading-relaxed" style={{ color: 'var(--ink-secondary)' }}>
                {renderInlineMarkdown(clean)}
              </p>
            </aside>
          );
        } else if (isIntro && firstP) {
          const s = smartQuotes(txt);
          const firstChar = s.charAt(0);
          const rest = s.slice(1);
          const cls = txt.length >= 105 ? 'ed-dropcap' : 'ed-dropcap-inline';
          nodes.push(
            <p key={`p-${i}`} className="mb-4 clear-left">
              <span className={cls} style={{ color: accent }}>
                {firstChar}
              </span>
              {renderInlineMarkdown(rest)}
            </p>
          );
        } else {
          nodes.push(
            <p key={`p-${i}`} className="mb-4 clear-left">
              {renderInlineMarkdown(txt)}
            </p>
          );
        }
        firstP = false;
        i += 1;
      }
    }
    return nodes;
  };

  const renderStudyStream = (items: ContentBlock[]) => {
    const nodes: React.ReactNode[] = [];
    let numIdx = 0;
    let i = 0;
    while (i < items.length) {
      const b = items[i];
      if (b.type === 'numbered') {
        numIdx += 1;
        const clean = b.text.replace(/^(\*\*)?\d+\.\s+/, '$1');
        nodes.push(
          <div key={`st-${i}`} className="flex items-start gap-3">
            <span
              className="mt-1 flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-bold text-white"
              style={{ backgroundColor: gTheme.accent }}
            >
              {numIdx}
            </span>
            <div className="flex-1 leading-relaxed">{renderInlineMarkdown(clean)}</div>
          </div>
        );
        i += 1;
      } else if (b.type === 'bullet') {
        const listItems: ContentBlock[] = [];
        const startIdx = i;
        while (i < items.length && items[i].type === 'bullet') {
          listItems.push(items[i]);
          i += 1;
        }
        nodes.push(
          <ul key={`st-ul-${startIdx}`} className="my-2 list-disc space-y-1.5 pl-9">
            {listItems.map((li, j) => (
              <li key={j}>{renderInlineMarkdown(li.text)}</li>
            ))}
          </ul>
        );
      } else {
        const trimmed = b.text.trim();
        if (trimmed === '**O que isso significa?**' || trimmed === 'O que isso significa?') {
          nodes.push(
            <p key={`st-lead-${i}`} className="font-ui mb-3 text-sm font-bold" style={{ color: 'var(--ink-secondary)' }}>
              O que isso significa?
            </p>
          );
        } else {
          nodes.push(
            <p key={`st-p-${i}`} className="mb-2.5 leading-relaxed">
              {renderInlineMarkdown(trimmed)}
            </p>
          );
        }
        i += 1;
      }
    }
    return <div className="space-y-3.5">{nodes}</div>;
  };

  return (
    <div className="relative min-h-screen">
      {/* Top Scroll Progress Bar */}
      <div className="fixed left-0 top-0 z-50 h-1 w-full bg-transparent">
        <div
          className="h-full transition-[width] duration-100"
          style={{ width: `${scrollPct}%`, backgroundColor: accent }}
        />
      </div>

      {/* Floating Exit Focus Mode button */}
      {focusMode && (
        <button
          type="button"
          onClick={() => onSetFocusMode(false)}
          className="fixed bottom-5 right-5 z-50 flex items-center gap-2 rounded-full border px-4 py-2 text-xs font-semibold shadow-lg backdrop-blur-md transition hover:opacity-90 cursor-pointer"
          style={{
            backgroundColor: 'var(--bg-surface)',
            borderColor: 'var(--border-gold)',
            color: 'var(--ink-primary)',
          }}
        >
          <Minimize2 className="h-3.5 w-3.5" />
          Sair do Modo Foco
        </button>
      )}

      <div
        className={`mx-auto px-4 pb-24 pt-6 sm:px-6 ${
          focusMode ? 'max-w-3xl' : 'max-w-6xl lg:grid lg:grid-cols-12 lg:gap-10'
        }`}
      >
        {/* ===== DESKTOP SIDE OUTLINE ===== */}
        {!focusMode && (
          <aside className="hidden lg:col-span-3 lg:block">
            <div className="sticky top-22 space-y-6">
              <Link
                to="/"
                className="inline-flex items-center gap-1.5 text-xs font-semibold no-underline transition hover:opacity-80"
                style={{ color: 'var(--ink-secondary)' }}
              >
                <ArrowLeft className="h-3.5 w-3.5" />
                Voltar ao Sumário
              </Link>

              {/* Chapter Sections Outline */}
              <div>
                <div
                  className="mb-2 text-[10px] font-bold tracking-[0.16em] uppercase"
                  style={{ color: 'var(--ink-muted)' }}
                >
                  Neste capítulo
                </div>
                <nav className="space-y-1">
                  {sections
                    .filter((s) => s.h2)
                    .map((s) => (
                      <a
                        key={s.id}
                        href={`#${s.id}`}
                        className="block rounded-lg px-2.5 py-1.5 text-xs font-medium no-underline transition hover:opacity-90"
                        style={{ color: 'var(--ink-secondary)' }}
                      >
                        {s.h2}
                      </a>
                    ))}
                </nav>
              </div>

              {/* Same Group Books */}
              <div>
                <div
                  className="mb-2 text-[10px] font-bold tracking-[0.16em] uppercase"
                  style={{ color: accent }}
                >
                  {chapter.group}
                </div>
                <div className="max-h-[42vh] space-y-0.5 overflow-y-auto pr-1">
                  {groupSiblings.map((sib) => {
                    const active = sib.slug === chapter.slug;
                    const sibRead = readSlugs.includes(sib.slug);
                    return (
                      <Link
                        key={sib.id}
                        to={`/livro/${sib.slug}`}
                        className="flex items-center justify-between rounded-lg px-2.5 py-1.5 text-xs no-underline transition"
                        style={{
                          backgroundColor: active ? 'var(--bg-subtle)' : 'transparent',
                          color: active ? 'var(--ink-primary)' : 'var(--ink-secondary)',
                          fontWeight: active ? 700 : 500,
                        }}
                      >
                        <span className="truncate">
                          <span className="mr-1.5 opacity-60">{sib.toc_num}</span>
                          {sib.title}
                        </span>
                        {sibRead && <Check className="h-3 w-3 shrink-0" style={{ color: accent }} />}
                      </Link>
                    );
                  })}
                </div>
              </div>
            </div>
          </aside>
        )}

        {/* ===== MAIN EDITORIAL READER COLUMN ===== */}
        <article className={focusMode ? 'mx-auto w-full' : 'mx-auto w-full max-w-3xl lg:col-span-9'}>
          {/* Compact Reading Controls Bar */}
          <div className="mb-5 flex flex-wrap items-center justify-between gap-2">
            <Link
              to="/"
              className="inline-flex items-center gap-1.5 text-xs font-semibold no-underline lg:hidden"
              style={{ color: 'var(--ink-secondary)' }}
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Sumário
            </Link>

            <div className="ml-auto flex flex-wrap items-center gap-1.5">
              {/* Font size stepper */}
              <div
                className="flex items-center rounded-full border p-0.5"
                style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-hairline)' }}
              >
                <button
                  type="button"
                  onClick={() => stepFont(-1)}
                  disabled={fontSize === 'sm'}
                  className="rounded-full px-2 py-1 text-xs font-semibold disabled:opacity-35 cursor-pointer"
                  style={{ color: 'var(--ink-secondary)' }}
                  title="Diminuir fonte"
                >
                  A-
                </button>
                <Type className="mx-0.5 h-3 w-3 opacity-50" />
                <button
                  type="button"
                  onClick={() => stepFont(1)}
                  disabled={fontSize === 'xl'}
                  className="rounded-full px-2 py-1 text-xs font-semibold disabled:opacity-35 cursor-pointer"
                  style={{ color: 'var(--ink-secondary)' }}
                  title="Aumentar fonte"
                >
                  A+
                </button>
              </div>

              {/* Focus mode toggle */}
              {!focusMode ? (
                <button
                  type="button"
                  id="reader-focus-btn"
                  onClick={() => onSetFocusMode(true)}
                  className="flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-medium transition hover:opacity-90 cursor-pointer"
                  style={{
                    backgroundColor: 'var(--bg-surface)',
                    borderColor: 'var(--border-hairline)',
                    color: 'var(--ink-secondary)',
                  }}
                >
                  <Maximize2 className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Modo Foco</span>
                </button>
              ) : (
                <div className="flex items-center gap-1">
                  {(
                    [
                      { id: 'sepia', icon: BookOpen },
                      { id: 'light', icon: Sun },
                      { id: 'dark', icon: Moon },
                    ] as const
                  ).map(({ id, icon: Icon }) => (
                    <button
                      key={id}
                      type="button"
                      onClick={() => onSetTheme(id)}
                      className="rounded-full border p-1.5 cursor-pointer"
                      style={{
                        backgroundColor: theme === id ? 'var(--bg-subtle)' : 'var(--bg-surface)',
                        borderColor: 'var(--border-hairline)',
                        color: 'var(--ink-primary)',
                      }}
                    >
                      <Icon className="h-3.5 w-3.5" />
                    </button>
                  ))}
                </div>
              )}

              {/* Share Card button */}
              <button
                type="button"
                id="reader-share-btn"
                onClick={() => openShare('verse')}
                className="flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-semibold transition hover:opacity-90 cursor-pointer"
                style={{
                  backgroundColor: 'var(--bg-surface)',
                  borderColor: 'var(--border-gold)',
                  color: 'var(--accent-gold)',
                }}
              >
                <Share2 className="h-3.5 w-3.5" />
                <span>Card</span>
              </button>

              {/* Mark as Read toggle */}
              <button
                type="button"
                id="reader-mark-read-btn"
                onClick={() => onToggleRead(chapter.slug)}
                className="flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-semibold transition cursor-pointer"
                style={{
                  backgroundColor: isRead ? gTheme.accent : 'var(--bg-surface)',
                  borderColor: isRead ? gTheme.accent : 'var(--border-hairline)',
                  color: isRead ? '#FFFFFF' : 'var(--ink-secondary)',
                }}
              >
                <Check className="h-3.5 w-3.5" />
                <span>{isRead ? 'Lido' : 'Marcar lido'}</span>
              </button>
            </div>
          </div>

          {/* ===== FAITHFUL PDF CHAPTER BANNER ===== */}
          <header
            className="tinted-banner flex items-center justify-between gap-4 rounded-2xl border p-5 sm:p-7"
            style={{
              backgroundColor: gTheme.bg,
              borderColor: gTheme.soft,
              borderLeft: `5px solid ${accent}`,
            }}
          >
            <div className="min-w-0 flex-1">
              <div
                className="text-[11px] font-bold tracking-[0.16em] uppercase"
                style={{ color: accent }}
              >
                {chapter.group} · {chapter.label}
              </div>
              <h1
                className="font-display mt-1.5 text-3xl font-bold leading-tight sm:text-4xl"
                style={{ color: 'var(--ink-primary)' }}
              >
                {chapter.title}
              </h1>
              <p
                className="font-editorial mt-1 text-base italic sm:text-lg"
                style={{ color: 'var(--ink-secondary)' }}
              >
                {chapter.meta.theme}
              </p>
            </div>

            <div
              className="h-20 w-20 shrink-0 overflow-hidden rounded-full border-2 shadow-sm sm:h-26 sm:w-26"
              style={{
                borderColor: theme === 'dark' ? 'var(--border-gold)' : gTheme.soft,
                backgroundColor: '#FAF3E1',
              }}
            >
              <img
                src={`/images/${chapter.image}`}
                alt={chapter.title}
                className="h-full w-full object-cover"
              />
            </div>
          </header>

          {/* ===== FICHA RÁPIDA + VERSÍCULO-CHAVE ===== */}
          <div
            className="mt-3 overflow-hidden rounded-2xl border"
            style={{
              backgroundColor: 'var(--bg-surface)',
              borderColor: theme === 'dark' ? 'var(--border-hairline)' : gTheme.soft,
            }}
          >
            <div className="grid grid-cols-2 gap-3 p-3.5 sm:grid-cols-4 sm:gap-4 sm:px-5">
              <div>
                <div className="text-[10px] font-bold tracking-widest uppercase" style={{ color: accent }}>
                  Autor
                </div>
                <div className="mt-0.5 text-xs font-medium" style={{ color: 'var(--ink-primary)' }}>
                  {chapter.meta.author}
                </div>
              </div>
              <div>
                <div className="text-[10px] font-bold tracking-widest uppercase" style={{ color: accent }}>
                  Período
                </div>
                <div className="mt-0.5 text-xs font-medium" style={{ color: 'var(--ink-primary)' }}>
                  {chapter.meta.period}
                </div>
              </div>
              <div>
                <div className="text-[10px] font-bold tracking-widest uppercase" style={{ color: accent }}>
                  Extensão
                </div>
                <div className="mt-0.5 text-xs font-medium" style={{ color: 'var(--ink-primary)' }}>
                  {chapter.meta.bible_chapters}
                </div>
              </div>
              <div>
                <div className="text-[10px] font-bold tracking-widest uppercase" style={{ color: accent }}>
                  Leitura
                </div>
                <div className="mt-0.5 text-xs font-medium" style={{ color: 'var(--ink-primary)' }}>
                  ~{chapter.meta.reading_min} min
                </div>
              </div>
            </div>

            {/* Key Verse Ribbon */}
            <div
              className="tinted-banner flex flex-col justify-between gap-2 border-t px-3.5 py-3 sm:flex-row sm:items-center sm:px-5"
              style={{
                backgroundColor: gTheme.bg,
                borderColor: theme === 'dark' ? 'var(--border-hairline)' : gTheme.soft,
              }}
            >
              <p className="text-sm leading-relaxed" style={{ color: 'var(--ink-primary)' }}>
                <span className="font-ui mr-2 text-xs font-bold tracking-wide" style={{ color: accent }}>
                  {chapter.meta.key_verse_ref}:
                </span>
                <span className="font-editorial italic">
                  “{smartQuotes(chapter.meta.key_verse_text)}”
                </span>
              </p>
              <button
                type="button"
                onClick={() => openShare('verse')}
                className="inline-flex shrink-0 items-center gap-1 self-start rounded-full border px-2.5 py-1 text-[11px] font-semibold transition hover:opacity-85 sm:self-center cursor-pointer"
                style={{
                  backgroundColor: 'var(--bg-surface)',
                  borderColor: 'var(--border-hairline)',
                  color: accent,
                }}
              >
                <Share2 className="h-3 w-3" />
                Criar Card
              </button>
            </div>
          </div>

          {/* ===== CHAPTER BODY ===== */}
          <div className={`font-editorial mt-8 prose-${fontSize}`} style={{ color: 'var(--ink-primary)' }}>
            {sections.map((sec) => {
              if (!sec.h2) {
                return (
                  <div key={sec.id} className="mb-6">
                    {renderStandardStream(sec.items, true)}
                  </div>
                );
              }

              if (sec.h2.toUpperCase().includes('PAUSA PARA ENTENDIMENTO')) {
                return (
                  <section
                    key={sec.id}
                    id={sec.id}
                    className="tinted-study my-8 scroll-mt-20 rounded-2xl border p-5 sm:p-7"
                    style={{
                      backgroundColor: '#FDFBF5',
                      borderColor: 'var(--border-hairline)',
                      borderTop: `3.5px solid ${accent}`,
                    }}
                  >
                    <h2
                      className="font-ui mb-3 text-xs font-bold tracking-[0.14em] uppercase"
                      style={{ color: accent }}
                    >
                      {sec.h2}
                    </h2>
                    {renderStudyStream(sec.items)}
                  </section>
                );
              }

              if (sec.h2.toUpperCase().includes('LIÇÃO PARA HOJE')) {
                return (
                  <section
                    key={sec.id}
                    id={sec.id}
                    className="tinted-lesson my-8 scroll-mt-20 rounded-2xl border p-5 sm:p-7"
                    style={{
                      backgroundColor: gTheme.bg,
                      borderColor: theme === 'dark' ? 'var(--border-hairline)' : gTheme.soft,
                      borderTop: `3.5px solid ${accent}`,
                    }}
                  >
                    <div className="mb-3 flex items-center justify-between gap-2">
                      <h2
                        className="font-ui text-xs font-bold tracking-[0.14em] uppercase"
                        style={{ color: accent }}
                      >
                        {sec.h2}
                      </h2>
                      <button
                        type="button"
                        onClick={() => openShare('lesson')}
                        className="font-ui inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-[11px] font-semibold transition hover:opacity-85 cursor-pointer"
                        style={{
                          backgroundColor: 'var(--bg-surface)',
                          borderColor: 'var(--border-hairline)',
                          color: accent,
                        }}
                      >
                        <Share2 className="h-3 w-3" />
                        Compartilhar Lição
                      </button>
                    </div>
                    {sec.items.map((item, idx) =>
                      idx === 0 && item.text.length < 150 ? (
                        <p
                          key={idx}
                          className="font-display mb-3 text-2xl font-bold leading-snug"
                          style={{ color: accent }}
                        >
                          {renderInlineMarkdown(item.text)}
                        </p>
                      ) : (
                        <p key={idx} className="mb-3 last:mb-0">
                          {renderInlineMarkdown(item.text)}
                        </p>
                      )
                    )}
                  </section>
                );
              }

              return (
                <section key={sec.id} id={sec.id} className="my-7 scroll-mt-20">
                  <h2
                    className="font-ui mb-4 border-b pb-2 text-xs font-bold tracking-[0.14em] uppercase"
                    style={{
                      color: accent,
                      borderColor: theme === 'dark' ? 'var(--border-hairline)' : gTheme.soft,
                    }}
                  >
                    {sec.h2}
                  </h2>
                  {renderStandardStream(sec.items)}
                </section>
              );
            })}
          </div>

          {/* ===== CHAPTER COMPLETION & PREV/NEXT FOOTER ===== */}
          <div
            className="mt-12 rounded-2xl border p-5 sm:p-6"
            style={{
              backgroundColor: 'var(--bg-surface)',
              borderColor: 'var(--border-hairline)',
            }}
          >
            <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
              <div>
                <div className="font-display text-xl font-bold" style={{ color: 'var(--ink-primary)' }}>
                  {isRead ? `${chapter.title} concluído!` : `Terminou ${chapter.title}?`}
                </div>
                <p className="text-xs" style={{ color: 'var(--ink-muted)' }}>
                  {nextChapter
                    ? `Próxima parada da jornada: ${nextChapter.title} (${nextChapter.meta.theme}).`
                    : 'Você chegou ao fim da jornada pelas Escrituras!'}
                </p>
              </div>

              {nextChapter ? (
                <button
                  type="button"
                  id="reader-complete-next-btn"
                  onClick={() => {
                    onMarkAsRead(chapter.slug);
                    navigate(`/livro/${nextChapter.slug}`);
                  }}
                  className="inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-semibold text-white transition hover:opacity-92 cursor-pointer"
                  style={{ backgroundColor: gTheme.accent }}
                >
                  <Check className="h-4 w-4" />
                  {isRead ? `Avançar para ${nextChapter.title}` : `Concluir e ir para ${nextChapter.title}`}
                  <ArrowRight className="h-4 w-4" />
                </button>
              ) : (
                <button
                  type="button"
                  onClick={() => {
                    onMarkAsRead(chapter.slug);
                    navigate('/');
                  }}
                  className="inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-semibold text-white transition hover:opacity-92 cursor-pointer"
                  style={{ backgroundColor: gTheme.accent }}
                >
                  <Check className="h-4 w-4" />
                  Concluir jornada e voltar ao início
                </button>
              )}
            </div>

            <div
              className="mt-5 flex items-center justify-between border-t pt-4 text-xs font-semibold"
              style={{ borderColor: 'var(--border-hairline)' }}
            >
              {prevChapter ? (
                <Link
                  to={`/livro/${prevChapter.slug}`}
                  className="inline-flex items-center gap-1.5 no-underline hover:underline"
                  style={{ color: 'var(--ink-secondary)' }}
                >
                  <ArrowLeft className="h-3.5 w-3.5" />
                  {prevChapter.title}
                </Link>
              ) : (
                <span />
              )}

              <Link
                to="/"
                className="no-underline hover:underline"
                style={{ color: 'var(--accent-gold)' }}
              >
                Todos os 66 livros
              </Link>

              {nextChapter ? (
                <Link
                  to={`/livro/${nextChapter.slug}`}
                  className="inline-flex items-center gap-1.5 no-underline hover:underline"
                  style={{ color: 'var(--ink-secondary)' }}
                >
                  {nextChapter.title}
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              ) : (
                <span />
              )}
            </div>
          </div>
        </article>
      </div>

      {/* Shareable PNG / WhatsApp Card Modal */}
      <ShareCardModal
        open={shareOpen}
        onClose={() => setShareOpen(false)}
        chapter={chapter}
        initialKind={shareKind}
      />
    </div>
  );
};
