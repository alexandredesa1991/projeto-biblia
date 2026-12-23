import type { Chapter } from '../types/book';
import { stripMarkdown } from './text';

export interface SearchHit {
  chapter: Chapter;
  matchType: 'livro' | 'tema' | 'versiculo' | 'texto';
  snippet: string;
  score: number;
}

function normalize(str: string): string {
  return str
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase();
}

export function searchBook(chapters: Chapter[], rawQuery: string): SearchHit[] {
  const q = normalize(rawQuery.trim());
  if (!q || q.length < 2) return [];

  const hits: SearchHit[] = [];

  for (const ch of chapters) {
    const nTitle = normalize(ch.title);
    const nTheme = normalize(ch.meta.theme);
    const nAuthor = normalize(ch.meta.author);
    const nVerseRef = normalize(ch.meta.key_verse_ref);
    const nVerseTxt = normalize(ch.meta.key_verse_text);
    const nGroup = normalize(ch.group);

    if (nTitle.includes(q)) {
      hits.push({
        chapter: ch,
        matchType: 'livro',
        snippet: `${ch.meta.theme} · ${ch.meta.author} (${ch.meta.period})`,
        score: nTitle.startsWith(q) ? 100 : 85,
      });
      continue;
    }

    if (nTheme.includes(q) || nAuthor.includes(q) || nGroup.includes(q)) {
      hits.push({
        chapter: ch,
        matchType: 'tema',
        snippet: `${ch.meta.theme} · ${ch.meta.author} (${ch.meta.period})`,
        score: 70,
      });
      continue;
    }

    if (nVerseRef.includes(q) || nVerseTxt.includes(q)) {
      hits.push({
        chapter: ch,
        matchType: 'versiculo',
        snippet: `${ch.meta.key_verse_ref}: “${ch.meta.key_verse_text}”`,
        score: 65,
      });
      continue;
    }

    // Search inside body blocks for first strong snippet
    for (const block of ch.blocks) {
      const plain = stripMarkdown(block.text);
      const nPlain = normalize(plain);
      const pos = nPlain.indexOf(q);
      if (pos !== -1) {
        const start = Math.max(0, pos - 55);
        const end = Math.min(plain.length, pos + q.length + 105);
        const prefix = start > 0 ? '…' : '';
        const suffix = end < plain.length ? '…' : '';
        hits.push({
          chapter: ch,
          matchType: 'texto',
          snippet: `${prefix}${plain.slice(start, end).trim()}${suffix}`,
          score: 40,
        });
        break;
      }
    }
  }

  return hits.sort((a, b) => b.score - a.score || a.chapter.seq - b.chapter.seq).slice(0, 24);
}
