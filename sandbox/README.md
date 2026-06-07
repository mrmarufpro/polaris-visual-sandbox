# Polaris Visual Sandbox (app source)

This is the **source** of the isolated Vite app that the `polaris-visual-sandbox`
skill drives. It is **not run from here** — `scripts/start-sandbox.sh` syncs these
files into a stable cache dir (`~/.cache/polaris-visual-sandbox`), installs the build
tooling there, and runs Vite from that cache dir so nothing is scaffolded into any
project.

It renders a single swappable component (`Slot.tsx`) with **your project's own
Polaris styling** at `http://localhost:6090`, so an agent (or a human) can build a
Polaris UI and verify the **rendered pixels** against a reference.

## How it stays version-accurate

`vite.config.ts` aliases `@shopify/polaris`, `react`, and `react-dom` to the
**consuming project's** `node_modules` (discovered by `start-sandbox.sh`, passed
via `SANDBOX_PROJECT_NM`). The plugin owns only the build tooling (Vite + the SWC
React plugin, listed in `package.json`); the rendered components and `styles.css`
come from the project. That means `getComputedStyle`/`getBoundingClientRect`
return what the project actually ships, and `tokens.py` reads the same stylesheet.

## What it is NOT

No App Bridge, no proxy, no auth, no Redux/React Query, no data hooks, no i18n.
Use hard-coded text. Data, `t()`, and hooks are wired later, when the matched
structure is applied to the real module/page.

## What it IS — interactive

The slot is real React. **Use `useState` for interactions** so the preview is
clickable (Popovers open, tabs switch, inputs focus). Drive and verify those
interactions with the Playwright MCP. To always render a particular state across
HMR reloads, initialize it (e.g. `useState(true)` for an open Popover).

## Files

- `index.html` — loads the same Inter font CDN as the Shopify admin.
- `main.tsx` — imports `@shopify/polaris/build/esm/styles.css`, stubs the App
  Bridge global so accidentally-imported app components don't crash.
- `SandboxProvider.tsx` — wraps the slot in Polaris `AppProvider` + `Frame`
  (desktop theme at every viewport: `bodyMd` = 13px, `bodyLg` = 14px).
- `Slot.tsx` — the placeholder you overwrite; `start-sandbox.sh` also keeps a
  `Slot.placeholder.tsx` copy in the cache dir for `--reset`.
- `vite.config.ts` — root = this dir; aliases Polaris/React to the project.
- `package.json` — build tooling only (Vite + `@vitejs/plugin-react-swc`).
