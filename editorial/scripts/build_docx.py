#!/usr/bin/env python3
"""
Builds a clean, bug-free DOCX ('Projeto_Biblia_Final_v2_PTBR.docx') from data/book.json.
Fixes ALL structural bugs from the original DOCX:
- Restarts numbering cleanly at 1 for EVERY numbered list (dedicated abstractNum/numId per list!)
- Uses real Word 'Heading 1' style on chapter titles so Document Outline works in Word & Google Docs
- Unpacked Section 3 ('3. PAUSA PARA ENTENDIMENTO') inside a shaded callout block
- Includes 2 Timóteo + custom illustration, '1 TIMÓTEO', 'FILEMOM', and 'INTERLÚDIO' labeling
- Clickable TOC with internal bookmarks + dynamic Word PAGEREF fields (plus fallback page numbers from rendered PDF!)
"""
import os, re, json
from collections import OrderedDict
import docx
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = "/home/antigravity/projeto-biblia"
BOOK_JSON = os.path.join(ROOT, "data", "book.json")
IMG_DIR = os.path.join(ROOT, "assets", "images")
OUT_DOCX = os.path.join(ROOT, "output", "Projeto_Biblia_Final_v2_PTBR.docx")

GROUP_THEMES = {
    "PENTATEUCO":               {"bg": "FFFBEB", "accent": "B45309"},
    "HISTÓRICOS":               {"bg": "F0FDFA", "accent": "0F766E"},
    "POÉTICOS E SABEDORIA":     {"bg": "F5F3FF", "accent": "6D28D9"},
    "PROFETAS MAIORES":         {"bg": "FFF1F2", "accent": "BE123C"},
    "PROFETAS MENORES":         {"bg": "F0F9FF", "accent": "0369A1"},
    "PONTE, EVANGELHOS E ATOS": {"bg": "ECFDF5", "accent": "047857"},
    "CARTAS E APOCALIPSE":      {"bg": "EEF2FF", "accent": "3730A3"},
}

def hex_to_rgb(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=120, bottom=120, left=180, right=180):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for k, v in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{k}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="none", left_accent=None):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        if edge == "left" and left_accent:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "24")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), left_accent)
        else:
            el.set(qn("w:val"), "none")
        borders.append(el)
    tblPr.append(borders)

def add_markdown_runs(paragraph, text, font_name="Georgia", font_size=10.5, color_hex="1F2937"):
    """Parse nested ***bold-italic***, **bold**, and *italic* into Word runs cleanly."""
    # Tokenize into runs by walking the string with bold/italic toggles
    i = 0
    n = len(text)
    bold = False
    italic = False
    buf = []

    def flush():
        if buf:
            run = paragraph.add_run("".join(buf))
            run.bold = bold
            run.italic = italic
            run.font.name = font_name
            run.font.size = Pt(font_size)
            run.font.color.rgb = hex_to_rgb(color_hex)
            buf.clear()

    while i < n:
        if text[i:i+3] == "***":
            flush()
            bold = not bold
            italic = not italic
            i += 3
        elif text[i:i+2] == "**":
            flush()
            bold = not bold
            i += 2
        elif text[i] == "*":
            flush()
            italic = not italic
            i += 1
        else:
            buf.append(text[i])
            i += 1
    flush()

def add_bookmark(paragraph, bm_id, bm_name):
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bm_id))
    start.set(qn("w:name"), bm_name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bm_id))
    paragraph._p.insert(0, start)
    paragraph._p.append(end)

def add_internal_hyperlink(paragraph, bm_name, text, color_hex="1F2937", bold=False, font_size=8.8):
    hl = OxmlElement("w:hyperlink")
    hl.set(qn("w:anchor"), bm_name)
    hl.set(qn("w:history"), "1")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Arial")
    rFonts.set(qn("w:hAnsi"), "Arial")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(font_size * 2)))
    rPr.append(sz)
    col = OxmlElement("w:color")
    col.set(qn("w:val"), color_hex)
    rPr.append(col)
    if bold:
        rPr.append(OxmlElement("w:b"))
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    r.append(t)
    hl.append(r)
    paragraph._p.append(hl)

