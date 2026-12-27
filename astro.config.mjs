import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://nodeflight.github.io",
  trailingSlash: "always",
  devToolbar: { enabled: false },
  markdown: {
    shikiConfig: { theme: "css-variables" },
  },
});
