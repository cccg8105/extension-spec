import { defineConfig } from "wxt";

export default defineConfig({
  srcDir: "src",
  manifest: {
    name: "Sample WXT Clipper",
    permissions: ["storage", "activeTab"],
    side_panel: {
      default_path: "sidepanel.html",
    },
  },
});
