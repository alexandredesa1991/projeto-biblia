#!/usr/bin/env python3
"""
Enriches data/book.json with:
- High-resolution 300-DPI-ready cover image (cover_hires.jpg)
- Verified Ficha Rápida (meta: author, period, bible_chapters, theme, key_verse_ref, key_verse_text, reading_min, running_title) for all 65 chapters
- 7 Editorial Part Openers (parts)
- Clean section heading normalization ('1. O CENÁRIO (Intro)' -> '1. O CENÁRIO')
"""
import os, json
from PIL import Image, ImageFilter

ROOT = "/home/antigravity/projeto-biblia"
BOOK_JSON = os.path.join(ROOT, "data", "book.json")
IMG_DIR = os.path.join(ROOT, "assets", "images")

# 1. Ensure high-res cover exists
src_cover = os.path.join(IMG_DIR, "image1.jpg")
dst_cover = os.path.join(IMG_DIR, "cover_hires.jpg")
if not os.path.exists(dst_cover):
    im = Image.open(src_cover).convert("RGB")
    im_hi = im.resize((2400, 1792), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=95, threshold=3))
    im_hi.save(dst_cover, "JPEG", quality=94, dpi=(300, 300))

# 2. Verified Ficha Rápida + Versículo-Chave per seq (1..65)
CHAPTER_META = {
    1:  {"author": "Moisés (tradição)", "period": "c. 1400 a.C.", "bible_chapters": "50 capítulos", "theme": "Criação, Queda e Aliança",
         "key_verse_ref": "Gênesis 50:20", "key_verse_text": "Vós intentastes o mal contra mim; porém Deus o tornou em bem, para conservar muita gente com vida."},
    2:  {"author": "Moisés (tradição)", "period": "c. 1400 a.C.", "bible_chapters": "40 capítulos", "theme": "Libertação e Lei no Sinai",
         "key_verse_ref": "Êxodo 3:14", "key_verse_text": "Disse Deus a Moisés: Eu Sou o Que Sou."},
    3:  {"author": "Moisés (tradição)", "period": "c. 1400 a.C.", "bible_chapters": "27 capítulos", "theme": "Santidade e Expiação",
         "key_verse_ref": "Levítico 19:2", "key_verse_text": "Sereis santos, porque eu, o Senhor, vosso Deus, sou santo."},
    4:  {"author": "Moisés (tradição)", "period": "c. 1400 a.C.", "bible_chapters": "36 capítulos", "theme": "Peregrinação no Deserto",
         "key_verse_ref": "Números 6:24-26", "key_verse_text": "O Senhor te abençoe e te guarde; o Senhor faça resplandecer o rosto sobre ti e te dê a paz."},
    5:  {"author": "Moisés (tradição)", "period": "c. 1400 a.C.", "bible_chapters": "34 capítulos", "theme": "Renovação da Aliança",
         "key_verse_ref": "Deuteronômio 6:4-5", "key_verse_text": "Ouve, Israel, o Senhor, nosso Deus, é o único Senhor. Amarás, pois, o Senhor, teu Deus, de todo o teu coração."},
    6:  {"author": "Josué (tradição)", "period": "c. 1400–1370 a.C.", "bible_chapters": "24 capítulos", "theme": "Conquista da Terra Prometida",
         "key_verse_ref": "Josué 1:9", "key_verse_text": "Sê forte e corajoso; não temas, nem te espantes, porque o Senhor, teu Deus, é contigo por onde quer que andares."},
    7:  {"author": "Samuel (tradição)", "period": "c. 1375–1050 a.C.", "bible_chapters": "21 capítulos", "theme": "Ciclos de Queda e Resgate",
         "key_verse_ref": "Juízes 21:25", "key_verse_text": "Naqueles dias, não havia rei em Israel; cada um fazia o que achava mais reto."},
    8:  {"author": "Samuel (tradição)", "period": "Época dos Juízes", "bible_chapters": "4 capítulos", "theme": "Lealdade e Redenção",
         "key_verse_ref": "Rute 1:16", "key_verse_text": "Aonde quer que fores, irei eu; o teu povo é o meu povo, o teu Deus é o meu Deus."},
    9:  {"author": "Samuel, Natã e Gade", "period": "c. 1100–1010 a.C.", "bible_chapters": "31 capítulos", "theme": "Do Sacerdócio à Monarquia",
         "key_verse_ref": "1 Samuel 16:7", "key_verse_text": "O homem vê o exterior, porém o Senhor, o coração."},
    10: {"author": "Natã e Gade (tradição)", "period": "c. 1010–970 a.C.", "bible_chapters": "24 capítulos", "theme": "O Reinado de Davi",
         "key_verse_ref": "2 Samuel 7:16", "key_verse_text": "A tua casa e o teu reino serão firmados para sempre diante de ti; teu trono será estabelecido para sempre."},
    11: {"author": "Jeremias (tradição)", "period": "c. 970–850 a.C.", "bible_chapters": "22 capítulos", "theme": "Glória e Divisão do Reino",
         "key_verse_ref": "1 Reis 18:21", "key_verse_text": "Até quando coxeareis entre dois pensamentos? Se o Senhor é Deus, segui-o."},
    12: {"author": "Jeremias (tradição)", "period": "c. 850–586 a.C.", "bible_chapters": "25 capítulos", "theme": "Declínio e Exílio",
         "key_verse_ref": "2 Reis 6:16", "key_verse_text": "Não temas, porque mais são os que estão conosco do que os que estão com eles."},
    13: {"author": "Esdras (tradição)", "period": "c. 450–400 a.C.", "bible_chapters": "29 capítulos", "theme": "Raízes e Adoração em Davi",
         "key_verse_ref": "1 Crônicas 29:11", "key_verse_text": "Teu, Senhor, é o poder, a grandeza, a honra, a vitória e a majestade."},
    14: {"author": "Esdras (tradição)", "period": "c. 450–400 a.C.", "bible_chapters": "36 capítulos", "theme": "O Templo e a Esperança",
         "key_verse_ref": "2 Crônicas 7:14", "key_verse_text": "Se o meu povo, que se chama pelo meu nome, se humilhar, orar e me buscar, então eu ouvirei dos céus."},
    15: {"author": "Esdras", "period": "c. 538–430 a.C.", "bible_chapters": "10 capítulos", "theme": "Retorno e Reconstrução do Templo",
         "key_verse_ref": "Esdras 7:10", "key_verse_text": "Esdras tinha disposto o coração para buscar a Lei do Senhor, e para a cumprir, e para ensinar."},
    16: {"author": "Neemias", "period": "c. 445 a.C.", "bible_chapters": "13 capítulos", "theme": "Muros Reerguidos e Reforma",
         "key_verse_ref": "Neemias 8:10", "key_verse_text": "Não vos entristeçais, porque a alegria do Senhor é a vossa força."},
    17: {"author": "Anônimo (Mardoqueu?)", "period": "c. 483–473 a.C.", "bible_chapters": "10 capítulos", "theme": "Providência nos Bastidores",
         "key_verse_ref": "Ester 4:14", "key_verse_text": "Quem sabe se para conjuntura como esta é que foste elevada a rainha?"},
    18: {"author": "Desconhecido", "period": "Época Patriarcal", "bible_chapters": "42 capítulos", "theme": "Sofrimento e Soberania de Deus",
         "key_verse_ref": "Jó 42:5", "key_verse_text": "Eu te conhecia só de ouvir, mas agora os meus olhos te veem."},
    19: {"author": "Davi e outros autores", "period": "c. 1400–400 a.C.", "bible_chapters": "150 salmos", "theme": "Oração, Lamento e Louvor",
         "key_verse_ref": "Salmos 23:1", "key_verse_text": "O Senhor é o meu pastor; nada me faltará."},
    20: {"author": "Salomão (principal)", "period": "c. 970 a.C.", "bible_chapters": "31 capítulos", "theme": "Sabedoria para a Vida Prática",
         "key_verse_ref": "Provérbios 1:7", "key_verse_text": "O temor do Senhor é o princípio do saber, mas os loucos desprezam a sabedoria e o ensino."},
    21: {"author": "Salomão / Qohelet", "period": "c. 935 a.C.", "bible_chapters": "12 capítulos", "theme": "Sentido Além do Sol",
         "key_verse_ref": "Eclesiastes 12:13", "key_verse_text": "De tudo o que se tem ouvido, a suma é: teme a Deus e guarda os seus mandamentos."},
    22: {"author": "Salomão", "period": "c. 960 a.C.", "bible_chapters": "8 capítulos", "theme": "A Beleza do Amor Conjugal",
         "key_verse_ref": "Cânticos 8:6-7", "key_verse_text": "O amor é forte como a morte; as muitas águas não poderiam apagar o amor."},
    23: {"author": "Isaías", "period": "c. 740–680 a.C.", "bible_chapters": "66 capítulos", "theme": "Juízo e o Servo Sofredor",
         "key_verse_ref": "Isaías 53:5", "key_verse_text": "Ele foi traspassado pelas nossas transgressões e moído pelas nossas iniquidades; pelas suas pisaduras fomos sarados."},
    24: {"author": "Jeremias", "period": "c. 627–586 a.C.", "bible_chapters": "52 capítulos", "theme": "Alerta e Nova Aliança",
         "key_verse_ref": "Jeremias 31:33", "key_verse_text": "Na mente lhes imprimirei as minhas leis, também no coração lhas inscreverei; eu serei o seu Deus."},
    25: {"author": "Jeremias (tradição)", "period": "c. 586 a.C.", "bible_chapters": "5 capítulos", "theme": "Luto e Misericórdia Renovada",
         "key_verse_ref": "Lamentações 3:22-23", "key_verse_text": "As misericórdias do Senhor são a causa de não sermos consumidos; renovam-se cada manhã."},
    26: {"author": "Ezequiel", "period": "c. 593–571 a.C.", "bible_chapters": "48 capítulos", "theme": "Glória de Deus e Restauração",
         "key_verse_ref": "Ezequiel 36:26", "key_verse_text": "Dar-vos-ei coração novo e porei dentro de vós espírito novo; tirarei de vós o coração de pedra."},
    27: {"author": "Daniel", "period": "c. 605–536 a.C.", "bible_chapters": "12 capítulos", "theme": "Fidelidade no Exílio e Reino Eterno",
         "key_verse_ref": "Daniel 2:44", "key_verse_text": "O Deus dos céus suscitará um reino que não será jamais destruído; subsistirá para sempre."},
    28: {"author": "Oseias", "period": "c. 750–715 a.C.", "bible_chapters": "14 capítulos", "theme": "Amor Fiel a um Povo Infiel",
         "key_verse_ref": "Oseias 6:6", "key_verse_text": "Pois misericórdia quero, e não sacrifício, e o conhecimento de Deus, mais do que holocaustos."},
    29: {"author": "Joel", "period": "Data incerta", "bible_chapters": "3 capítulos", "theme": "O Dia do Senhor e o Espírito",
         "key_verse_ref": "Joel 2:28", "key_verse_text": "Derramarei o meu Espírito sobre toda a carne; vossos filhos e vossas filhas profetizarão."},
    30: {"author": "Amós", "period": "c. 760 a.C.", "bible_chapters": "9 capítulos", "theme": "Justiça Social e Culto Verdadeiro",
         "key_verse_ref": "Amós 5:24", "key_verse_text": "Corra, porém, o juízo como as águas, e a justiça, como ribeiro perene."},
    31: {"author": "Obadias", "period": "c. 586 a.C.", "bible_chapters": "1 capítulo", "theme": "Queda do Orgulho de Edom",
         "key_verse_ref": "Obadias 1:21", "key_verse_text": "O reino será do Senhor."},
    32: {"author": "Jonas (tradição)", "period": "Século VIII a.C.", "bible_chapters": "4 capítulos", "theme": "Misericórdia Além das Fronteiras",
         "key_verse_ref": "Jonas 2:9", "key_verse_text": "Ao Senhor pertence a salvação!"},
    33: {"author": "Miqueias", "period": "c. 735–700 a.C.", "bible_chapters": "7 capítulos", "theme": "Justiça, Misericórdia e Belém",
         "key_verse_ref": "Miqueias 6:8", "key_verse_text": "Que é o que o Senhor pede de ti? Que pratiques a justiça, ames a misericórdia e andes humildemente com o teu Deus."},
    34: {"author": "Naum", "period": "c. 660–630 a.C.", "bible_chapters": "3 capítulos", "theme": "Consolo e Queda de Nínive",
         "key_verse_ref": "Naum 1:7", "key_verse_text": "O Senhor é bom, é fortaleza no dia da angústia e conhece os que nele se refugiam."},
    35: {"author": "Habacuque", "period": "c. 605 a.C.", "bible_chapters": "3 capítulos", "theme": "Da Dúvida à Confiança pela Fé",
         "key_verse_ref": "Habacuque 2:4", "key_verse_text": "O justo viverá pela sua fé."},
    36: {"author": "Sofonias", "period": "c. 630 a.C.", "bible_chapters": "3 capítulos", "theme": "Juízo Purificador e Cântico de Deus",
         "key_verse_ref": "Sofonias 3:17", "key_verse_text": "O Senhor, teu Deus, está no meio de ti, poderoso para salvar-te; ele se deleitará em ti com alegria."},
    37: {"author": "Ageu", "period": "520 a.C.", "bible_chapters": "2 capítulos", "theme": "Prioridades e Reconstrução",
         "key_verse_ref": "Ageu 2:9", "key_verse_text": "A glória desta última casa será maior do que a da primeira, diz o Senhor dos Exércitos."},
    38: {"author": "Zacarias", "period": "520 a.C.", "bible_chapters": "14 capítulos", "theme": "Visões do Rei Humilde",
         "key_verse_ref": "Zacarias 4:6", "key_verse_text": "Não por força nem por poder, mas pelo meu Espírito, diz o Senhor dos Exércitos."},
    39: {"author": "Malaquias", "period": "c. 430 a.C.", "bible_chapters": "4 capítulos", "theme": "Fidelidade Antes do Silêncio",
         "key_verse_ref": "Malaquias 4:2", "key_verse_text": "Para vós outros que temeis o meu nome nascerá o sol da justiça, trazendo salvação nas suas asas."},
    40: {"author": "Panorama Histórico", "period": "c. 430–4 a.C.", "bible_chapters": "400 anos", "theme": "A Plenitude dos Tempos",
         "running_title": "INTERLÚDIO — A PONTE ENTRE OS TESTAMENTOS",
         "key_verse_ref": "Gálatas 4:4", "key_verse_text": "Vindo, porém, a plenitude do tempo, Deus enviou seu Filho, nascido de mulher."},
    41: {"author": "Mateus (Levi)", "period": "c. 60–70 d.C.", "bible_chapters": "28 capítulos", "theme": "Jesus, o Rei Messias Prometido",
         "key_verse_ref": "Mateus 28:19-20", "key_verse_text": "Ide, portanto, fazei discípulos de todas as nações; e eis que estou convosco todos os dias."},
    42: {"author": "João Marcos", "period": "c. 55–65 d.C.", "bible_chapters": "16 capítulos", "theme": "Jesus, o Servo em Ação",
         "key_verse_ref": "Marcos 10:45", "key_verse_text": "O próprio Filho do Homem não veio para ser servido, mas para servir e dar a sua vida em resgate por muitos."},
    43: {"author": "Lucas", "period": "c. 60 d.C.", "bible_chapters": "24 capítulos", "theme": "Jesus, o Salvador de Todos",
         "key_verse_ref": "Lucas 19:10", "key_verse_text": "Porque o Filho do Homem veio buscar e salvar o perdido."},
    44: {"author": "Apóstolo João", "period": "c. 90 d.C.", "bible_chapters": "21 capítulos", "theme": "Jesus, o Verbo Encarnado",
         "key_verse_ref": "João 20:31", "key_verse_text": "Estes, porém, foram registrados para que creiais que Jesus é o Cristo, o Filho de Deus, e tenhais vida em seu nome."},
    45: {"author": "Lucas", "period": "c. 62 d.C.", "bible_chapters": "28 capítulos", "theme": "O Espírito e a Expansão da Igreja",
         "key_verse_ref": "Atos 1:8", "key_verse_text": "Recebereis poder, ao descer sobre vós o Espírito Santo, e sereis minhas testemunhas até aos confins da terra."},
    46: {"author": "Apóstolo Paulo", "period": "c. 57 d.C.", "bible_chapters": "16 capítulos", "theme": "A Justiça de Deus pela Fé",
         "key_verse_ref": "Romanos 8:1", "key_verse_text": "Agora, pois, já nenhuma condenação há para os que estão em Cristo Jesus."},
    47: {"author": "Apóstolo Paulo", "period": "c. 55 d.C.", "bible_chapters": "16 capítulos", "theme": "Unidade, Santidade e Amor",
         "key_verse_ref": "1 Coríntios 13:13", "key_verse_text": "Agora, pois, permanecem a fé, a esperança e o amor, estes três; porém o maior destes é o amor."},
    48: {"author": "Apóstolo Paulo", "period": "c. 55–56 d.C.", "bible_chapters": "13 capítulos", "theme": "Poder Aperfeiçoado na Fraqueza",
         "key_verse_ref": "2 Coríntios 12:9", "key_verse_text": "A minha graça te basta, porque o poder se aperfeiçoa na fraqueza."},
    49: {"author": "Apóstolo Paulo", "period": "c. 48–49 d.C.", "bible_chapters": "6 capítulos", "theme": "Liberdade Plena na Graça",
         "key_verse_ref": "Gálatas 2:20", "key_verse_text": "Logo, já não sou eu quem vive, mas Cristo vive em mim."},
    50: {"author": "Apóstolo Paulo", "period": "c. 60–62 d.C.", "bible_chapters": "6 capítulos", "theme": "A Riqueza e a Unidade da Igreja",
         "key_verse_ref": "Efésios 2:8-9", "key_verse_text": "Pela graça sois salvos, mediante a fé; e isto não vem de vós; é dom de Deus."},
    51: {"author": "Apóstolo Paulo", "period": "c. 60–62 d.C.", "bible_chapters": "4 capítulos", "theme": "Alegria Inabalável em Cristo",
         "key_verse_ref": "Filipenses 4:4", "key_verse_text": "Alegrai-vos sempre no Senhor; outra vez digo: alegrai-vos."},
    52: {"author": "Apóstolo Paulo", "period": "c. 60–62 d.C.", "bible_chapters": "4 capítulos", "theme": "A Supremacia Absoluta de Cristo",
         "key_verse_ref": "Colossenses 1:17", "key_verse_text": "Ele é antes de todas as coisas. Nele, tudo subsiste."},
    53: {"author": "Apóstolo Paulo", "period": "c. 50–51 d.C.", "bible_chapters": "5 capítulos", "theme": "Esperança na Volta de Jesus",
         "key_verse_ref": "1 Tessalonicenses 4:17", "key_verse_text": "E assim estaremos para sempre com o Senhor."},
    54: {"author": "Apóstolo Paulo", "period": "c. 51–52 d.C.", "bible_chapters": "3 capítulos", "theme": "Firmeza e Trabalho Até o Fim",
         "key_verse_ref": "2 Tessalonicenses 3:3", "key_verse_text": "Todavia, o Senhor é fiel; ele vos confirmará e guardará do Maligno."},
    55: {"author": "Apóstolo Paulo", "period": "c. 62–64 d.C.", "bible_chapters": "6 capítulos", "theme": "Caráter e Liderança Pastoral",
         "key_verse_ref": "1 Timóteo 4:12", "key_verse_text": "Ninguém despreze a tua mocidade; pelo contrário, torna-te padrão dos fiéis."},
    56: {"author": "Apóstolo Paulo", "period": "c. 66–67 d.C.", "bible_chapters": "4 capítulos", "theme": "Fidelidade Até o Último Fôlego",
         "key_verse_ref": "2 Timóteo 4:7", "key_verse_text": "Combati o bom combate, completei a carreira, guardei a fé."},
    57: {"author": "Apóstolo Paulo", "period": "c. 62–64 d.C.", "bible_chapters": "3 capítulos", "theme": "Sã Doutrina e Boas Obras",
         "key_verse_ref": "Tito 2:11-12", "key_verse_text": "A graça de Deus se manifestou salvadora a todos os homens, educando-nos para vivermos com sobriedade."},
    58: {"author": "Apóstolo Paulo", "period": "c. 60–62 d.C.", "bible_chapters": "1 capítulo", "theme": "Perdão que Transforma Relações",
         "key_verse_ref": "Filemom 1:16", "key_verse_text": "Não como escravo; antes, muito acima de escravo, como irmão caríssimo."},
    59: {"author": "Autor desconhecido", "period": "Antes de 70 d.C.", "bible_chapters": "13 capítulos", "theme": "Jesus É Superior a Tudo",
         "key_verse_ref": "Hebreus 12:2", "key_verse_text": "Olhando firmemente para o Autor e Consumador da fé, Jesus."},
    60: {"author": "Tiago (irmão de Jesus)", "period": "c. 45–50 d.C.", "bible_chapters": "5 capítulos", "theme": "Fé que Se Prova nas Obras",
         "key_verse_ref": "Tiago 2:17", "key_verse_text": "Assim também a fé, se não tiver obras, por si só está morta."},
    61: {"author": "Apóstolo Pedro", "period": "c. 62–64 d.C.", "bible_chapters": "5 capítulos", "theme": "Esperança Viva na Perseguição",
         "key_verse_ref": "1 Pedro 2:9", "key_verse_text": "Vós, porém, sois raça eleita, sacerdócio real, nação santa, povo de propriedade exclusiva de Deus."},
    62: {"author": "Apóstolo Pedro", "period": "c. 65–67 d.C.", "bible_chapters": "3 capítulos", "theme": "Verdade Contra Falsos Mestres",
         "key_verse_ref": "2 Pedro 3:18", "key_verse_text": "Crescei na graça e no conhecimento de nosso Senhor e Salvador Jesus Cristo."},
    63: {"author": "Apóstolo João", "period": "c. 85–95 d.C.", "bible_chapters": "5 capítulos", "theme": "Luz, Amor e Certeza da Fé",
         "key_verse_ref": "1 João 4:8", "key_verse_text": "Aquele que não ama não conhece a Deus, pois Deus é amor."},
    64: {"author": "João e Judas", "period": "c. 65–90 d.C.", "bible_chapters": "1 + 1 + 1 cap.", "theme": "Verdade, Hospitalidade e Vigilância",
         "key_verse_ref": "Judas 1:24", "key_verse_text": "Ora, àquele que é poderoso para vos guardar de tropeços e para vos apresentar irrepreensíveis..."},
    65: {"author": "Apóstolo João", "period": "c. 90–95 d.C.", "bible_chapters": "22 capítulos", "theme": "A Vitória Final do Cordeiro",
         "key_verse_ref": "Apocalipse 21:5", "key_verse_text": "E aquele que está assentado no trono disse: Eis que faço novas todas as coisas."},
}

