#!/usr/bin/env python3
"""
Editorial PDF v2 Generator — 'Guia Panorâmico das Escrituras' (A4 Premium Edition).
Upgrades included:
- A4 with editorial margins (22mm top/bottom, 25mm left/right -> ~72-75 chars/line)
- High-resolution cover (300+ DPI) + 'Como usar este guia' front-matter page
- 1-page clickable TOC with exact dynamic page numbers (Parts + 65 Chapters)
- 7 full-page Part Openers (PARTE I–VII) with panoramic summary & clickable mini-TOC
- Circular medallion framing for all 65 chapter illustrations + subtle tinted ring
- Ficha Rápida (Author · Period · Chapters · Theme · Reading time) under every chapter banner
- Editorial Drop Cap on the opening paragraph of every chapter
- Continuous full-width hairline running header + concise Interlude running title
- Smart typographic curly quotes (“ ”) throughout the entire text
- Distinct visual grammar:
    * 3. PAUSA PARA ENTENDIMENTO -> framed study box with numbered circular badges
    * O Gancho -> airy typographic transition strip (→ PRÓXIMO CAPÍTULO)
    * 5. LIÇÃO PARA HOJE -> accented closing takeaway card
- Closing Epilogue & Colophon page after Apocalipse
"""
import os, re, json, html
from collections import OrderedDict
import weasyprint

ROOT = "/home/antigravity/projeto-biblia"
BOOK_JSON = os.path.join(ROOT, "data", "book.json")
IMG_DIR = os.path.join(ROOT, "assets", "images")
OUT_DIR = os.path.join(ROOT, "output")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_HTML = os.path.join(OUT_DIR, "book_editorial_v2.html")
OUT_PDF = os.path.join(OUT_DIR, "Guia_Panoramico_das_Escrituras_Editorial_v2.pdf")

GROUP_THEMES = {
    "PENTATEUCO":               {"bg": "#FFFBEB", "accent": "#B45309", "soft": "#FDE68A", "border": "#F59E0B", "tint": "#FEF7DC"},
    "HISTÓRICOS":               {"bg": "#F0FDFA", "accent": "#0F766E", "soft": "#99F6E4", "border": "#14B8A6", "tint": "#E6FAF6"},
    "POÉTICOS E SABEDORIA":     {"bg": "#F5F3FF", "accent": "#6D28D9", "soft": "#DDD6FE", "border": "#8B5CF6", "tint": "#EFEAFC"},
    "PROFETAS MAIORES":         {"bg": "#FFF1F2", "accent": "#BE123C", "soft": "#FECDD3", "border": "#F43F5E", "tint": "#FDE8EB"},
    "PROFETAS MENORES":         {"bg": "#F0F9FF", "accent": "#0369A1", "soft": "#BAE6FD", "border": "#0EA5E9", "tint": "#E5F4FD"},
    "PONTE, EVANGELHOS E ATOS": {"bg": "#ECFDF5", "accent": "#047857", "soft": "#A7F3D0", "border": "#10B981", "tint": "#E2F8EE"},
    "CARTAS E APOCALIPSE":      {"bg": "#EEF2FF", "accent": "#3730A3", "soft": "#C7D2FE", "border": "#6366F1", "tint": "#E6EBFE"},
}

def smart_quotes(text):
    """Convert straight double quotes to Portuguese typographic curly quotes (“ ”)."""
    out = []
    n = len(text)
    for i, ch in enumerate(text):
        if ch == '"':
            prev = text[i - 1] if i > 0 else ""
            # Opening quote if at start or preceded by whitespace, opening paren/bracket, em-dash, or markdown *
            if i == 0 or prev in (" ", "\t", "\n", "(", "[", "{", "—", "–", "/"):
                out.append("“")
            elif prev == "*" and (i == 1 or text[i - 2] in (" ", "\t", "\n", "(", "[", "—", "*", ":")):
                # Check next char to be sure it's opening vs closing inside *italic*
                nxt = text[i + 1] if i + 1 < n else ""
                if nxt and nxt not in (" ", "\t", "\n", ".", ",", ";", ":", "!", "?", ")", "]", "*"):
                    out.append("“")
                else:
                    out.append("”")
            else:
                out.append("”")
        else:
            out.append(ch)
    return "".join(out)

def md_inline_to_html(text):
    """Convert smart quotes + ***bold-italic***, **bold**, *italic* to safe HTML."""
    s = smart_quotes(text)
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)', r'<em>\1</em>', s)
    return s

def apply_dropcap(html_para, plain_len, accent):
    """Apply floated 2-line drop cap on multi-line openings, or raised initial on short 1-line openings."""
    if not html_para:
        return html_para
    first = html_para[0]
    rest = html_para[1:]
    cls = "dropcap" if plain_len >= 105 else "dropcap-inline"
    return f'<span class="{cls}" style="color: {accent};">{first}</span>{rest}'

