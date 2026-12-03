import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';

export default defineConfig({
  server: {
    proxy: {
      '/api/interactivo': { target: 'ws://127.0.0.1:8000', ws: true },
      '/api': 'http://127.0.0.1:8000',
    },
  },
  build: {
    rollupOptions: {
      input: [
        fileURLToPath(new URL('./index.html', import.meta.url)),
        fileURLToPath(new URL('./documentacion/index.html', import.meta.url)),
        fileURLToPath(new URL('./flujo/index.html', import.meta.url)),
      ],
    },
  },
});
