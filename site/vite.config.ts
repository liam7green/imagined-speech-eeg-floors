import { defineConfig } from "vite";

// Builds the static project page into ../docs for GitHub Pages (main branch, /docs).
export default defineConfig({
  base: "./",
  build: {
    outDir: "../docs",
    emptyOutDir: true,
    assetsInlineLimit: 0,
    target: "es2020",
  },
});
