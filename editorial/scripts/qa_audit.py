#!/usr/bin/env python3
"""
QA Audit & Canonical Compiler for Guia Panorâmico das Escrituras.
Reads all 65 chapter JSON files, verifies canonical completeness, PT-BR quality,
Section 3 unpacking, word counts, and compiles data/book.json.
"""
import os, re, json, sys

ROOT = "/home/antigravity/projeto-biblia"
CH_DIR = os.path.join(ROOT, "data", "chapters")
IMG_DIR = os.path.join(ROOT, "assets", "images")
OUT_BOOK = os.path.join(ROOT, "data", "book.json")

CANONICAL_ORDER = [
    ("01_genesis.json", "LIVRO 01", "01"),
    ("02_exodo.json", "LIVRO 02", "02"),
    ("03_levitico.json", "LIVRO 03", "03"),
    ("04_numeros.json", "LIVRO 04", "04"),
    ("05_deuteronomio.json", "LIVRO 05", "05"),
    ("06_josue.json", "LIVRO 06", "06"),
    ("07_juizes.json", "LIVRO 07", "07"),
    ("08_rute.json", "LIVRO 08", "08"),
    ("09_1_samuel.json", "LIVRO 09", "09"),
    ("10_2_samuel.json", "LIVRO 10", "10"),
    ("11_1_reis.json", "LIVRO 11", "11"),
    ("12_2_reis.json", "LIVRO 12", "12"),
    ("13_1_cronicas.json", "LIVRO 13", "13"),
    ("14_2_cronicas.json", "LIVRO 14", "14"),
    ("15_esdras.json", "LIVRO 15", "15"),
    ("16_neemias.json", "LIVRO 16", "16"),
    ("17_ester.json", "LIVRO 17", "17"),
    ("18_jo.json", "LIVRO 18", "18"),
    ("19_salmos.json", "LIVRO 19", "19"),
    ("20_proverbios.json", "LIVRO 20", "20"),
    ("21_eclesiastes.json", "LIVRO 21", "21"),
    ("22_cantico_dos_canticos.json", "LIVRO 22", "22"),
    ("23_isaias.json", "LIVRO 23", "23"),
    ("24_jeremias.json", "LIVRO 24", "24"),
    ("25_lamentacoes.json", "LIVRO 25", "25"),
    ("26_ezequiel.json", "LIVRO 26", "26"),
    ("27_daniel.json", "LIVRO 27", "27"),
    ("28_oseias.json", "LIVRO 28", "28"),
    ("29_joel.json", "LIVRO 29", "29"),
    ("30_amos.json", "LIVRO 30", "30"),
    ("31_obadias.json", "LIVRO 31", "31"),
    ("32_jonas.json", "LIVRO 32", "32"),
    ("33_miqueias.json", "LIVRO 33", "33"),
    ("34_naum.json", "LIVRO 34", "34"),
    ("35_habacuque.json", "LIVRO 35", "35"),
    ("36_sofonias.json", "LIVRO 36", "36"),
    ("37_ageu.json", "LIVRO 37", "37"),
    ("38_zacarias.json", "LIVRO 38", "38"),
    ("39_malaquias.json", "LIVRO 39", "39"),
    ("40_ponte_do_antigo_para_o_novo_testamento.json", "INTERLÚDIO", "—"),
    ("41_mateus.json", "LIVRO 40", "40"),
    ("42_marcos.json", "LIVRO 41", "41"),
    ("43_lucas.json", "LIVRO 42", "42"),
    ("44_joao.json", "LIVRO 43", "43"),
    ("45_atos_dos_apostolos.json", "LIVRO 44", "44"),
    ("46_romanos.json", "LIVRO 45", "45"),
    ("47_1_corintios.json", "LIVRO 46", "46"),
    ("48_2_corintios.json", "LIVRO 47", "47"),
    ("49_galatas.json", "LIVRO 48", "48"),
    ("50_efesios.json", "LIVRO 49", "49"),
    ("51_filipenses.json", "LIVRO 50", "50"),
    ("52_colossenses.json", "LIVRO 51", "51"),
    ("53_1_tessalonicenses.json", "LIVRO 52", "52"),
    ("54_2_tessalonicenses.json", "LIVRO 53", "53"),
    ("55_timoteo.json", "LIVRO 54", "54"),
    ("55b_2_timoteo.json", "LIVRO 55", "55"),
    ("56_tito.json", "LIVRO 56", "56"),
    ("57_filemon.json", "LIVRO 57", "57"),
    ("58_hebreus.json", "LIVRO 58", "58"),
    ("59_tiago.json", "LIVRO 59", "59"),
    ("60_1_pedro.json", "LIVRO 60", "60"),
    ("61_2_pedro.json", "LIVRO 61", "61"),
    ("62_1_joao.json", "LIVRO 62", "62"),
    ("63_2_joao_3_joao_judas.json", "LIVROS 63–65", "63–65"),
    ("64_apocalipse.json", "LIVRO 66", "66"),
]

