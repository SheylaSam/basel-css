import { defineConfig } from "vite";

export default defineConfig({
  // Never expose the repository root or load its .env into the browser.
  envDir: false,
  server: {
    port: 5180,
    strictPort: true,
    // Der Sprachserver läuft fest auf 8765 (Standard von voice.server).
    proxy: { "/voice": { target: "http://127.0.0.1:8765", ws: true } },
    fs: { strict: true },
  },
});
