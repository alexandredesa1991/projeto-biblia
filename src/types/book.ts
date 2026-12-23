export type BlockType = 'heading2' | 'heading3' | 'paragraph' | 'bullet' | 'numbered';

export interface ContentBlock {
  type: BlockType;
  text: string;
}

export interface ChapterMeta {
  author: string;
  period: string;
  bible_chapters: string;
  theme: string;
  key_verse_ref: string;
  key_verse_text: string;
  reading_min: number;
  running_title: string;
}

export interface Chapter {
  id: string;
  seq: number;
  slug: string;
  source_file: string;
  label: string;
  toc_num: string;
  group: string;
  testament: 'AT' | 'INTERLUDIO' | 'NT';
  title: string;
  is_interlude: boolean;
  image: string;
  bg_color: string;
  accent_color: string;
  word_count: number;
  meta: ChapterMeta;
  blocks: ContentBlock[];
}

export interface BookPart {
  id: string;
  roman: string;
  testament: string;
  group: string;
  title: string;
  subtitle: string;
  range: string;
  description: string;
}

export interface BookData {
  title: string;
  subtitle: string;
  edition: string;
  author: string;
  cover_image: string;
  cover_image_hires?: string;
  total_chapters: number;
  total_canonical_books: number;
  total_words: number;
  parts: BookPart[];
  chapters: Chapter[];
}

export type ReadingTheme = 'sepia' | 'light' | 'dark';
export type FontSizeScale = 'sm' | 'md' | 'lg' | 'xl';