PTPT_CHECKS = [
    ("está/estão/estava + a + inf", r'\b(?:está|estão|estava|estavam|fica|ficou|veio|vê|estamos)\s+a\s+(?:fazer|dizer|ver|tentar|vencer|descer|subir|cair|morrer|viver|lutar|sofrer|esperar|trabalhar|construir|olhar|falar|cantar|chorar|correr|andar|pensar|usar|criar|destruir|governar|reinar|seguir|buscar|acontecer|pedir|fugir|matar|adorar|pecar|gritar|clamar|rejeitar|preparar|entrar|sair|voltar|esgotar|ensinar|ser|ostentar|enfrentar)\b'),
    ("câmara (câmera)", r'\bcâmara\b'),
    ("bebé", r'\bbebé\b'),
    ("connosco", r'\bconnosco\b'),
    ("facto", r'\bfacto\b'),
    ("contacto", r'\bcontacto\b'),
    ("polémic*", r'\bpolémic\w*\b'),
    ("económ*", r'\beconóm\w*\b'),
    ("génio", r'\bgénio\b'),
    ("demónio", r'\bdemónio\b'),
    ("crónica", r'\bcrónica\b'),
    ("bónus", r'\bbónus\b'),
    ("Porque é que", r'\bporque é que\b'),
    ("Filemon (em vez de Filemom)", r'\bfilemon\b'),
]

def main():
    chapters = []
    issues = []
    ptpt_hits = []
    total_words = 0

    for seq, (fname, label, toc_num) in enumerate(CANONICAL_ORDER, 1):
        path = os.path.join(CH_DIR, fname)
        if not os.path.exists(path):
            issues.append(f"MISSING FILE: {fname}")
            continue
        with open(path, encoding="utf-8") as f:
            ch = json.load(f)

        # Verify image exists
        img_path = os.path.join(IMG_DIR, ch["image"])
        if not os.path.exists(img_path):
            issues.append(f"{fname}: missing image {ch['image']}")

        # Check title fixes
        if fname == "55_timoteo.json" and ch["title"] != "1 TIMÓTEO":
            issues.append(f"{fname}: title is '{ch['title']}', expected '1 TIMÓTEO'")
        if fname == "57_filemon.json" and ch["title"] != "FILEMOM":
            issues.append(f"{fname}: title is '{ch['title']}', expected 'FILEMOM'")

        blocks = ch.get("blocks", [])
        full_text = "\n".join(b["text"] for b in blocks)
        words = len(re.findall(r'\w+', full_text))
        total_words += words
        if words < 750:
            issues.append(f"{fname}: suspiciously low word count ({words})")

        # Check H2 count
        h2s = [b["text"] for b in blocks if b["type"] == "heading2"]
        if len(h2s) != 5:
            issues.append(f"{fname}: expected 5 heading2, found {len(h2s)}: {h2s}")

        # Check Section 3 not squished & no manual numbering prefix in numbered blocks
        for i, b in enumerate(blocks):
            if b["type"] == "heading2" and "PAUSA PARA ENTENDIMENTO" in b["text"]:
                sub = []
                j = i + 1
                while j < len(blocks) and blocks[j]["type"] != "heading2":
                    sub.append(blocks[j])
                    j += 1
                if len(sub) == 1 and ("1." in sub[0]["text"] and "2." in sub[0]["text"]):
                    issues.append(f"{fname}: Section 3 still squished into 1 paragraph!")
                elif any(re.search(r'\*\*1\.\s+.*\*\*2\.\s+', x["text"]) for x in sub):
                    issues.append(f"{fname}: Section 3 still has squished numbered items!")
            if b["type"] == "numbered" and re.match(r'^(\*\*)?\d+\.\s+', b["text"]):
                issues.append(f"{fname}: numbered block has hardcoded prefix: {b['text'][:60]}")

        # Check PT-PT leftovers
        for pname, pat in PTPT_CHECKS:
            for m in re.finditer(pat, full_text, re.I):
                ctx = full_text[max(0, m.start()-30):min(len(full_text), m.end()+30)].replace("\n", " ")
                ptpt_hits.append((fname, pname, m.group(0), ctx))

        chapters.append({
            "id": f"cap-{seq:02d}",
            "seq": seq,
            "source_file": fname,
            "label": label,
            "toc_num": toc_num,
            "group": ch["group"],
            "title": ch["title"],
            "is_interlude": bool(ch.get("is_interlude", False)),
            "image": ch["image"],
            "bg_color": ch["bg_color"],
            "accent_color": ch["accent_color"],
            "word_count": words,
            "blocks": blocks,
        })

    book = {
        "title": "Guia Panorâmico das Escrituras",
        "subtitle": "Síntese estruturada de todos os 66 livros bíblicos",
        "edition": "Edição Revisada e Completa (PT-BR)",
        "author": "Alexandre de Sá",
        "cover_image": "image1.jpg",
        "total_chapters": len(chapters),
        "total_canonical_books": 66,
        "total_words": total_words,
        "chapters": chapters,
    }
    with open(OUT_BOOK, "w", encoding="utf-8") as f:
        json.dump(book, f, ensure_ascii=False, indent=2)

    print(f"Compiled {len(chapters)} chapters ({total_words:,} words) -> {OUT_BOOK}")
    print(f"Structural issues: {len(issues)}")
    for iss in issues:
        print("  [ISSUE]", iss)
    print(f"PT-PT pattern hits: {len(ptpt_hits)}")
    for fn, pn, hit, ctx in ptpt_hits[:40]:
        print(f"  [PT-PT] {fn} ({pn}): '{hit}' -> ...{ctx}...")
    if len(ptpt_hits) > 40:
        print(f"  ... and {len(ptpt_hits)-40} more")

    sys.exit(1 if issues else 0)

if __name__ == "__main__":
    main()
