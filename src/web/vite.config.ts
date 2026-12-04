import { defineConfig } from "vite";

export default defineConfig({
  // Never expose the repository root or load its .env into the browser.
  envDir: false,
  server: {
    port: 5180,
    strictPort: true,
    // npm run dev setzt VOICE_PORT, falls der Sprachserver woanders läuft.
    proxy: { "/voice": { target: `http://127.0.0.1:${process.env.VOICE_PORT ?? 8765}`, ws: true } },
    fs: { strict: true },
  },
});
