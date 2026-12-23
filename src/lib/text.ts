import React from 'react';
import type { Chapter } from '../types/book';

/** Convert straight double quotes to Portuguese typographic curly quotes (“ ”). */
export function smartQuotes(text: string): string {
  let out = '';
  const n = text.length;
  for (let i = 0; i < n; i++) {
    const ch = text[i];
    if (ch === '"') {
      const prev = i > 0 ? text[i - 1] : '';
      if (i === 0 || ' \t\n([{—–/'.includes(prev)) {
        out += '“';
      } else if (prev === '*' && (i === 1 || ' \t\n([{—*:'.includes(text[i - 2]))) {
        const nxt = i + 1 < n ? text[i + 1] : '';
        out += nxt && !' \t\n.,;:!?)]*'.includes(nxt) ? '“' : '”';
      } else {
        out += '”';
      }
    } else {
      out += ch;
    }
  }
  return out;
}

export function stripMarkdown(text: string): string {
  return smartQuotes(text).replace(/\*\*\*|\*\*|\*/g, '');
}

/** Parse nested ***bold-italic***, **bold**, and *italic* into React nodes cleanly. */
export function renderInlineMarkdown(text: string): React.ReactNode[] {
  const s = smartQuotes(text);
  const nodes: React.ReactNode[] = [];
  let i = 0;
  const n = s.length;
  let bold = false;
  let italic = false;
  let buf = '';
  let key = 0;

  const flush = () => {
    if (!buf) return;
    if (bold && italic) {
      nodes.push(
        React.createElement('strong', { key: key++ }, React.createElement('em', null, buf))
      );
    } else if (bold) {
      nodes.push(React.createElement('strong', { key: key++ }, buf));
    } else if (italic) {
      nodes.push(React.createElement('em', { key: key++ }, buf));
    } else {
      nodes.push(buf);
    }
    buf = '';
  };

  while (i < n) {
    if (s.slice(i, i + 3) === '***') {
      flush();
      bold = !bold;
      italic = !italic;
      i += 3;
    } else if (s.slice(i, i + 2) === '**') {
      flush();
      bold = !bold;
      i += 2;
    } else if (s[i] === '*') {
      flush();
      italic = !italic;
      i += 1;
    } else {
      buf += s[i];
      i += 1;
    }
  }
  flush();
  return nodes;
}

/** Extract the headline and reflection body from section 5 (Lição para Hoje) of a chapter. */
export function getLessonContent(chapter: Chapter): { headline: string; body: string } {
  const idx = chapter.blocks.findIndex(
    (b) => b.type === 'heading2' && b.text.toUpperCase().includes('LIÇÃO PARA HOJE')
  );
  if (idx === -1) {
    return {
      headline: chapter.meta.theme,
      body: chapter.meta.key_verse_text,
    };
  }
  const rest = chapter.blocks.slice(idx + 1).filter((b) => b.type === 'paragraph');
  if (rest.length === 0) {
    return { headline: chapter.meta.theme, body: chapter.meta.key_verse_text };
  }
  if (rest.length === 1) {
    return { headline: chapter.meta.theme, body: stripMarkdown(rest[0].text) };
  }
  return {
    headline: stripMarkdown(rest[0].text),
    body: rest
      .slice(1)
      .map((p) => stripMarkdown(p.text))
      .join(' '),
  };
}
