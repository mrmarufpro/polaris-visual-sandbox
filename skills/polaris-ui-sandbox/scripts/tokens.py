#!/usr/bin/env python3
"""tokens.py — authoritative Polaris token lookup. Never guess a value.

Reads the SAME stylesheet the sandbox loads
(`@shopify/polaris/build/esm/styles.css`, the `:root`/`.p-theme-light` desktop
block) and resolves tokens to their real px / hex. Version-locked to whatever the
CURRENT PROJECT has installed — so the numbers match exactly what renders.

Discovery: searches from the current working directory upward for
`node_modules/@shopify/polaris` (also probing `web/frontend`, `frontend`, `app`,
`client`, `src` subdirs and the pnpm store). Override with `--css PATH` or the
`POLARIS_CSS` env var. Run this from your project root so it reads your app's
Polaris, the same one the sandbox renders.

Subcommands (run `tokens.py <cmd> -h`):

  space  [substr]        list spacing tokens (px)
  radius [substr]        list border-radius tokens (px)
  border [substr]        list border-width tokens (px)
  shadow [substr]        list shadow tokens
  weight                 font-weight names -> numeric
  text   [variant]       Text variants -> font px / line px / weight (desktop)
  color  <substr>        color tokens matching substr -> hex + rgb
  resolve <name>         resolve any --p-... token to its final value
  nearest-space <px>     closest valid spacing token to a measured px (flags off-grid)
  nearest-color <hex>    closest color tokens to a sampled color (top matches)

Examples:
  tokens.py nearest-space 14      # -> measured 14px is OFF-GRID (between 12/300 and 16/400)
  tokens.py text bodyMd           # -> 13px / 20px / regular(450)
  tokens.py nearest-color '#F7F7F7'
"""
import argparse
import glob
import os
import re
import sys

REM_PX = 16.0

# Common locations of a frontend's node_modules, relative to a directory we probe
# as we walk up from cwd. "" covers a node_modules at the project root.
FRONTEND_SUBDIRS = ["", "web/frontend", "frontend", "app", "client", "src"]
POLARIS_CSS_REL = "@shopify/polaris/build/esm/styles.css"


def find_css(override):
    if override:
        return override
    env = os.environ.get("POLARIS_CSS")
    if env and os.path.exists(env):
        return env
    # Walk up from cwd; at each level probe common frontend node_modules + pnpm store.
    cur = os.path.abspath(os.getcwd())
    while True:
        for sub in FRONTEND_SUBDIRS:
            nm = os.path.join(cur, sub, "node_modules")
            direct = os.path.join(nm, POLARIS_CSS_REL)
            if os.path.exists(direct):
                return direct
            pnpm = glob.glob(
                os.path.join(nm, ".pnpm", "@shopify+polaris@*", "node_modules", POLARIS_CSS_REL)
            )
            if pnpm:
                return sorted(pnpm)[-1]
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    sys.exit(
        "tokens.py: could not find @shopify/polaris styles.css from the current "
        "directory. Run it from your project root, set POLARIS_CSS, or pass --css PATH."
    )


def load_tokens(css_path):
    with open(css_path, "r") as f:
        text = f.read()
    # The first :root / .p-theme-light block holds the desktop defaults.
    m = re.search(r"(:root[^{]*|\.p-theme-light[^{]*)\{(.*?)\}", text, re.S)
    block = m.group(2) if m else text
    raw = {}
    for name, val in re.findall(r"(--p-[a-z0-9-]+)\s*:\s*([^;]+);", block):
        raw[name] = val.strip()
    return raw


def resolve(raw, name, depth=0):
    if depth > 20 or name not in raw:
        return raw.get(name, "")
    val = raw[name]
    def repl(mm):
        return resolve(raw, mm.group(1), depth + 1)
    return re.sub(r"var\((--p-[a-z0-9-]+)\)", repl, val).strip()


def rem_to_px(val):
    m = re.match(r"^(-?[0-9.]+)rem$", val.strip())
    if m:
        return round(float(m.group(1)) * REM_PX, 4)
    return None


def px_str(val):
    px = rem_to_px(val)
    if px is not None:
        s = f"{px:g}px"
        return f"{s} ({val})"
    return val


def rgb_of(val):
    m = re.match(r"rgba?\(([^)]+)\)", val)
    if not m:
        return None
    parts = [p.strip() for p in m.group(1).split(",")]
    try:
        return tuple(int(round(float(parts[i]))) for i in range(3))
    except Exception:
        return None


def to_hex(rgb):
    return "#%02X%02X%02X" % rgb


def list_group(raw, prefix, substr):
    out = []
    for k in sorted(raw):
        if k.startswith(prefix):
            if substr and substr not in k:
                continue
            out.append((k, resolve(raw, k)))
    return out


def cmd_space(a, raw):
    for k, v in list_group(raw, "--p-space-", a.substr):
        print(f"{k.replace('--p-space-',''):<10} {px_str(v)}")


def cmd_radius(a, raw):
    for k, v in list_group(raw, "--p-border-radius-", a.substr):
        print(f"{k.replace('--p-border-radius-',''):<10} {px_str(v)}")


def cmd_border(a, raw):
    for k, v in list_group(raw, "--p-border-width-", a.substr):
        print(f"{k.replace('--p-border-width-',''):<10} {px_str(v)}")


