import react from "@vitejs/plugin-react";
import path from "node:path";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    port: 5173,
    strictPort: true,
    // Docker Desktop's bind-mount file sharing (esp. on Windows) doesn't always propagate
    // inotify events into the container, so HMR can silently miss host-side edits without this.
    watch: {
      usePolling: true,
      interval: 300,
    },
  },
});
