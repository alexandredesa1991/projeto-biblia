import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['icons/favicon.png', 'icons/apple-touch-icon.png', 'images/*.jpg'],
      manifest: {
        name: 'Guia Panorâmico das Escrituras',
        short_name: 'Guia Bíblico',
        description: 'Síntese estruturada e ilustrada de todos os 66 livros bíblicos e do Interlúdio intertestamentário, por Alexandre de Sá.',
        theme_color: '#FAF3E1',
        background_color: '#FAF3E1',
        display: 'standalone',
        orientation: 'portrait-primary',
        lang: 'pt-BR',
        start_url: '/',
        scope: '/',
        icons: [
          {
            src: '/icons/icon-192.png',
            sizes: '192x192',
            type: 'image/png',
            purpose: 'any maskable'
          },
          {
            src: '/icons/icon-512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'any maskable'
          }
        ]
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,png,svg,woff2,jpg}'],
        globIgnores: ['**/Guia_Panoramico_das_Escrituras_Editorial.pdf'],
        maximumFileSizeToCacheInBytes: 5 * 1024 * 1024,
        navigateFallback: '/index.html',
        navigateFallbackDenylist: [/^\/Guia_Panoramico_das_Escrituras_Editorial\.pdf$/]
      }
    })
  ],
  build: {
    outDir: 'dist',
    sourcemap: false
  }
});