PARTS = [
    {
        "id": "parte-1",
        "roman": "PARTE I",
        "testament": "ANTIGO TESTAMENTO",
        "group": "PENTATEUCO",
        "title": "O Pentateuco",
        "subtitle": "As raízes do mundo, da aliança e da lei",
        "range": "Livros 01 a 05 · Gênesis a Deuteronômio",
        "description": "Os cinco livros fundacionais das Escrituras — tradicionalmente atribuídos a Moisés — respondem às perguntas essenciais da existência humana: de onde viemos, o que deu errado, quem é Deus e como Ele forma um povo para abençoar todas as nações."
    },
    {
        "id": "parte-2",
        "roman": "PARTE II",
        "testament": "ANTIGO TESTAMENTO",
        "group": "HISTÓRICOS",
        "title": "Livros Históricos",
        "subtitle": "Da conquista da terra ao exílio e ao retorno",
        "range": "Livros 06 a 17 · Josué a Ester",
        "description": "Doze livros que narram cerca de mil anos da trajetória de Israel: a entrada em Canaã, os ciclos turbulentos dos Juízes, a ascensão e queda da monarquia, a tragédia da Babilônia e a fidelidade silenciosa de Deus no regresso à pátria."
    },
    {
        "id": "parte-3",
        "roman": "PARTE III",
        "testament": "ANTIGO TESTAMENTO",
        "group": "POÉTICOS E SABEDORIA",
        "title": "Poéticos e Sabedoria",
        "subtitle": "O coração humano diante do mistério, da dor e do amor",
        "range": "Livros 18 a 22 · Jó a Cântico dos Cânticos",
        "description": "Aqui a narrativa histórica pausa para dar lugar à alma humana sem filtros: o sofrimento inexplicável de Jó, as orações honestas dos Salmos, a prudência prática de Provérbios, a lucidez de Eclesiastes e a celebração do amor em Cantares."
    },
    {
        "id": "parte-4",
        "roman": "PARTE IV",
        "testament": "ANTIGO TESTAMENTO",
        "group": "PROFETAS MAIORES",
        "title": "Profetas Maiores",
        "subtitle": "Vozes gigantes em tempos de crise e esperança messiânica",
        "range": "Livros 23 a 27 · Isaías a Daniel",
        "description": "Chamados de “maiores” pela extensão de seus escritos, Isaías, Jeremias, Ezequiel e Daniel — junto ao lamento de Jerusalém — confrontam impérios, denunciam a idolatria e anunciam com clareza crescente a chegada de um Rei e de uma Nova Aliança."
    },
    {
        "id": "parte-5",
        "roman": "PARTE V",
        "testament": "ANTIGO TESTAMENTO",
        "group": "PROFETAS MENORES",
        "title": "Profetas Menores",
        "subtitle": "Doze mensagens curtas, incisivas e inesquecíveis",
        "range": "Livros 28 a 39 · Oseias a Malaquias",
        "description": "Originalmente reunidos em um único rolo (“O Livro dos Doze”), estes profetas cobrem séculos de história com alertas cirúrgicos sobre justiça social, fidelidade conjugal a Deus, misericórdia para as nações e a espera pelo Amanhecer messiânico."
    },
    {
        "id": "parte-6",
        "roman": "PARTE VI",
        "testament": "NOVO TESTAMENTO",
        "group": "PONTE, EVANGELHOS E ATOS",
        "title": "A Ponte, os Evangelhos e Atos",
        "subtitle": "O silêncio quebrado, a vida de Jesus e o nascimento da Igreja",
        "range": "Interlúdio + Livros 40 a 44 · Ponte a Atos dos Apóstolos",
        "description": "Após quatro séculos de preparação geopolítica e cultural, o Deus que falou pelos profetas entra pessoalmente na história em Jesus de Nazaré. Os quatro Evangelhos revelam Sua pessoa e obra, e Atos mostra o Espírito espalhando essa chama até os confins da terra."
    },
    {
        "id": "parte-7",
        "roman": "PARTE VII",
        "testament": "NOVO TESTAMENTO",
        "group": "CARTAS E APOCALIPSE",
        "title": "Cartas e Apocalipse",
        "subtitle": "A teologia na vida real e o grande final da história",
        "range": "Livros 45 a 66 · Romanos a Apocalipse",
        "description": "Das grandes cartas teológicas de Paulo aos bilhetes de emergência de João e Judas, as epístolas traduzem o Evangelho para igrejas reais com problemas reais — até que Apocalipse rasga o véu do céu e encerra a Bíblia com a vitória definitiva do Cordeiro."
    },
]

def main():
    with open(BOOK_JSON, encoding="utf-8") as f:
        book = json.load(f)

    book["cover_image_hires"] = "cover_hires.jpg"
    book["parts"] = PARTS

    for ch in book["chapters"]:
        seq = ch["seq"]
        m = dict(CHAPTER_META[seq])
        m["reading_min"] = max(3, round(ch["word_count"] / 210))
        if "running_title" not in m:
            m["running_title"] = f"{ch['label']} — {ch['title']}"
        ch["meta"] = m

        for b in ch["blocks"]:
            if b["type"] == "heading2" and b["text"].strip() == "1. O CENÁRIO (Intro)":
                b["text"] = "1. O CENÁRIO"

    with open(BOOK_JSON, "w", encoding="utf-8") as f:
        json.dump(book, f, ensure_ascii=False, indent=2)

    print(f"Enriched {len(book['chapters'])} chapters (with key verses!) + {len(book['parts'])} part openers -> {BOOK_JSON}")

if __name__ == "__main__":
    main()
