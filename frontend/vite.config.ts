import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// In development, /api requests are forwarded to the Django server so the
// session and CSRF cookies are same-origin. Override with DJANGO_DEV_URL.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, ".", "");
  const djangoUrl = env.DJANGO_DEV_URL || "http://127.0.0.1:8000";

  return {
    plugins: [react()],
    server: {
      proxy: {
        "/api": { target: djangoUrl, changeOrigin: false },
      },
    },
  };
});
