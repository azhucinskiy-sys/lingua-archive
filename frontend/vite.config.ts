import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          const normalized = id.replace(/\\/g, '/');
          if (normalized.includes('/src/data/exams/en.json')) return 'exams-en';
          if (normalized.includes('/src/data/exams/de.json')) return 'exams-de';
          if (normalized.includes('/src/data/exams/fr.json')) return 'exams-fr';
          if (normalized.includes('/src/data/exams/bg.json')) return 'exams-bg';
          if (normalized.includes('/src/data/vocab/en.json')) return 'vocab-en';
          if (normalized.includes('/src/data/vocab/de.json')) return 'vocab-de';
          if (normalized.includes('/src/data/vocab/fr.json')) return 'vocab-fr';
          if (normalized.includes('/src/data/vocab/bg.json')) return 'vocab-bg';
          return undefined;
        },
      },
    },
  },
  plugins: [
    react(),
    tailwindcss(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['favicon.svg', 'pwa-192x192.png', 'pwa-512x512.png'],
      manifest: {
        name: 'LinguaArchive',
        short_name: 'LinguaArchive',
        description: 'Minimalist offline-first language archive and exam trainer (EN / DE / FR / BG)',
        theme_color: '#0A0A0A',
        background_color: '#0A0A0A',
        display: 'standalone',
        orientation: 'portrait',
        start_url: '/',
        icons: [
          {
            src: 'pwa-192x192.png',
            sizes: '192x192',
            type: 'image/png',
          },
          {
            src: 'pwa-512x512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'any maskable',
          },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,ico,png,svg,json,woff2}'],
        maximumFileSizeToCacheInBytes: 3 * 1024 * 1024,
      },
    }),
  ],
});