def render_blocks_html(blocks, theme):
    """Render chapter blocks with differentiated editorial visual grammar."""
    out = []
    sections = []
    cur = {"h2": None, "items": []}
    for b in blocks:
        if b["type"] == "heading2":
            sections.append(cur)
            cur = {"h2": b["text"], "items": []}
        else:
            cur["items"].append(b)
    sections.append(cur)

    def render_standard_stream(items, is_intro=False):
        buf = []
        i = 0
        first_p = True
        while i < len(items):
            b = items[i]
            t = b["type"]
            if t == "heading3":
                buf.append(f'<h3 class="act-title">{md_inline_to_html(b["text"])}</h3>')
                i += 1
            elif t == "bullet":
                buf.append('<ul class="ed-list">')
                while i < len(items) and items[i]["type"] == "bullet":
                    buf.append(f'<li>{md_inline_to_html(items[i]["text"])}</li>')
                    i += 1
                buf.append('</ul>')
            elif t == "numbered":
                buf.append('<ol class="ed-list">')
                while i < len(items) and items[i]["type"] == "numbered":
                    txt = re.sub(r'^(\*\*)?\d+\.\s+', r'\1', items[i]["text"])
                    buf.append(f'<li>{md_inline_to_html(txt)}</li>')
                    i += 1
                buf.append('</ol>')
            else:
                txt = b["text"]
                if txt.startswith("**O Gancho:**") or txt.startswith("**O gancho:**"):
                    body_gancho = re.sub(r'^\*\*O [Gg]ancho:\*\*\s*', '', txt)
                    buf.append(
                        f'<aside class="gancho-strip" style="border-top-color: {theme["soft"]}; border-bottom-color: {theme["soft"]};">'
                        f'<div class="gancho-eyebrow" style="color: {theme["accent"]};">→ &nbsp;O GANCHO · PRÓXIMO CAPÍTULO</div>'
                        f'<p class="gancho-text">{md_inline_to_html(body_gancho)}</p>'
                        f'</aside>'
                    )
                else:
                    inner = md_inline_to_html(txt)
                    if is_intro and first_p:
                        inner = apply_dropcap(inner, len(txt), theme["accent"])
                        buf.append(f'<p class="lead-p dropcap-p">{inner}</p>')
                    elif is_intro:
                        buf.append(f'<p class="lead-p">{inner}</p>')
                    else:
                        buf.append(f'<p class="body-p">{inner}</p>')
                first_p = False
                i += 1
        return "\n".join(buf)

    def render_study_stream(items):
        """Render Section 3 items with crisp circular numbered badges."""
        buf = []
        num_idx = 0
        i = 0
        while i < len(items):
            b = items[i]
            t = b["type"]
            if t == "numbered":
                num_idx += 1
                txt = re.sub(r'^(\*\*)?\d+\.\s+', r'\1', b["text"])
                buf.append(
                    f'<div class="study-item">'
                    f'<span class="study-badge" style="background: {theme["accent"]};">{num_idx}</span>'
                    f'<div class="study-item-text">{md_inline_to_html(txt)}</div>'
                    f'</div>'
                )
                i += 1
            elif t == "bullet":
                buf.append('<ul class="ed-list study-sublist">')
                while i < len(items) and items[i]["type"] == "bullet":
                    buf.append(f'<li>{md_inline_to_html(items[i]["text"])}</li>')
                    i += 1
                buf.append('</ul>')
            else:
                txt = b["text"].strip()
                if txt in ("**O que isso significa?**", "O que isso significa?"):
                    buf.append('<p class="study-lead">O que isso significa?</p>')
                else:
                    buf.append(f'<p class="study-prose">{md_inline_to_html(txt)}</p>')
                i += 1
        return "\n".join(buf)

    def render_lesson_stream(items):
        buf = []
        for idx, b in enumerate(items):
            if idx == 0 and b["type"] == "paragraph" and len(b["text"]) < 140:
                buf.append(f'<p class="lesson-headline" style="color: {theme["accent"]};">{md_inline_to_html(b["text"])}</p>')
            else:
                buf.append(f'<p class="lesson-body">{md_inline_to_html(b["text"])}</p>')
        return "\n".join(buf)

    for sec in sections:
        h2 = sec["h2"]
        items = sec["items"]
        if h2 is None:
            if items:
                out.append('<div class="chapter-intro">')
                out.append(render_standard_stream(items, is_intro=True))
                out.append('</div>')
        elif "PAUSA PARA ENTENDIMENTO" in h2.upper():
            out.append(f'<section class="callout-study" style="border-top-color: {theme["accent"]};">')
            out.append(f'<h2 class="sec-title study-title" style="color: {theme["accent"]};">{html.escape(h2)}</h2>')
            out.append(render_study_stream(items))
            out.append('</section>')
        elif "LIÇÃO PARA HOJE" in h2.upper():
            out.append(f'<section class="callout-lesson" style="border-top-color: {theme["accent"]}; background: {theme["bg"]};">')
            out.append(f'<h2 class="sec-title lesson-title" style="color: {theme["accent"]};">{html.escape(h2)}</h2>')
            out.append(render_lesson_stream(items))
            out.append('</section>')
        else:
            out.append('<section class="std-section">')
            out.append(f'<h2 class="sec-title" style="color: {theme["accent"]}; border-bottom-color: {theme["soft"]};">{html.escape(h2)}</h2>')
            out.append(render_standard_stream(items))
            out.append('</section>')

    return "\n".join(out)

