# Guia Panorâmico das Escrituras

Web App interativo de leitura e acervo editorial do **Guia Panorâmico das Escrituras** — síntese estruturada, ilustrada e revisada em PT-BR de todos os **66 livros bíblicos** e do **Interlúdio intertestamentário**, por **Alexandre de Sá**.

## Recursos do Web App

- **Portal Visual Panorâmico:** navegação pelos 7 grandes blocos bíblicos, filtros por Testamento e status de leitura, card *Continuar de onde parei* e sugestão diária.
- **Leitor Editorial Imersivo:** fiel ao PDF editorial (medalhões ilustrados, Ficha Rápida, Versículo-Chave, capitulares, *Pausa para Entendimento*, *O Gancho* clicável e *Lição para Hoje*).
- **Conforto de Leitura:** temas **Papel Quente**, **Claro** e **Escuro**, 4 escalas de fonte e **Modo Foco**.
- **Busca Instantânea (`Ctrl+K` / `/`):** pesquisa em tempo real por livro, tema, autor, versículo-chave ou trecho do texto.
- **Cards Compartilháveis (PNG + WhatsApp):** gerador no navegador em formato **Quadrado (`1080×1080`)** e **Stories (`1080×1920`)** para o Versículo-Chave e a Lição para Hoje.
- **PWA Offline + PDF Editorial:** instalável no celular para leitura offline e download direto do PDF Editorial (205 páginas).

## Desenvolvimento Local

```bash
npm install
npm run dev
```

## Build & Produção

```bash
npm run build
npm start
```

## Estrutura do Repositório

- `src/` — Web App (React + TypeScript + Vite + Tailwind CSS + PWA)
- `src/data/book.json` — Base canônica estruturada (65 capítulos, 66 livros, 7 partes, fichas rápidas e versículos-chave)
- `public/images/` — 66 ilustrações originais
- `public/Guia_Panoramico_das_Escrituras_Editorial.pdf` — PDF Editorial completo (205 páginas)
- `editorial/` — Scripts Python e capítulos-fonte usados na geração do PDF Editorial e DOCX
- `server.js` — Servidor Express para execução em produção / Google Cloud Run
- `firebase.json` e `.github/workflows/firebase-hosting.yml` — Configuração pronta para Firebase Hosting
