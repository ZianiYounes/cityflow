import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Un prefixe de proxy par service (dev, sans gateway). Avec la gateway NGINX,
// tu pourras tout router vers un seul target (localhost:8080).
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api/auth": { target: "http://localhost:8000", changeOrigin: true, rewrite: (p) => p.replace(/^\/api\/auth/, "") },
      "/api/trips": { target: "http://localhost:8002", changeOrigin: true, rewrite: (p) => p.replace(/^\/api\/trips/, "") },
      "/api/payments": { target: "http://localhost:8003", changeOrigin: true, rewrite: (p) => p.replace(/^\/api\/payments/, "") },
      "/api/stations": { target: "http://localhost:8004", changeOrigin: true, rewrite: (p) => p.replace(/^\/api\/stations/, "") },
      "/api/fleet": { target: "http://localhost:8005", changeOrigin: true, rewrite: (p) => p.replace(/^\/api\/fleet/, "") },
      "/api/ai": { target: "http://localhost:8006", changeOrigin: true, rewrite: (p) => p.replace(/^\/api\/ai/, "") },
      "/api/storage": { target: "http://localhost:8007", changeOrigin: true, rewrite: (p) => p.replace(/^\/api\/storage/, "") },
    },
  },
});