def build_html(book):
    groups = OrderedDict()
    for ch in book["chapters"]:
        groups.setdefault(ch["group"], []).append(ch)
    parts_by_group = {p["group"]: p for p in book["parts"]}

    # Build 1-page TOC (clickable Parts + Chapters)
    toc_blocks = []
    for gname, chs in groups.items():
        theme = GROUP_THEMES[gname]
        part = parts_by_group[gname]
        items_html = []
        for ch in chs:
            num_badge = html.escape(ch["toc_num"])
            title = html.escape(ch["title"])
            extra_cls = " toc-interlude" if ch["is_interlude"] else ""
            items_html.append(
                f'<li class="toc-item{extra_cls}">'
                f'<a href="#{ch["id"]}">'
                f'<span class="toc-num" style="color:{theme["accent"]};">{num_badge}</span>'
                f'<span class="toc-title">{title}</span>'
                f'</a></li>'
            )
        toc_blocks.append(
            f'<div class="toc-group">'
            f'<div class="toc-group-header" style="border-bottom-color:{theme["soft"]};">'
            f'<a href="#{part["id"]}" style="color:{theme["accent"]};">'
            f'<span class="toc-part-tag">{html.escape(part["roman"])} · </span>{html.escape(gname)}'
            f'</a></div>'
            f'<ul class="toc-list">{"".join(items_html)}</ul>'
            f'</div>'
        )

    # Build 7 Part Openers + 65 Chapters interleaved in canonical sequence
    content_html = []
    for part in book["parts"]:
        gname = part["group"]
        theme = GROUP_THEMES[gname]
        chs = groups[gname]

        mini_items = []
        for ch in chs:
            mini_items.append(
                f'<li class="part-toc-item">'
                f'<a href="#{ch["id"]}">'
                f'<span class="part-toc-num" style="color:{theme["accent"]};">{html.escape(ch["toc_num"])}</span>'
                f'<span class="part-toc-name">{html.escape(ch["title"])}</span>'
                f'<span class="part-toc-theme">{html.escape(ch["meta"]["theme"])}</span>'
                f'</a></li>'
            )

        two_col_cls = " part-toc-two-col" if len(chs) > 12 else ""
        content_html.append(f'''
        <section class="part-opener" id="{part["id"]}" style="background: {theme["bg"]};">
          <div class="part-frame" style="border-color: {theme["soft"]};">
            <div class="part-top">
              <div class="part-testament" style="color: {theme["accent"]};">{html.escape(part["testament"])} &nbsp;·&nbsp; {html.escape(part["roman"])}</div>
              <h1 class="part-title">{html.escape(part["title"])}</h1>
              <div class="part-rule" style="background: {theme["accent"]};"></div>
              <p class="part-subtitle">{html.escape(part["subtitle"])}</p>
              <div class="part-range" style="color: {theme["accent"]};">{html.escape(part["range"])}</div>
              <p class="part-desc">{md_inline_to_html(part["description"])}</p>
            </div>
            <div class="part-mini-toc">
              <div class="part-mini-header" style="color: {theme["accent"]}; border-bottom-color: {theme["soft"]};">Livros desta parte</div>
              <ul class="part-toc-list{two_col_cls}">
                {"".join(mini_items)}
              </ul>
            </div>
          </div>
        </section>
        ''')

        for ch in chs:
            img_uri = "file://" + os.path.join(IMG_DIR, ch["image"])
            eyebrow = f'{ch["group"]}  ·  {ch["label"]}'
            meta = ch["meta"]
            body_html = render_blocks_html(ch["blocks"], theme)

            content_html.append(f'''
            <article class="chapter">
              <div class="running-marker">{html.escape(meta["running_title"])}</div>
              <header class="chapter-banner" id="{ch["id"]}" style="background: {theme["bg"]}; border-left: 4pt solid {theme["accent"]};">
                <div class="banner-text">
                  <div class="banner-eyebrow" style="color: {theme["accent"]};">{html.escape(eyebrow)}</div>
                  <h2 class="chapter-title">{html.escape(ch["title"])}</h2>
                  <div class="banner-theme">{html.escape(meta["theme"])}</div>
                </div>
                <div class="banner-medallion" style="border-color: {theme["soft"]};">
                  <img src="{img_uri}" alt="{html.escape(ch["title"])}" />
                </div>
              </header>
              <div class="quick-card" style="border-color: {theme["soft"]};">
                <div class="qc-row">
                  <div class="qc-cell">
                    <span class="qc-label" style="color: {theme["accent"]};">Autor</span>
                    <span class="qc-val">{html.escape(meta["author"])}</span>
                  </div>
                  <div class="qc-cell">
                    <span class="qc-label" style="color: {theme["accent"]};">Período</span>
                    <span class="qc-val">{html.escape(meta["period"])}</span>
                  </div>
                  <div class="qc-cell">
                    <span class="qc-label" style="color: {theme["accent"]};">Extensão</span>
                    <span class="qc-val">{html.escape(meta["bible_chapters"])}</span>
                  </div>
                  <div class="qc-cell qc-cell-last">
                    <span class="qc-label" style="color: {theme["accent"]};">Leitura</span>
                    <span class="qc-val">~{meta["reading_min"]} min</span>
                  </div>
                </div>
                <div class="qc-verse" style="border-top-color: {theme["soft"]}; background: {theme["bg"]};">
                  <span class="qc-verse-ref" style="color: {theme["accent"]};">{html.escape(meta["key_verse_ref"])}:</span>
                  <span class="qc-verse-txt">“{html.escape(meta["key_verse_text"])}”</span>
                </div>
              </div>
              <div class="chapter-body">
                {body_html}
              </div>
            </article>
            ''')

    cover_file = book.get("cover_image_hires", book["cover_image"])
    cover_uri = "file://" + os.path.join(IMG_DIR, cover_file)
    group_pills = " · ".join([
        "Pentateuco", "Históricos", "Poéticos e Sabedoria",
        "Profetas Maiores", "Profetas Menores", "Interlúdio, Evangelhos e Atos",
        "Cartas e Apocalipse"
    ])

    color_legend_items = []
    for part in book["parts"]:
        th = GROUP_THEMES[part["group"]]
        color_legend_items.append(
            f'<div class="legend-chip" style="background:{th["bg"]}; border-left: 3pt solid {th["accent"]};">'
            f'<div class="legend-roman" style="color:{th["accent"]};">{html.escape(part["roman"])}</div>'
            f'<div class="legend-name">{html.escape(part["title"])}</div>'
            f'<div class="legend-range">{html.escape(part["range"].split("·")[-1].strip())}</div>'
            f'</div>'
        )

    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<title>{html.escape(book["title"])}</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 21mm 17mm 21mm;
    @top-left {{
      content: "GUIA PANORÂMICO DAS ESCRITURAS";
      font-family: "Inter", "DejaVu Sans", sans-serif;
      font-size: 6.8pt;
      font-weight: 600;
      letter-spacing: 0.1em;
      color: #8C8577;
      border-bottom: 0.5pt solid #E4DDD0;
      padding-bottom: 3.5pt;
      margin-bottom: 7pt;
      vertical-align: bottom;
      white-space: nowrap;
    }}
    @top-center {{
      content: "\\00a0";
      width: 100%;
      border-bottom: 0.5pt solid #E4DDD0;
      padding-bottom: 3.5pt;
      margin-bottom: 7pt;
      vertical-align: bottom;
    }}
    @top-right {{
      content: string(book-title);
      font-family: "Inter", "DejaVu Sans", sans-serif;
      font-size: 6.8pt;
      font-weight: 600;
      letter-spacing: 0.06em;
      color: #5C5549;
      border-bottom: 0.5pt solid #E4DDD0;
      padding-bottom: 3.5pt;
      margin-bottom: 7pt;
      vertical-align: bottom;
      white-space: nowrap;
    }}
    @bottom-center {{
      content: counter(page);
      font-family: "Inter", "DejaVu Sans", sans-serif;
      font-size: 8pt;
      color: #6B6458;
      padding-top: 4pt;
    }}
  }}

  @page cover {{
    margin: 0;
    background: #FAF3E1;
    @top-left {{ content: none; border: none; }}
    @top-center {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
    @bottom-center {{ content: none; }}
  }}

  @page front {{
    margin: 22mm 24mm 20mm 24mm;
    @top-left {{ content: none; border: none; }}
    @top-center {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
    @bottom-center {{
      content: counter(page);
      font-family: "Inter", "DejaVu Sans", sans-serif;
      font-size: 8pt;
      color: #9A9386;
    }}
  }}

  @page toc {{
    margin: 18mm 18mm 18mm 18mm;
    @top-left {{ content: none; border: none; }}
    @top-center {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
    @bottom-center {{
      content: counter(page);
      font-family: "Inter", "DejaVu Sans", sans-serif;
      font-size: 8pt;
      color: #9A9386;
    }}
  }}

  @page part {{
    margin: 0;
    @top-left {{ content: none; border: none; }}
    @top-center {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
    @bottom-center {{ content: none; }}
  }}

  @page colophon {{
    margin: 0;
    background: #FAF3E1;
    @top-left {{ content: none; border: none; }}
    @top-center {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
    @bottom-center {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}

  body {{
    font-family: "Bitstream Charter", "Georgia", "DejaVu Serif", serif;
    font-size: 9.5pt;
    line-height: 1.44;
    color: #1F242D;
    margin: 0;
    padding: 0;
  }}

  /* ===== 1. COVER PAGE ===== */
  .cover-page {{
    page: cover;
    width: 210mm;
    height: 297mm;
    background: #FAF3E1;
    padding: 15mm;
    page-break-after: always;
  }}

  .cover-frame {{
    border: 1.2pt solid #D4BC8B;
    outline: 0.45pt solid #E5D4B3;
    outline-offset: -5pt;
    width: 100%;
    height: 100%;
    padding: 18mm 16mm 16mm 16mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    text-align: center;
  }}

  .cover-eyebrow {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8.2pt;
    font-weight: 700;
    letter-spacing: 0.22em;
    color: #9A6B2F;
    text-transform: uppercase;
  }}

  .cover-title {{
    font-family: "EB Garamond 12", "EB Garamond", "Georgia", serif;
    font-size: 33pt;
    font-weight: 700;
    line-height: 1.1;
    letter-spacing: 0.03em;
    color: #1E293B;
    margin: 5mm 0 4mm 0;
  }}

  .cover-rule {{
    width: 36mm;
    height: 1.5pt;
    background: #C49A45;
    margin: 0 auto 4mm auto;
  }}

  .cover-subtitle {{
    font-family: "EB Garamond 12", "EB Garamond", "Georgia", serif;
    font-size: 14pt;
    font-style: italic;
    color: #475569;
    margin: 0;
  }}

  .cover-art {{
    margin: 6mm 0;
  }}

  .cover-art img {{
    width: 146mm;
    height: auto;
    border-radius: 6pt;
    display: block;
    margin: 0 auto;
  }}

  .cover-groups {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.5pt;
    font-weight: 500;
    line-height: 1.65;
    letter-spacing: 0.05em;
    color: #5C5549;
    max-width: 140mm;
    border-top: 0.6pt solid #DFD2B8;
    border-bottom: 0.6pt solid #DFD2B8;
    padding: 3.5mm 2mm;
  }}

  .cover-author-label {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7pt;
    font-weight: 600;
    letter-spacing: 0.22em;
    color: #9A6B2F;
    text-transform: uppercase;
    margin-bottom: 1.5mm;
  }}

  .cover-author {{
    font-family: "EB Garamond 12", "EB Garamond", "Georgia", serif;
    font-size: 16pt;
    font-weight: 700;
    color: #1E293B;
    letter-spacing: 0.04em;
  }}

  /* ===== 2. FRONT-MATTER: COMO USAR ESTE GUIA ===== */
  .front-page {{
    page: front;
    page-break-after: always;
  }}

  .front-eyebrow {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.5pt;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #9A6B2F;
    margin-bottom: 2mm;
  }}

  .front-title {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 24pt;
    font-weight: 700;
    color: #1E293B;
    margin: 0 0 3mm 0;
    bookmark-level: 1;
    bookmark-label: "Como Usar Este Guia";
  }}

  .front-intro {{
    font-size: 9.8pt;
    line-height: 1.5;
    color: #334155;
    text-align: justify;
    margin: 0 0 4.5mm 0;
    border-bottom: 0.8pt solid #E6DFD1;
    padding-bottom: 4mm;
  }}

  .front-subhead {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8.2pt;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #1E293B;
    margin: 0 0 2.8mm 0;
  }}

  .method-grid {{
    margin-bottom: 5mm;
  }}

  .method-row {{
    display: flex;
    align-items: flex-start;
    margin-bottom: 2.2mm;
    padding: 2.2mm 3.2mm;
    background: #FDFBF5;
    border: 0.5pt solid #EDE6D6;
    border-radius: 4pt;
  }}

  .method-num {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8.2pt;
    font-weight: 700;
    color: #9A6B2F;
    width: 8.5mm;
    flex-shrink: 0;
    padding-top: 0.5pt;
  }}

  .method-body {{
    flex: 1;
    font-size: 9pt;
    line-height: 1.4;
    color: #334155;
  }}

  .method-body strong {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8.3pt;
    color: #1E293B;
    letter-spacing: 0.03em;
  }}

  .legend-grid {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    margin-bottom: 4mm;
  }}

  .legend-chip {{
    width: 48.8%;
    padding: 2.1mm 3.2mm;
    margin-bottom: 2.2mm;
    border-radius: 0 4pt 4pt 0;
  }}

  .legend-chip:last-child {{
    width: 100%;
  }}

  .legend-roman {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 6.6pt;
    font-weight: 700;
    letter-spacing: 0.12em;
  }}

  .legend-name {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 11pt;
    font-weight: 700;
    color: #1E293B;
    line-height: 1.18;
  }}

  .legend-range {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.2pt;
    color: #64748B;
  }}

  .front-credits {{
    margin-top: 2.5mm;
    padding-top: 3mm;
    border-top: 0.6pt solid #E6DFD1;
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.4pt;
    line-height: 1.5;
    color: #64748B;
  }}

  /* ===== 3. TABLE OF CONTENTS ===== */
  .toc-page {{
    page: toc;
    page-break-after: always;
  }}

  .toc-header {{
    margin-bottom: 4.5mm;
    border-bottom: 1.5pt solid #1E293B;
    padding-bottom: 2.8mm;
  }}

  .toc-header h1 {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 22pt;
    font-weight: 700;
    color: #1E293B;
    margin: 0 0 1mm 0;
    bookmark-level: 1;
    bookmark-label: "Sumário";
  }}

  .toc-header p {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8pt;
    color: #64748B;
    margin: 0;
  }}

  .toc-columns {{
    column-count: 2;
    column-gap: 8.5mm;
  }}

  .toc-group {{
    break-inside: avoid;
    margin-bottom: 4mm;
  }}

  .toc-group-header {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.3pt;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    border-bottom: 1pt solid #E2E8F0;
    padding-bottom: 1.5pt;
    margin-bottom: 2pt;
  }}

  .toc-group-header a {{
    display: block;
    text-decoration: none;
  }}

  .toc-group-header a::after {{
    content: target-counter(attr(href url), page);
    float: right;
    font-weight: 700;
    font-size: 7.2pt;
    opacity: 0.85;
  }}

  .toc-part-tag {{
    opacity: 0.72;
  }}

  .toc-list {{
    list-style: none;
    margin: 0;
    padding: 0;
  }}

  .toc-item {{
    margin: 0;
    padding: 1pt 0;
    border-bottom: 0.35pt dotted #E2DDD2;
  }}

  .toc-item a {{
    display: block;
    text-decoration: none;
    color: #1F242D;
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.8pt;
    line-height: 1.34;
  }}

  .toc-num {{
    display: inline-block;
    width: 10.5mm;
    font-weight: 700;
    font-size: 7.2pt;
  }}

  .toc-title {{
    font-weight: 500;
  }}

  .toc-interlude .toc-title {{
    font-style: italic;
    color: #047857;
    font-weight: 600;
  }}

  .toc-item a::after {{
    content: target-counter(attr(href url), page);
    float: right;
    font-weight: 600;
    font-size: 7.4pt;
    color: #64748B;
  }}

  /* ===== 4. PART OPENERS (7 DIVISÓRIAS) ===== */
  .part-opener {{
    page: part;
    width: 210mm;
    height: 297mm;
    padding: 16mm;
    page-break-before: always;
    page-break-after: always;
  }}

  .part-frame {{
    width: 100%;
    height: 100%;
    border: 1.1pt solid #D4BC8B;
    background: rgba(255, 255, 255, 0.58);
    padding: 20mm 18mm 16mm 18mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .part-top {{
    text-align: center;
  }}

  .part-testament {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    margin-bottom: 4mm;
  }}

  .part-title {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 32pt;
    font-weight: 700;
    line-height: 1.12;
    color: #111827;
    margin: 0 0 4.5mm 0;
    bookmark-level: 1;
  }}

  .part-rule {{
    width: 30mm;
    height: 1.8pt;
    margin: 0 auto 4.5mm auto;
  }}

  .part-subtitle {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 14.5pt;
    font-style: italic;
    color: #334155;
    margin: 0 0 3mm 0;
  }}

  .part-range {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8pt;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 6mm;
  }}

  .part-desc {{
    font-size: 10.6pt;
    line-height: 1.62;
    color: #334155;
    max-width: 136mm;
    margin: 0 auto;
    text-align: center;
  }}

  .part-mini-toc {{
    margin-top: 8mm;
    padding-top: 5mm;
  }}

  .part-mini-header {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.5pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    border-bottom: 1pt solid #CBD5E1;
    padding-bottom: 2mm;
    margin-bottom: 3mm;
  }}

  .part-toc-list {{
    list-style: none;
    margin: 0;
    padding: 0;
  }}

  .part-toc-two-col {{
    column-count: 2;
    column-gap: 8mm;
  }}

  .part-toc-item {{
    padding: 1.5pt 0;
    border-bottom: 0.35pt dotted #CBD5E1;
    break-inside: avoid;
  }}

  .part-toc-item a {{
    display: block;
    text-decoration: none;
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8pt;
    color: #1F242D;
    line-height: 1.35;
  }}

  .part-toc-num {{
    display: inline-block;
    width: 11mm;
    font-weight: 700;
    font-size: 7.5pt;
  }}

  .part-toc-name {{
    font-weight: 600;
  }}

  .part-toc-theme {{
    color: #64748B;
    font-size: 7.3pt;
    margin-left: 2mm;
  }}

  .part-toc-two-col .part-toc-theme {{
    display: none;
  }}

  .part-toc-item a::after {{
    content: target-counter(attr(href url), page);
    float: right;
    font-weight: 600;
    font-size: 7.5pt;
    color: #64748B;
  }}

  /* ===== 5. CHAPTERS ===== */
  .chapter {{
    page-break-before: always;
  }}

  .running-marker {{
    string-set: book-title content();
    height: 0;
    overflow: hidden;
    font-size: 0;
    margin: 0;
    padding: 0;
  }}

  .chapter-banner {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 3.6mm 5.2mm;
    border-radius: 5pt;
    margin-bottom: 2mm;
    break-inside: avoid;
  }}

  .banner-text {{
    flex: 1;
    padding-right: 4.5mm;
  }}

  .banner-eyebrow {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 1mm;
  }}

  .chapter-title {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 20.5pt;
    font-weight: 700;
    line-height: 1.06;
    color: #111827;
    margin: 0 0 0.8mm 0;
    bookmark-level: 2;
  }}

  .banner-theme {{
    font-family: "Bitstream Charter", "Georgia", serif;
    font-size: 9pt;
    font-style: italic;
    color: #475569;
  }}

  .banner-medallion {{
    flex-shrink: 0;
    width: 21mm;
    height: 21mm;
    border-radius: 50%;
    overflow: hidden;
    background: #FAF3E1;
    border: 1.5pt solid #D4BC8B;
    box-shadow: 0 1pt 3.5pt rgba(15, 23, 42, 0.10);
  }}

  .banner-medallion img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}

  /* QUICK CARD (FICHA RÁPIDA + VERSÍCULO-CHAVE) */
  .quick-card {{
    background: #FCFBF8;
    border: 0.6pt solid #E6DFD1;
    border-radius: 4pt;
    overflow: hidden;
    margin-bottom: 3.8mm;
    break-inside: avoid;
  }}

  .qc-row {{
    display: flex;
    align-items: stretch;
    padding: 1.8mm 3.2mm;
  }}

  .qc-cell {{
    flex: 1;
    padding-right: 2.8mm;
    margin-right: 2.8mm;
    border-right: 0.5pt solid #EAE3D5;
  }}

  .qc-cell-last {{
    flex: 0.52;
    padding-right: 0;
    margin-right: 0;
    border-right: none;
  }}

  .qc-label {{
    display: block;
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 5.9pt;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 0.3mm;
  }}

  .qc-val {{
    display: block;
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.4pt;
    font-weight: 500;
    color: #1F2937;
    line-height: 1.2;
  }}

  .qc-verse {{
    border-top: 0.5pt solid #E6DFD1;
    padding: 1.5mm 3.2mm;
    font-size: 8.1pt;
    line-height: 1.32;
    color: #334155;
  }}

  .qc-verse-ref {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7pt;
    font-weight: 700;
    letter-spacing: 0.04em;
    margin-right: 1.5mm;
  }}

  .qc-verse-txt {{
    font-family: "Bitstream Charter", "Georgia", serif;
    font-style: italic;
  }}

  /* INTRO & DROP CAP */
  .chapter-intro {{
    margin-bottom: 2.6mm;
  }}

  .lead-p {{
    font-size: 9.8pt;
    line-height: 1.46;
    color: #111827;
    margin: 0 0 2.1mm 0;
    text-align: justify;
    hyphens: auto;
    clear: left;
  }}

  .dropcap {{
    float: left;
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 28pt;
    font-weight: 700;
    line-height: 0.80;
    padding-top: 2pt;
    padding-right: 2.4pt;
    padding-bottom: 0.8pt;
  }}

  .dropcap-inline {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 15.5pt;
    font-weight: 700;
    line-height: 0.9;
    padding-right: 0.5pt;
  }}

  .body-p {{
    margin: 0 0 2.1mm 0;
    text-align: justify;
    hyphens: auto;
    orphans: 3;
    widows: 3;
  }}

  .sec-title {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8.6pt;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    border-bottom: 0.8pt solid #E5E7EB;
    padding-bottom: 1mm;
    margin: 3.6mm 0 2mm 0;
    break-after: avoid;
    bookmark-level: 3;
  }}

  .act-title {{
    font-family: "Bitstream Charter", "Georgia", serif;
    font-size: 10.4pt;
    font-weight: 700;
    color: #1E293B;
    margin: 2.8mm 0 1.3mm 0;
    break-after: avoid;
  }}

  .ed-list {{
    margin: 1mm 0 2.2mm 0;
    padding-left: 5mm;
  }}

  .ed-list li {{
    margin-bottom: 1.2mm;
    text-align: justify;
    hyphens: auto;
  }}

  /* ===== STUDY CALLOUT (3. PAUSA PARA ENTENDIMENTO) ===== */
  .callout-study {{
    background: #FDFBF5;
    border: 0.6pt solid #E8E0CE;
    border-top: 2.2pt solid #3730A3;
    border-radius: 4pt;
    padding: 3mm 4.4mm 2.4mm 4.4mm;
    margin: 3.4mm 0;
  }}

  .study-title {{
    border-bottom: none;
    margin-top: 0;
    margin-bottom: 1.4mm;
    padding-bottom: 0;
    break-after: avoid;
  }}

  .study-lead {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8.2pt;
    font-weight: 700;
    color: #334155;
    margin: 0 0 2mm 0;
    break-after: avoid;
  }}

  .study-item {{
    display: flex;
    align-items: flex-start;
    margin-bottom: 1.8mm;
    break-inside: avoid;
  }}

  .study-item:last-child {{
    margin-bottom: 0;
  }}

  .study-badge {{
    display: inline-block;
    width: 4.4mm;
    height: 4.4mm;
    line-height: 4.4mm;
    text-align: center;
    border-radius: 50%;
    color: #FFFFFF;
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 6.7pt;
    font-weight: 700;
    flex-shrink: 0;
    margin-top: 1.5pt;
    margin-right: 2.5mm;
  }}

  .study-item-text {{
    flex: 1;
    font-size: 9.2pt;
    line-height: 1.42;
    text-align: justify;
    hyphens: auto;
  }}

  .study-prose {{
    font-size: 9.2pt;
    line-height: 1.42;
    text-align: justify;
    hyphens: auto;
    margin: 0 0 1.6mm 0;
  }}

  /* ===== NARRATIVE BRIDGE (O GANCHO) ===== */
  .gancho-strip {{
    margin: 2.8mm 0 2mm 0;
    padding: 2.2mm 0;
    border-top: 0.7pt solid #CBD5E1;
    border-bottom: 0.7pt solid #CBD5E1;
    break-inside: avoid;
  }}

  .gancho-eyebrow {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7pt;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 1.2mm;
  }}

  .gancho-text {{
    font-size: 9.7pt;
    font-style: italic;
    line-height: 1.48;
    color: #334155;
    margin: 0;
    text-align: justify;
    hyphens: auto;
  }}

  /* ===== CLOSING TAKEAWAY (5. LIÇÃO PARA HOJE) ===== */
  .callout-lesson {{
    border-top: 2.5pt solid #3730A3;
    border-radius: 4pt;
    padding: 3.8mm 5mm 3.5mm 5mm;
    margin: 4mm 0 1mm 0;
    break-inside: avoid;
  }}

  .lesson-title {{
    border-bottom: none;
    margin-top: 0;
    margin-bottom: 1.8mm;
    padding-bottom: 0;
    break-after: avoid;
  }}

  .lesson-headline {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 12.2pt;
    font-weight: 700;
    line-height: 1.3;
    margin: 0 0 2mm 0;
  }}

  .lesson-body {{
    font-size: 9.8pt;
    line-height: 1.48;
    color: #1F2937;
    margin: 0 0 2mm 0;
    text-align: justify;
    hyphens: auto;
  }}

  .lesson-body:last-child {{
    margin-bottom: 0;
  }}

  /* ===== 6. COLOPHON PAGE ===== */
  .colophon-page {{
    page: colophon;
    width: 210mm;
    height: 297mm;
    background: #FAF3E1;
    padding: 16mm;
    page-break-before: always;
  }}

  .colophon-frame {{
    width: 100%;
    height: 100%;
    border: 1.1pt solid #D4BC8B;
    outline: 0.45pt solid #E5D4B3;
    outline-offset: -5pt;
    padding: 36mm 24mm 24mm 24mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    text-align: center;
  }}

  .colophon-ornament {{
    font-family: "EB Garamond 12", serif;
    font-size: 20pt;
    color: #C49A45;
    letter-spacing: 0.3em;
    margin-bottom: 6mm;
  }}

  .colophon-quote {{
    font-family: "EB Garamond 12", "EB Garamond", serif;
    font-size: 16pt;
    font-style: italic;
    line-height: 1.48;
    color: #1E293B;
    max-width: 125mm;
    margin: 0 auto 6mm auto;
  }}

  .colophon-sub {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 8.2pt;
    font-weight: 600;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #9A6B2F;
  }}

  .colophon-stats {{
    display: flex;
    justify-content: center;
    gap: 10mm;
    border-top: 0.6pt solid #DFD2B8;
    border-bottom: 0.6pt solid #DFD2B8;
    padding: 5mm 8mm;
    margin: 8mm 0;
  }}

  .cs-num {{
    font-family: "EB Garamond 12", serif;
    font-size: 20pt;
    font-weight: 700;
    color: #1E293B;
    line-height: 1.1;
  }}

  .cs-lbl {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7pt;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6B6458;
  }}

  .colophon-meta {{
    font-family: "Inter", "DejaVu Sans", sans-serif;
    font-size: 7.8pt;
    line-height: 1.65;
    color: #5C5549;
    max-width: 120mm;
  }}