def cmd_shadow(a, raw):
    for k, v in list_group(raw, "--p-shadow-", a.substr):
        print(f"{k.replace('--p-shadow-',''):<28} {v}")


def cmd_weight(a, raw):
    for k, v in list_group(raw, "--p-font-weight-", None):
        print(f"{k.replace('--p-font-weight-',''):<10} {v}")


VARIANTS = [
    "headingXs", "headingSm", "headingMd", "headingLg", "headingXl",
    "heading2xl", "heading3xl", "bodyXs", "bodySm", "bodyMd", "bodyLg",
]


def _kebab(variant):
    # bodyMd -> body-md ; heading2xl -> heading-2xl
    s = re.sub(r"([a-z])([A-Z0-9])", r"\1-\2", variant).lower()
    return s


def cmd_text(a, raw):
    weights = {resolve(raw, k): k.replace("--p-font-weight-", "") for k in raw if k.startswith("--p-font-weight-")}
    targets = [a.variant] if a.variant else VARIANTS
    for variant in targets:
        kb = _kebab(variant)
        fs = resolve(raw, f"--p-text-{kb}-font-size")
        lh = resolve(raw, f"--p-text-{kb}-font-line-height")
        fw = resolve(raw, f"--p-text-{kb}-font-weight")
        if not fs:
            print(f"{variant}: not found")
            continue
        wname = weights.get(fw, fw)
        print(f"{variant:<12} font {px_str(fs):<16} line {px_str(lh):<16} weight {fw} ({wname})")


def cmd_color(a, raw):
    hits = []
    for k in sorted(raw):
        if "color" in k and a.substr in k:
            val = resolve(raw, k)
            rgb = rgb_of(val)
            hits.append((k, val, rgb))
    if not hits:
        print(f"no color tokens match '{a.substr}'")
    for k, val, rgb in hits:
        name = k.replace("--p-color-", "")
        if rgb:
            print(f"{name:<40} {to_hex(rgb)}  rgb{rgb}")
        else:
            print(f"{name:<40} {val}")


def cmd_resolve(a, raw):
    name = a.name
    if not name.startswith("--p-"):
        name = "--p-" + name.lstrip("-")
    if name not in raw:
        print(f"{name}: not found")
        return
    val = resolve(raw, name)
    rgb = rgb_of(val)
    if rgb:
        print(f"{name} = {to_hex(rgb)} rgb{rgb}")
    else:
        print(f"{name} = {px_str(val)}")


def cmd_nearest_space(a, raw):
    items = []
    for k, v in list_group(raw, "--p-space-", None):
        px = rem_to_px(v)
        if px is not None:
            items.append((k.replace("--p-space-", ""), px))
    items.sort(key=lambda t: t[1])
    target = a.px
    exact = [t for t in items if abs(t[1] - target) < 0.01]
    if exact:
        print(f"{target:g}px is EXACTLY token '{exact[0][0]}'")
        return
    below = max((t for t in items if t[1] < target), key=lambda t: t[1], default=None)
    above = min((t for t in items if t[1] > target), key=lambda t: t[1], default=None)
    print(f"{target:g}px is OFF-GRID (no such Polaris token — would be silently dropped to 0).")
    if below:
        print(f"  below: '{below[0]}' = {below[1]:g}px")
    if above:
        print(f"  above: '{above[0]}' = {above[1]:g}px")
    print("  -> re-measure; you are likely ±1px off a real token, or the reference is 2x.")


def cmd_nearest_color(a, raw):
    target = a.hex.lstrip("#")
    tr = tuple(int(target[i:i + 2], 16) for i in (0, 2, 4))
    scored = []
    for k in raw:
        if "color" in k:
            rgb = rgb_of(resolve(raw, k))
            if rgb:
                d = sum(abs(rgb[i] - tr[i]) for i in range(3))
                scored.append((d, k.replace("--p-color-", ""), rgb))
    scored.sort()
    print(f"closest tokens to {a.hex} rgb{tr}:")
    for d, name, rgb in scored[:6]:
        print(f"  Δ{d:<4} {name:<40} {to_hex(rgb)} rgb{rgb}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--css", help="path to @shopify/polaris styles.css (auto-discovered from cwd if omitted)")
    sub = p.add_subparsers(dest="cmd", required=True)

    for name in ("space", "radius", "border", "shadow"):
        s = sub.add_parser(name); s.add_argument("substr", nargs="?", default=None)
    sub.add_parser("weight")
    s = sub.add_parser("text"); s.add_argument("variant", nargs="?", default=None)
    s = sub.add_parser("color"); s.add_argument("substr")
    s = sub.add_parser("resolve"); s.add_argument("name")
    s = sub.add_parser("nearest-space"); s.add_argument("px", type=float)
    s = sub.add_parser("nearest-color"); s.add_argument("hex")

    a = p.parse_args()
    raw = load_tokens(find_css(a.css))
    fns = {
        "space": cmd_space, "radius": cmd_radius, "border": cmd_border,
        "shadow": cmd_shadow, "weight": cmd_weight, "text": cmd_text,
        "color": cmd_color, "resolve": cmd_resolve,
        "nearest-space": cmd_nearest_space, "nearest-color": cmd_nearest_color,
    }
    fns[a.cmd](a, raw)


if __name__ == "__main__":
    main()
