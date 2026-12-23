import React, { useEffect, useRef, useState } from 'react';
import { Check, Copy, Download, Share2, X } from 'lucide-react';
import type { Chapter } from '../types/book';
import { getGroupTheme } from '../lib/themes';
import { getLessonContent, smartQuotes } from '../lib/text';

export type ShareCardKind = 'verse' | 'lesson';
type ShareFormat = 'square' | 'story';

interface ShareCardModalProps {
  open: boolean;
  onClose: () => void;
  chapter: Chapter;
  initialKind?: ShareCardKind;
}

function wrapLines(
  ctx: CanvasRenderingContext2D,
  text: string,
  maxWidth: number
): string[] {
  const words = text.split(/\s+/);
  const lines: string[] = [];
  let current = '';
  for (const word of words) {
    const test = current ? `${current} ${word}` : word;
    if (ctx.measureText(test).width > maxWidth && current) {
      lines.push(current);
      current = word;
    } else {
      current = test;
    }
  }
  if (current) lines.push(current);
  return lines;
}

export const ShareCardModal: React.FC<ShareCardModalProps> = ({
  open,
  onClose,
  chapter,
  initialKind = 'verse',
}) => {
  const [kind, setKind] = useState<ShareCardKind>(initialKind);
  const [format, setFormat] = useState<ShareFormat>('square');
  const [copied, setCopied] = useState(false);
  const [dataUrl, setDataUrl] = useState<string>('');
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    setKind(initialKind);
  }, [initialKind, open]);

  const gTheme = getGroupTheme(chapter.group);
  const lesson = getLessonContent(chapter);

  useEffect(() => {
    if (!open) return;
    let cancelled = false;

    const draw = async () => {
      const canvas = canvasRef.current;
      if (!canvas) return;
      const W = 1080;
      const H = format === 'square' ? 1080 : 1920;
      canvas.width = W;
      canvas.height = H;

      const ctx = canvas.getContext('2d');
      if (!ctx) return;

      // Wait for fonts so EB Garamond & Inter render crisply on canvas
      try {
        await document.fonts.ready;
      } catch {
        // continue with fallback
      }

      // 1. Warm editorial paper background
      ctx.fillStyle = '#FAF3E1';
      ctx.fillRect(0, 0, W, H);

      // Subtle group tint glow at top
      const grad = ctx.createLinearGradient(0, 0, 0, H * 0.42);
      grad.addColorStop(0, gTheme.bg);
      grad.addColorStop(1, 'rgba(250, 243, 225, 0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, W, H * 0.42);

      // 2. Double editorial gold frame
      const pad = 48;
      ctx.strokeStyle = '#D4BC8B';
      ctx.lineWidth = 3;
      ctx.strokeRect(pad, pad, W - pad * 2, H - pad * 2);

      ctx.strokeStyle = '#E5D4B3';
      ctx.lineWidth = 1.5;
      ctx.strokeRect(pad + 14, pad + 14, W - (pad + 14) * 2, H - (pad + 14) * 2);

      // Top accent bar inside frame
      ctx.fillStyle = gTheme.accent;
      ctx.fillRect(pad + 14, pad + 14, W - (pad + 14) * 2, 10);

      // 3. Draw chapter circular medallion illustration
      const medallionRadius = format === 'square' ? 92 : 132;
      const medallionY = format === 'square' ? 205 : 320;

      const img = new Image();
      img.crossOrigin = 'anonymous';
      await new Promise<void>((resolve) => {
        img.onload = () => resolve();
        img.onerror = () => resolve();
        img.src = `/images/${chapter.image}`;
      });

      if (cancelled) return;

      // Medallion outer ring
      ctx.save();
      ctx.beginPath();
      ctx.arc(W / 2, medallionY, medallionRadius + 7, 0, Math.PI * 2);
      ctx.fillStyle = '#FAF3E1';
      ctx.fill();
      ctx.strokeStyle = gTheme.soft;
      ctx.lineWidth = 6;
      ctx.stroke();
      ctx.restore();

      if (img.naturalWidth > 0) {
        ctx.save();
        ctx.beginPath();
        ctx.arc(W / 2, medallionY, medallionRadius, 0, Math.PI * 2);
        ctx.clip();
        ctx.drawImage(
          img,
          W / 2 - medallionRadius,
          medallionY - medallionRadius,
          medallionRadius * 2,
          medallionRadius * 2
        );
        ctx.restore();
      }

      // 4. Book eyebrow & title
      const eyebrowY = medallionY + medallionRadius + (format === 'square' ? 54 : 84);
      ctx.textAlign = 'center';
      ctx.fillStyle = gTheme.accent;
      ctx.font = `700 ${format === 'square' ? 22 : 26}px Inter, sans-serif`;
      ctx.fillText(
        `${chapter.group}  ·  ${chapter.label}`.toUpperCase(),
        W / 2,
        eyebrowY
      );

      ctx.fillStyle = '#1E293B';
      ctx.font = `700 ${format === 'square' ? 54 : 68}px "EB Garamond", Georgia, serif`;
      ctx.fillText(chapter.title, W / 2, eyebrowY + (format === 'square' ? 62 : 78));

      // Small gold divider rule
      const ruleY = eyebrowY + (format === 'square' ? 92 : 118);
      ctx.fillStyle = gTheme.accent;
      ctx.fillRect(W / 2 - 55, ruleY, 110, 4);

      // 5. Quote or Lesson content
      const contentTop = ruleY + (format === 'square' ? 62 : 95);
      const maxTextW = W - 220;

      if (kind === 'verse') {
        ctx.fillStyle = '#9A6B2F';
        ctx.font = `700 ${format === 'square' ? 21 : 25}px Inter, sans-serif`;
        ctx.fillText('VERSÍCULO-CHAVE', W / 2, contentTop);

        const quoteStr = `“${smartQuotes(chapter.meta.key_verse_text)}”`;
        const qSize = format === 'square' ? 42 : 52;
        ctx.fillStyle = '#1F242D';
        ctx.font = `italic 500 ${qSize}px "EB Garamond", Georgia, serif`;
        const lines = wrapLines(ctx, quoteStr, maxTextW);
        const lineH = qSize * 1.38;
        let y = contentTop + (format === 'square' ? 68 : 95);
        for (const line of lines.slice(0, format === 'square' ? 6 : 9)) {
          ctx.fillText(line, W / 2, y);
          y += lineH;
        }

        ctx.fillStyle = gTheme.accent;
        ctx.font = `700 ${format === 'square' ? 28 : 34}px Inter, sans-serif`;
        ctx.fillText(`— ${chapter.meta.key_verse_ref}`, W / 2, y + 26);
      } else {
        ctx.fillStyle = '#9A6B2F';
        ctx.font = `700 ${format === 'square' ? 21 : 25}px Inter, sans-serif`;
        ctx.fillText('LIÇÃO PARA HOJE', W / 2, contentTop);

        const hSize = format === 'square' ? 40 : 50;
        ctx.fillStyle = gTheme.accent;
        ctx.font = `700 ${hSize}px "EB Garamond", Georgia, serif`;
        const hLines = wrapLines(ctx, smartQuotes(lesson.headline), maxTextW);
        let y = contentTop + (format === 'square' ? 62 : 84);
        for (const line of hLines.slice(0, 3)) {
          ctx.fillText(line, W / 2, y);
          y += hSize * 1.24;
        }

        const bodySize = format === 'square' ? 28 : 34;
        ctx.fillStyle = '#334155';
        ctx.font = `400 ${bodySize}px "Newsreader", Georgia, serif`;
        // Trim body gracefully for card legibility
        const maxChars = format === 'square' ? 270 : 480;
        let bodyTxt = smartQuotes(lesson.body);
        if (bodyTxt.length > maxChars) {
          const cut = bodyTxt.slice(0, maxChars);
          const lastStop = Math.max(cut.lastIndexOf('.'), cut.lastIndexOf('!'), cut.lastIndexOf('?'));
          bodyTxt = lastStop > maxChars * 0.55 ? cut.slice(0, lastStop + 1) : `${cut.trim()}…`;
        }
        const bLines = wrapLines(ctx, bodyTxt, maxTextW);
        y += format === 'square' ? 24 : 38;
        const bLineH = bodySize * 1.44;
        for (const line of bLines.slice(0, format === 'square' ? 7 : 12)) {
          ctx.fillText(line, W / 2, y);
          y += bLineH;
        }
      }

      // 6. Site Link CTA Footer (no personal name on shared cards)
      const siteHost = typeof window !== 'undefined' ? window.location.host : '';
      const footY = H - 116;
      ctx.strokeStyle = '#DFD2B8';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(W / 2 - 260, footY - 36);
      ctx.lineTo(W / 2 + 260, footY - 36);
      ctx.stroke();

      ctx.fillStyle = '#1E293B';
      ctx.font = '700 25px "EB Garamond", Georgia, serif';
      ctx.fillText('Guia Panorâmico das Escrituras', W / 2, footY);

      const ctaLabel = siteHost ? `Acesse gratuitamente: ${siteHost}` : '66 Livros Bíblicos · Leia o panorama completo';
      const ctaFontSize = ctaLabel.length > 48 ? 17 : 20;
      ctx.fillStyle = gTheme.accent;
      ctx.font = `600 ${ctaFontSize}px Inter, sans-serif`;
      ctx.fillText(ctaLabel, W / 2, footY + 34);

      if (!cancelled) {
        setDataUrl(canvas.toDataURL('image/png'));
      }
    };

    draw();
    return () => {
      cancelled = true;
    };
  }, [open, kind, format, chapter, gTheme, lesson.headline, lesson.body]);

  if (!open) return null;

  const siteOrigin = typeof window !== 'undefined' ? window.location.origin : '';
  const chapterUrl = siteOrigin ? `${siteOrigin}/livro/${chapter.slug}` : '';

  const whatsappText =
    kind === 'verse'
      ? `📖 *${chapter.title}* (${chapter.meta.theme})\n\n“${chapter.meta.key_verse_text}”\n— *${chapter.meta.key_verse_ref}*\n\n✨ Leia o panorama completo no *Guia Panorâmico das Escrituras*:\n${chapterUrl}`
      : `📖 *${chapter.title} — Lição para Hoje*\n\n*${lesson.headline}*\n${lesson.body}\n\n✨ Leia o panorama completo no *Guia Panorâmico das Escrituras*:\n${chapterUrl}`;

  const handleDownload = () => {
    if (!dataUrl) return;
    const a = document.createElement('a');
    a.href = dataUrl;
    a.download = `guia-biblico-${chapter.slug}-${kind}-${format}.png`;
    a.click();
  };

  const handleNativeShare = async () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    try {
      const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, 'image/png'));
      if (blob && navigator.share) {
        const file = new File([blob], `guia-biblico-${chapter.slug}-${kind}.png`, { type: 'image/png' });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          await navigator.share({
            title: `${chapter.title} — Guia Panorâmico das Escrituras`,
            text: whatsappText,
            files: [file],
          });
          return;
        }
        await navigator.share({
          title: `${chapter.title} — Guia Panorâmico das Escrituras`,
          text: whatsappText,
          url: chapterUrl || undefined,
        });
        return;
      }
    } catch {
      // User cancelled or share unsupported — fallback to download
    }
    handleDownload();
  };

  const handleCopyText = async () => {
    try {
      await navigator.clipboard.writeText(whatsappText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2200);
    } catch {
      // ignore
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-xs"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Gerar Card Compartilhável"
    >
      <div
        className="flex max-h-[92vh] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border shadow-2xl md:flex-row"
        style={{
          backgroundColor: 'var(--bg-surface)',
          borderColor: 'var(--border-hairline)',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Left: Live PNG preview */}
        <div
          className="flex flex-1 items-center justify-center p-5"
          style={{ backgroundColor: 'var(--bg-subtle)' }}
        >
          <canvas ref={canvasRef} className="hidden" />
          {dataUrl ? (
            <img
              src={dataUrl}
              alt="Prévia do card compartilhável"
              className="max-h-[52vh] w-auto rounded-xl border shadow-lg md:max-h-[72vh]"
              style={{ borderColor: 'var(--border-gold)' }}
            />
          ) : (
            <div className="py-16 text-xs" style={{ color: 'var(--ink-muted)' }}>
              Preparando imagem…
            </div>
          )}
        </div>

        {/* Right: Controls */}
        <div className="flex w-full flex-col justify-between p-5 md:w-80">
          <div>
            <div className="flex items-start justify-between gap-2">
              <div>
                <div
                  className="text-[10px] font-bold tracking-widest uppercase"
                  style={{ color: 'var(--accent-gold)' }}
                >
                  Compartilhar
                </div>
                <h3 className="font-display text-xl font-bold" style={{ color: 'var(--ink-primary)' }}>
                  Card de {chapter.title}
                </h3>
              </div>
              <button
                type="button"
                onClick={onClose}
                className="rounded-full p-1.5 transition hover:opacity-80 cursor-pointer"
                style={{ color: 'var(--ink-muted)' }}
                aria-label="Fechar"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            {/* Content switch */}
            <div className="mt-5">
              <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wider" style={{ color: 'var(--ink-muted)' }}>
                Conteúdo do Card
              </div>
              <div className="grid grid-cols-2 gap-2">
                {(
                  [
                    { id: 'verse', label: 'Versículo-Chave' },
                    { id: 'lesson', label: 'Lição para Hoje' },
                  ] as const
                ).map((opt) => (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => setKind(opt.id)}
                    className="rounded-lg border px-3 py-2 text-xs font-semibold transition cursor-pointer"
                    style={{
                      backgroundColor: kind === opt.id ? gTheme.accent : 'var(--bg-page)',
                      borderColor: kind === opt.id ? gTheme.accent : 'var(--border-hairline)',
                      color: kind === opt.id ? '#FFFFFF' : 'var(--ink-secondary)',
                    }}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Format switch */}
            <div className="mt-4">
              <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wider" style={{ color: 'var(--ink-muted)' }}>
                Formato da Imagem
              </div>
              <div className="grid grid-cols-2 gap-2">
                {(
                  [
                    { id: 'square', label: 'Quadrado 1:1', sub: 'Feed / WhatsApp' },
                    { id: 'story', label: 'Stories 9:16', sub: 'Instagram / Status' },
                  ] as const
                ).map((opt) => (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => setFormat(opt.id)}
                    className="rounded-lg border px-3 py-2 text-left transition cursor-pointer"
                    style={{
                      backgroundColor: format === opt.id ? 'var(--accent-gold-soft)' : 'var(--bg-page)',
                      borderColor: format === opt.id ? 'var(--border-gold)' : 'var(--border-hairline)',
                      color: 'var(--ink-primary)',
                    }}
                  >
                    <div className="text-xs font-semibold">{opt.label}</div>
                    <div className="text-[10px]" style={{ color: 'var(--ink-muted)' }}>
                      {opt.sub}
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Action buttons */}
          <div className="mt-6 space-y-2.5">
            <button
              type="button"
              id="share-download-png-btn"
              onClick={handleDownload}
              className="flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold text-white transition hover:opacity-90 cursor-pointer"
              style={{ backgroundColor: gTheme.accent }}
            >
              <Download className="h-4 w-4" />
              Baixar Imagem PNG
            </button>

            <button
              type="button"
              onClick={handleNativeShare}
              className="flex w-full items-center justify-center gap-2 rounded-xl border px-4 py-2.5 text-sm font-semibold transition hover:opacity-90 cursor-pointer"
              style={{
                backgroundColor: 'var(--bg-page)',
                borderColor: 'var(--border-hairline)',
                color: 'var(--ink-primary)',
              }}
            >
              <Share2 className="h-4 w-4" />
              Compartilhar no Celular
            </button>

            <button
              type="button"
              id="share-copy-whatsapp-btn"
              onClick={handleCopyText}
              className="flex w-full items-center justify-center gap-2 rounded-xl border px-4 py-2 text-xs font-semibold transition hover:opacity-90 cursor-pointer"
              style={{
                backgroundColor: 'transparent',
                borderColor: 'var(--border-hairline)',
                color: copied ? '#047857' : 'var(--ink-secondary)',
              }}
            >
              {copied ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
              {copied ? 'Texto copiado para WhatsApp!' : 'Copiar texto formatado (WhatsApp)'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
