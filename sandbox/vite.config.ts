import react from "@vitejs/plugin-react-swc";
import fs from "fs";
import { dirname, resolve } from "path";
import { fileURLToPath } from "url";
import { defineConfig } from "vite";

// Standalone, dev-only Vite entry for the Polaris visual sandbox, shipped by the
// polaris-visual-sandbox plugin and run from a stable cache dir — NOT from inside any
// project. It renders the CURRENT project's exact @shopify/polaris + React by
// aliasing them to that project's node_modules (passed via SANDBOX_PROJECT_NM by
// start-sandbox.sh), so the rendered DOM matches what the project ships. The build
// tooling (vite + swc) is the plugin's own; only the components/styles come from
// the project. Intentionally isolated: no App Bridge, no proxy, no auth, no data.

const _dirname = dirname(fileURLToPath(import.meta.url));

const projectNm = process.env.SANDBOX_PROJECT_NM;
if (!projectNm) {
  throw new Error(
    "SANDBOX_PROJECT_NM is not set. Launch the sandbox via start-sandbox.sh, which " +
      "discovers the project's node_modules and passes it in."
  );
}

const pkg = (name: string) => {
  const p = resolve(projectNm, name);
  if (!fs.existsSync(p)) {
    throw new Error(`Could not find '${name}' in the project's node_modules: ${p}`);
  }
  return p;
};

// Allow Vite to read files outside its root: the project's node_modules (where
// Polaris/React and their transitive deps live, including the pnpm store) and its
// real path, in case node_modules is a symlink.
const fsAllow = Array.from(
  new Set([_dirname, projectNm, fs.realpathSync(projectNm)])
);

export default defineConfig({
  root: _dirname,
  plugins: [react()],
  // Keep accidentally-imported app components that read process.env from
  // throwing in the browser, where `process` is undefined.
  define: { "process.env": {} },
  resolve: {
    preserveSymlinks: true,
    dedupe: ["react", "react-dom"],
    alias: {
      "@shopify/polaris": pkg("@shopify/polaris"),
      react: pkg("react"),
      "react-dom": pkg("react-dom"),
    },
  },
  server: {
    host: process.env.SANDBOX_HOST || "localhost",
    port: Number(process.env.SANDBOX_PORT || 6090),
    strictPort: true,
    fs: { allow: fsAllow },
  },
});
