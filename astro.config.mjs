import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://nodeflight.github.io",
  trailingSlash: "always",
  // Addresses of the first version of the site. GitHub Pages has no server
  // redirects, so the build writes a page with a meta refresh for each.
  redirects: {
    "/fpv/": "/use/",
    "/develop/": "/internals/firmware/",
    "/overview/": "/internals/",
  },
  devToolbar: { enabled: false },
  markdown: {
    shikiConfig: { theme: "css-variables" },
  },
});