</style>
</head>
<body>
  <!-- 1. CAPA -->
  <section class="cover-page">
    <div class="cover-frame">
      <div>
        <div class="cover-eyebrow">Edição Editorial Revisada · 66 Livros</div>
        <h1 class="cover-title">GUIA PANORÂMICO<br/>DAS ESCRITURAS</h1>
        <div class="cover-rule"></div>
        <p class="cover-subtitle">{html.escape(book["subtitle"])}</p>
      </div>
      <div class="cover-art">
        <img src="{cover_uri}" alt="Capa Guia Panorâmico das Escrituras" />
      </div>
      <div class="cover-groups">{html.escape(group_pills)}</div>
      <div>
        <div class="cover-author-label">Desenvolvido por</div>
        <div class="cover-author">{html.escape(book["author"])}</div>
      </div>
    </div>
  </section>

  <!-- 2. COMO USAR ESTE GUIA -->
  <section class="front-page">
    <div class="front-eyebrow">Apresentação Editorial</div>
    <h1 class="front-title">Como Usar Este Guia</h1>
    <p class="front-intro">
      A Bíblia não é uma coletânea solta de frases morais, mas uma única grande narrativa construída ao longo de milênios por dezenas de autores. Este guia foi desenhado para oferecer a você o mapa completo — de Gênesis a Apocalipse — unindo rigor histórico, clareza narrativa e aplicação prática para a vida real.
    </p>

    <div class="front-subhead">O Método em 5 Etapas por Livro</div>
    <div class="method-grid">
      <div class="method-row">
        <div class="method-num">01</div>
        <div class="method-body"><strong>O Cenário</strong> — Quem escreveu, em qual momento da história, para quem e qual crise ou esperança deu origem ao livro.</div>
      </div>
      <div class="method-row">
        <div class="method-num">02</div>
        <div class="method-body"><strong>A Narrativa Passo a Passo</strong> — O enredo dividido em <em>Atos</em>, acompanhando a progressão dos capítulos sem perder o fio da meada.</div>
      </div>
      <div class="method-row">
        <div class="method-num">03</div>
        <div class="method-body"><strong>Pausa para Entendimento</strong> — Explicação clara dos conceitos, símbolos e perguntas difíceis que costumam travar a leitura.</div>
      </div>
      <div class="method-row">
        <div class="method-num">04</div>
        <div class="method-body"><strong>Conclusão e Conexão</strong> — Como o livro se encaixa no plano maior das Escrituras e o <em>Gancho</em> que prepara o terreno para o próximo capítulo.</div>
      </div>
      <div class="method-row">
        <div class="method-num">05</div>
        <div class="method-body"><strong>Lição para Hoje</strong> — Uma síntese direta e contemporânea para transformar conhecimento bíblico em prática diária.</div>
      </div>
    </div>

    <div class="front-subhead">Mapa Cromático dos 7 Blocos Bíblicos</div>
    <div class="legend-grid">
      {"".join(color_legend_items)}
    </div>

    <div class="front-credits">
      <strong>Guia Panorâmico das Escrituras</strong> · {html.escape(book["edition"])}<br/>
      Autoria e organização: <strong>{html.escape(book["author"])}</strong> · 66 livros canônicos + Interlúdio intertestamentário · 66 ilustrações originais.
    </div>
  </section>

  <!-- 3. SUMÁRIO -->
  <section class="toc-page">
    <div class="toc-header">
      <h1>Sumário</h1>
      <p>7 partes, 66 livros bíblicos e o Interlúdio intertestamentário — clique em qualquer parte ou livro para navegar.</p>
    </div>
    <div class="toc-columns">
      {"".join(toc_blocks)}
    </div>
  </section>

  <!-- 4. PARTES E CAPÍTULOS -->
  {"".join(content_html)}

  <!-- 5. COLOFÃO -->
  <section class="colophon-page">
    <div class="colophon-frame">
      <div>
        <div class="colophon-ornament">✦ &nbsp; ✦ &nbsp; ✦</div>
        <p class="colophon-quote">“De Gênesis ao Apocalipse, uma só história: o Deus que criou o jardim, entrou na história para nos resgatar e prometeu fazer novas todas as coisas.”</p>
        <div class="colophon-sub">Fim do Guia Panorâmico das Escrituras</div>
      </div>
      <div class="colophon-stats">
        <div>
          <div class="cs-num">66</div>
          <div class="cs-lbl">Livros Canônicos</div>
        </div>
        <div>
          <div class="cs-num">7</div>
          <div class="cs-lbl">Grandes Blocos</div>
        </div>
        <div>
          <div class="cs-num">66</div>
          <div class="cs-lbl">Ilustrações</div>
        </div>
      </div>
      <div class="colophon-meta">
        <strong>COLOFÃO</strong><br/>
        <strong>Guia Panorâmico das Escrituras</strong> — {html.escape(book["edition"])}<br/>
        Desenvolvido por <strong>{html.escape(book["author"])}</strong><br/>
        Composto em <em>EB Garamond</em> (títulos), <em>Bitstream Charter</em> (corpo editorial) e <em>Inter</em> (sinalização e fichas técnicas).<br/>
        Formato A4 Editorial · Português do Brasil.
      </div>
    </div>
  </section>
</body>
</html>
'''

def main():
    with open(BOOK_JSON, encoding="utf-8") as f:
        book = json.load(f)
    html_str = build_html(book)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_str)
    print(f"Wrote HTML v2 -> {OUT_HTML} ({len(html_str):,} chars)")
    doc = weasyprint.HTML(OUT_HTML, base_url=ROOT).render()
    print(f"Rendered PDF v2: {len(doc.pages)} pages")
    doc.write_pdf(OUT_PDF)
    size_mb = os.path.getsize(OUT_PDF) / (1024 * 1024)
    print(f"Saved Editorial PDF v2 -> {OUT_PDF} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    main()