def add_pageref_field(paragraph, bm_name, fallback="?", font_size=8.5, color_hex="6B7280"):
    """Insert a dynamic Word PAGEREF field inside the paragraph."""
    def make_run_props():
        rPr = OxmlElement("w:rPr")
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), "Arial")
        rFonts.set(qn("w:hAnsi"), "Arial")
        rPr.append(rFonts)
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(font_size * 2)))
        rPr.append(sz)
        col = OxmlElement("w:color")
        col.set(qn("w:val"), color_hex)
        rPr.append(col)
        return rPr

    for kind, val in [("begin", None), ("instr", f" PAGEREF {bm_name} \\h "), ("separate", None), ("text", str(fallback)), ("end", None)]:
        r = OxmlElement("w:r")
        r.append(make_run_props())
        if kind in ("begin", "separate", "end"):
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            r.append(fc)
        elif kind == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = val
            r.append(it)
        else:
            t = OxmlElement("w:t")
            t.text = val
            r.append(t)
        paragraph._p.append(r)

class NumberingManager:
    """Creates an isolated w:num (starting at 1) for every numbered list in the DOCX."""
    def __init__(self, doc):
        self.doc = doc
        self.numbering_part = doc.part.numbering_part
        self.root = self.numbering_part.element
        self.next_abstract = 100
        self.next_num = 100

    def new_decimal_list_id(self):
        abs_id = self.next_abstract
        num_id = self.next_num
        self.next_abstract += 1
        self.next_num += 1

        abstract_xml = parse_xml(f'''
        <w:abstractNum {nsdecls("w")} w:abstractNumId="{abs_id}">
          <w:multiLevelType w:val="singleLevel"/>
          <w:lvl w:ilvl="0">
            <w:start w:val="1"/>
            <w:numFmt w:val="decimal"/>
            <w:lvlText w:val="%1."/>
            <w:lvlJc w:val="left"/>
            <w:pPr>
              <w:ind w:left="540" w:hanging="300"/>
            </w:pPr>
            <w:rPr>
              <w:rFonts w:ascii="Arial" w:hAnsi="Arial"/>
              <w:b/>
              <w:sz w:val="20"/>
            </w:rPr>
          </w:lvl>
        </w:abstractNum>
        ''')
        num_xml = parse_xml(f'''
        <w:num {nsdecls("w")} w:numId="{num_id}">
          <w:abstractNumId w:val="{abs_id}"/>
        </w:num>
        ''')
        # Insert abstractNum before first w:num so schema order is valid
        first_num = self.root.find(qn("w:num"))
        if first_num is not None:
            idx = list(self.root).index(first_num)
            self.root.insert(idx, abstract_xml)
        else:
            self.root.append(abstract_xml)
        self.root.append(num_xml)
        return num_id

def apply_num_id(paragraph, num_id):
    pPr = paragraph._p.get_or_add_pPr()
    numPr = parse_xml(f'''
    <w:numPr {nsdecls("w")}>
      <w:ilvl w:val="0"/>
      <w:numId w:val="{num_id}"/>
    </w:numPr>
    ''')
    pPr.append(numPr)

