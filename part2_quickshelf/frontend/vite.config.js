import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],

  build: {
    sourcemap: false,

    rolldownOptions: {
      output: {
        manualChunks(id) {
          const path = id.replace(/\\/g, "/");

          if (!path.includes("/node_modules/")) {
            return;
          }

          if (
            path.includes("/node_modules/recharts/") ||
            path.includes("/node_modules/d3-") ||
            path.includes("/node_modules/victory-vendor/")
          ) {
            return "charts-vendor";
          }

          if (
            path.includes("/node_modules/react/") ||
            path.includes("/node_modules/react-dom/") ||
            path.includes("/node_modules/scheduler/")
          ) {
            return "react-vendor";
          }
        },
      },
    },
  },
});