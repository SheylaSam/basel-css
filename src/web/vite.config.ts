import { defineConfig } from "vite";

export default defineConfig({
  // Never expose the repository root or load its .env into the browser.
  envDir: false,
  server: {
    port: 5180,
    strictPort: true,
    proxy: { "/voice": { target: "http://127.0.0.1:8765", ws: true } },
    fs: { strict: true },
  },
});