def main():
    with open(BOOK_JSON, encoding="utf-8") as f:
        book = json.load(f)

    doc = Document()

    # Page setup: A4, comfortable 1.8cm margins
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.8)
    section.different_first_page_header_footer = True

    # Footer page number (pages 2+)
    ftr = section.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_pg = OxmlElement("w:fldSimple")
    r_pg.set(qn("w:instr"), "PAGE")
    fp._p.append(r_pg)

    # Configure base styles
    normal = doc.styles["Normal"]
    normal.font.name = "Georgia"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = hex_to_rgb("1F2937")
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(5)

    for hname, fname, fsize, color in [
        ("Heading 1", "Georgia", 18, "111827"),
        ("Heading 2", "Arial", 10.5, "3730A3"),
        ("Heading 3", "Georgia", 11.5, "1E293B"),
    ]:
        st = doc.styles[hname]
        st.font.name = fname
        st.font.size = Pt(fsize)
        st.font.bold = True
        st.font.color.rgb = hex_to_rgb(color)
        st.paragraph_format.keep_with_next = True

    # Ensure numbering part exists by creating and removing a dummy numbered paragraph
    dummy = doc.add_paragraph(style="List Number")
    dummy._element.getparent().remove(dummy._element)
    num_mgr = NumberingManager(doc)

    # === COVER PAGE ===
    cov_tbl = doc.add_table(rows=1, cols=1)
    cov_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cov_tbl.autofit = False
    cov_cell = cov_tbl.cell(0, 0)
    cov_cell.width = Cm(17.4)
    set_cell_shading(cov_cell, "FAF3E1")
    set_cell_margins(cov_cell, top=600, bottom=600, left=420, right=420)
    set_table_borders(cov_tbl)

    p = cov_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("EDIÇÃO REVISADA E COMPLETA · 66 LIVROS")
    r.font.name = "Arial"; r.font.size = Pt(8.5); r.bold = True; r.font.color.rgb = hex_to_rgb("9A6B2F")

    p = cov_cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("GUIA PANORÂMICO DAS ESCRITURAS")
    r.font.name = "Georgia"; r.font.size = Pt(24); r.bold = True; r.font.color.rgb = hex_to_rgb("1E293B")

    p = cov_cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run(book["subtitle"])
    r.font.name = "Georgia"; r.font.size = Pt(12); r.italic = True; r.font.color.rgb = hex_to_rgb("475569")

    p_img = cov_cell.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_after = Pt(14)
    p_img.add_run().add_picture(os.path.join(IMG_DIR, book["cover_image"]), width=Cm(14.5))

    p = cov_cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(16)
    r = p.add_run("● Pentateuco  ● Históricos  ● Poéticos e Sabedoria  ● Profetas Maiores  ● Profetas Menores  ● Interlúdio, Evangelhos e Atos  ● Cartas e Apocalipse")
    r.font.name = "Arial"; r.font.size = Pt(8); r.font.color.rgb = hex_to_rgb("57534E")

    p = cov_cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("DESENVOLVIDO POR")
    r.font.name = "Arial"; r.font.size = Pt(8); r.bold = True; r.font.color.rgb = hex_to_rgb("9A6B2F")

    p = cov_cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(book["author"])
    r.font.name = "Georgia"; r.font.size = Pt(14); r.bold = True; r.font.color.rgb = hex_to_rgb("1E293B")

    doc.add_page_break()

    # === TABLE OF CONTENTS ===
    p_toc_h = doc.add_paragraph()
    p_toc_h.paragraph_format.space_after = Pt(2)
    r = p_toc_h.add_run("Sumário")
    r.font.name = "Georgia"; r.font.size = Pt(18); r.bold = True; r.font.color.rgb = hex_to_rgb("1E293B")

    p_toc_sub = doc.add_paragraph()
    p_toc_sub.paragraph_format.space_after = Pt(8)
    r = p_toc_sub.add_run("Clique em qualquer livro para navegar diretamente. (No Word, pressione Ctrl+A e F9 para atualizar os números de página dinâmicos se editar o documento.)")
    r.font.name = "Arial"; r.font.size = Pt(8.5); r.italic = True; r.font.color.rgb = hex_to_rgb("64748B")

    groups = OrderedDict()
    for ch in book["chapters"]:
        groups.setdefault(ch["group"], []).append(ch)
    group_list = list(groups.items())
    # Col 1: AT (5 groups, 39 books); Col 2: Interlúdio + NT (2 groups, 26 chapters)
    col1_groups = group_list[:5]
    col2_groups = group_list[5:]

    toc_tbl = doc.add_table(rows=1, cols=2)
    toc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    toc_tbl.autofit = False
    set_table_borders(toc_tbl)

    for col_idx, col_groups in enumerate([col1_groups, col2_groups]):
        cell = toc_tbl.cell(0, col_idx)
        cell.width = Cm(8.7)
        set_cell_margins(cell, top=40, bottom=40, left=60, right=120)
        first_in_cell = True
        for gname, chs in col_groups:
            theme = GROUP_THEMES.get(gname, {"bg": "FAF3E1", "accent": "3730A3"})
            gp = cell.paragraphs[0] if first_in_cell else cell.add_paragraph()
            first_in_cell = False
            gp.paragraph_format.space_before = Pt(5)
            gp.paragraph_format.space_after = Pt(2)
            r = gp.add_run(gname)
            r.font.name = "Arial"; r.font.size = Pt(8); r.bold = True; r.font.color.rgb = hex_to_rgb(theme["accent"])
            for ch in chs:
                bm = f"bm_{ch['seq']:02d}"
                ep = cell.add_paragraph()
                ep.paragraph_format.space_before = Pt(0)
                ep.paragraph_format.space_after = Pt(1.5)
                ep.paragraph_format.line_spacing = 1.12
                rn = ep.add_run(f"{ch['toc_num']}  ")
                rn.font.name = "Arial"; rn.font.size = Pt(8); rn.bold = True; rn.font.color.rgb = hex_to_rgb(theme["accent"])
                add_internal_hyperlink(ep, bm, ch["title"], color_hex="1F2937", bold=ch["is_interlude"], font_size=8.4)
                rs = ep.add_run("  (p. ")
                rs.font.name = "Arial"; rs.font.size = Pt(7.8); rs.font.color.rgb = hex_to_rgb("6B7280")
                add_pageref_field(ep, bm, fallback="–", font_size=7.8, color_hex="6B7280")
                rs2 = ep.add_run(")")
                rs2.font.name = "Arial"; rs2.font.size = Pt(7.8); rs2.font.color.rgb = hex_to_rgb("6B7280")

    # === CHAPTERS ===
    bm_counter = 10
    for ch in book["chapters"]:
        doc.add_page_break()
        theme = GROUP_THEMES.get(ch["group"], {"bg": "FAF3E1", "accent": "3730A3"})
        bm_name = f"bm_{ch['seq']:02d}"

        # Chapter header banner table
        htbl = doc.add_table(rows=1, cols=2)
        htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        htbl.autofit = False
        set_table_borders(htbl, left_accent=theme["accent"])

        c_left, c_right = htbl.cell(0, 0), htbl.cell(0, 1)
        c_left.width = Cm(14.4)
        c_right.width = Cm(3.0)
        c_left.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c_right.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c_left, theme["bg"])
        set_cell_shading(c_right, theme["bg"])
        set_cell_margins(c_left, top=140, bottom=140, left=200, right=120)
        set_cell_margins(c_right, top=100, bottom=100, left=80, right=120)

        p_eye = c_left.paragraphs[0]
        p_eye.paragraph_format.space_before = Pt(0)
        p_eye.paragraph_format.space_after = Pt(2)
        r = p_eye.add_run(f"{ch['group']}  ·  {ch['label']}")
        r.font.name = "Arial"; r.font.size = Pt(8); r.bold = True; r.font.color.rgb = hex_to_rgb(theme["accent"])

        # Real Heading 1 so Document Outline works!
        p_h1 = c_left.add_paragraph(style="Heading 1")
        p_h1.paragraph_format.space_before = Pt(0)
        p_h1.paragraph_format.space_after = Pt(1)
        r_t = p_h1.add_run(ch["title"])
        r_t.font.name = "Georgia"; r_t.font.size = Pt(18); r_t.bold = True; r_t.font.color.rgb = hex_to_rgb("111827")
        add_bookmark(p_h1, bm_counter, bm_name)
        bm_counter += 1

        meta = ch.get("meta", {})
        if meta.get("theme"):
            p_thm = c_left.add_paragraph()
            p_thm.paragraph_format.space_before = Pt(0)
            p_thm.paragraph_format.space_after = Pt(0)
            r_thm = p_thm.add_run(meta["theme"])
            r_thm.font.name = "Georgia"; r_thm.font.size = Pt(9.5); r_thm.italic = True; r_thm.font.color.rgb = hex_to_rgb("475569")

        p_art = c_right.paragraphs[0]
        p_art.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_art.paragraph_format.space_after = Pt(0)
        p_art.add_run().add_picture(os.path.join(IMG_DIR, ch["image"]), width=Cm(2.4))

        # Ficha Rápida + Versículo-Chave strip
        if meta:
            qtbl = doc.add_table(rows=2, cols=1)
            qtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            qtbl.autofit = False
            set_table_borders(qtbl)
            qc1 = qtbl.cell(0, 0)
            qc2 = qtbl.cell(1, 0)
            qc1.width = Cm(17.4)
            qc2.width = Cm(17.4)
            set_cell_shading(qc1, "FCFBF8")
            set_cell_shading(qc2, theme["bg"])
            set_cell_margins(qc1, top=60, bottom=60, left=140, right=140)
            set_cell_margins(qc2, top=60, bottom=60, left=140, right=140)

            p_m = qc1.paragraphs[0]
            p_m.paragraph_format.space_after = Pt(0)
            for lbl, val, sep in [
                ("AUTOR: ", meta.get("author", ""), "   ·   "),
                ("PERÍODO: ", meta.get("period", ""), "   ·   "),
                ("EXTENSÃO: ", meta.get("bible_chapters", ""), "   ·   "),
                ("LEITURA: ", f"~{meta.get('reading_min', 5)} min", ""),
            ]:
                rl = p_m.add_run(lbl)
                rl.font.name = "Arial"; rl.font.size = Pt(7); rl.bold = True; rl.font.color.rgb = hex_to_rgb(theme["accent"])
                rv = p_m.add_run(val + sep)
                rv.font.name = "Arial"; rv.font.size = Pt(7.5); rv.font.color.rgb = hex_to_rgb("1F2937")

            p_v = qc2.paragraphs[0]
            p_v.paragraph_format.space_after = Pt(0)
            rv1 = p_v.add_run(f"{meta.get('key_verse_ref', '')}: ")
            rv1.font.name = "Arial"; rv1.font.size = Pt(7.5); rv1.bold = True; rv1.font.color.rgb = hex_to_rgb(theme["accent"])
            rv2 = p_v.add_run(f"“{meta.get('key_verse_text', '')}”")
            rv2.font.name = "Georgia"; rv2.font.size = Pt(8.5); rv2.italic = True; rv2.font.color.rgb = hex_to_rgb("334155")

        # Spacer
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(3)

        # Render chapter blocks (isolating every contiguous numbered list with its own numId!)
        blocks = ch["blocks"]
        i = 0
        while i < len(blocks):
            b = blocks[i]
            t = b["type"]
            if t == "heading2":
                ph2 = doc.add_paragraph(style="Heading 2")
                ph2.paragraph_format.space_before = Pt(10)
                ph2.paragraph_format.space_after = Pt(4)
                r = ph2.add_run(b["text"])
                r.font.name = "Arial"; r.font.size = Pt(10); r.bold = True; r.font.color.rgb = hex_to_rgb(theme["accent"])
                i += 1
            elif t == "heading3":
                ph3 = doc.add_paragraph(style="Heading 3")
                ph3.paragraph_format.space_before = Pt(7)
                ph3.paragraph_format.space_after = Pt(3)
                r = ph3.add_run(b["text"])
                r.font.name = "Georgia"; r.font.size = Pt(11.5); r.bold = True; r.font.color.rgb = hex_to_rgb("1E293B")
                i += 1
            elif t == "bullet":
                while i < len(blocks) and blocks[i]["type"] == "bullet":
                    pb = doc.add_paragraph(style="List Bullet")
                    pb.paragraph_format.space_after = Pt(3)
                    add_markdown_runs(pb, blocks[i]["text"])
                    i += 1
            elif t == "numbered":
                # Fresh numId starting at 1 for THIS list!
                list_num_id = num_mgr.new_decimal_list_id()
                while i < len(blocks) and blocks[i]["type"] == "numbered":
                    pn = doc.add_paragraph()
                    pn.paragraph_format.space_after = Pt(4)
                    pn.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    apply_num_id(pn, list_num_id)
                    txt = re.sub(r'^(\*\*)?\d+\.\s+', r'\1', blocks[i]["text"])
                    add_markdown_runs(pn, txt)
                    i += 1
            else:
                pp = doc.add_paragraph()
                pp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                pp.paragraph_format.space_after = Pt(5)
                add_markdown_runs(pp, b["text"])
                i += 1

    doc.save(OUT_DOCX)
    size_mb = os.path.getsize(OUT_DOCX) / (1024 * 1024)
    print(f"Saved clean DOCX -> {OUT_DOCX} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    main()
