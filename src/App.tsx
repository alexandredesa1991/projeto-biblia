import React, { useEffect, useState } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import rawBook from './data/book.json';
import type { BookData } from './types/book';
import { useReadingState } from './hooks/useReadingState';
import { TopNav } from './components/TopNav';
import { SearchModal } from './components/SearchModal';
import { HomePage } from './pages/HomePage';
import { ReaderPage } from './pages/ReaderPage';

const book = rawBook as BookData;

export function App() {
  const {
    readSlugs,
    lastRead,
    theme,
    fontSize,
    focusMode,
    setFocusMode,
    toggleRead,
    markAsRead,
    setLastRead,
    setTheme,
    setFontSize,
  } = useReadingState();

  const [searchOpen, setSearchOpen] = useState(false);

  // Global keyboard shortcuts: Ctrl/Cmd+K or "/" opens instant search
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setSearchOpen((v) => !v);
      } else if (
        e.key === '/' &&
        !searchOpen &&
        document.activeElement?.tagName !== 'INPUT' &&
        document.activeElement?.tagName !== 'TEXTAREA'
      ) {
        e.preventDefault();
        setSearchOpen(true);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [searchOpen]);

  return (
    <BrowserRouter>
      <div className="min-h-screen transition-colors" style={{ backgroundColor: 'var(--bg-page)' }}>
        <TopNav
          readCount={readSlugs.length}
          totalCount={book.chapters.length}
          theme={theme}
          onSetTheme={setTheme}
          onOpenSearch={() => setSearchOpen(true)}
          focusMode={focusMode}
        />

        <Routes>
          <Route
            path="/"
            element={
              <HomePage
                book={book}
                readSlugs={readSlugs}
                lastRead={lastRead}
                theme={theme}
                onToggleRead={toggleRead}
              />
            }
          />
          <Route
            path="/livro/:slug"
            element={
              <ReaderPage
                book={book}
                readSlugs={readSlugs}
                theme={theme}
                fontSize={fontSize}
                focusMode={focusMode}
                onToggleRead={toggleRead}
                onMarkAsRead={markAsRead}
                onSetLastRead={setLastRead}
                onSetTheme={setTheme}
                onSetFontSize={setFontSize}
                onSetFocusMode={setFocusMode}
              />
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>

        <SearchModal
          open={searchOpen}
          onClose={() => setSearchOpen(false)}
          chapters={book.chapters}
          theme={theme}
        />
      </div>
    </BrowserRouter>
  );
}

export default App;
