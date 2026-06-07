#!/usr/bin/env python3
"""measure.py — pixel-measurement toolkit for the polaris-ui-sandbox skill.

Turn "the reference looks like ~14px text on a gray pill" into hard numbers.
You point this at the reference image (and/or your own screenshot) and it returns
exact pixel coordinates, sizes, and colors — so you assert against numbers, not
vibes. PIL only; no numpy required.

Subcommands (run `measure.py <cmd> -h` for each):

  dims   IMG                         -> width x height in image px
  color  IMG X Y [--box N]           -> hex+rgb at (X,Y); --box averages an NxN window
  bbox   IMG X Y [--tol N]           -> bounding rect of the solid color region at (X,Y)
                                        (width/height/insets of buttons, badges, hover bands)
  edges  IMG X0 Y0 X1 Y1 [--tol N]   -> color runs along an axis-aligned scanline
                                        (border thickness, gaps, insets, column widths)
  crop   IMG X Y W H OUT             -> save a crop (zoom in on one element)
  grid   IMG OUT [--step N]          -> overlay a labeled pixel ruler so you can read coords
  compose REF SHOT OUT [--width N]   -> normalize both to the same width, stack side-by-side
  diff   A B OUT                     -> amplified per-pixel difference (mismatches glow)

Scale check (1x vs 2x): run `edges` across a known 1px Polaris border. If the
border run is ~2px wide the reference is 2x — halve every measurement before
mapping to CSS px / Polaris tokens.
"""
import argparse
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont


def _load(path):
    return Image.open(path).convert("RGB")


def _hex(rgb):
    return "#%02X%02X%02X" % (rgb[0], rgb[1], rgb[2])


def _dist(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])


def cmd_dims(a):
    im = _load(a.img)
    print(f"{im.width}x{im.height}")


def cmd_color(a):
    im = _load(a.img)
    n = a.box
    if n <= 1:
        rgb = im.getpixel((a.x, a.y))
    else:
        half = n // 2
        px = im.load()
        rs = gs = bs = c = 0
        for yy in range(max(0, a.y - half), min(im.height, a.y + half + 1)):
            for xx in range(max(0, a.x - half), min(im.width, a.x + half + 1)):
                r, g, b = px[xx, yy]
                rs += r
                gs += g
                bs += b
                c += 1
        rgb = (round(rs / c), round(gs / c), round(bs / c))
    print(f"{_hex(rgb)} rgb{rgb} at ({a.x},{a.y}) box={n}")


def cmd_bbox(a):
    """Maximal axis-aligned rectangle of seed-colored pixels through (X,Y).

    Exact for the rectangles Polaris draws (buttons, badges, hover/selected
    bands, cards). Returns left/top/right/bottom, width/height, and the gaps to
    each image edge (handy for reading insets)."""
    im = _load(a.img)
    px = im.load()
    seed = px[a.x, a.y]

    def match(xx, yy):
        return _dist(px[xx, yy], seed) <= a.tol

    left = a.x
    while left - 1 >= 0 and match(left - 1, a.y):
        left -= 1
    right = a.x
    while right + 1 < im.width and match(right + 1, a.y):
        right += 1
    top = a.y
    while top - 1 >= 0 and match(a.x, top - 1):
        top -= 1
    bottom = a.y
    while bottom + 1 < im.height and match(a.x, bottom + 1):
        bottom += 1
    w = right - left + 1
    h = bottom - top + 1
    print(f"color    {_hex(seed)} rgb{seed} (tol={a.tol})")
    print(f"rect     left={left} top={top} right={right} bottom={bottom}")
    print(f"size     {w}x{h}")
    print(f"insets   L={left} R={im.width - 1 - right} T={top} B={im.height - 1 - bottom}")


def cmd_edges(a):
    """Color runs along one axis-aligned scanline.

    Walk the line, start a new run whenever the color leaves the current run's
    tolerance. Each run prints as start->end (length) hexColor — so a 1px border
    between two fills shows up as its own short run, a hover band's side gutter as
    a run, etc."""
    im = _load(a.img)
    px = im.load()
    horizontal = a.y0 == a.y1
    vertical = a.x0 == a.x1
    if not (horizontal or vertical):
        sys.exit("edges: scanline must be axis-aligned (x0==x1 or y0==y1)")
    if horizontal:
        coords = [(x, a.y0) for x in range(min(a.x0, a.x1), max(a.x0, a.x1) + 1)]
        axis = "x"
    else:
        coords = [(a.x0, y) for y in range(min(a.y0, a.y1), max(a.y0, a.y1) + 1)]
        axis = "y"
    runs = []
    run_start = coords[0]
    run_color = px[coords[0]]
    for (xx, yy) in coords[1:]:
        c = px[xx, yy]
        if _dist(c, run_color) > a.tol:
            runs.append((run_start, (xx, yy), run_color))
            run_start = (xx, yy)
            run_color = c
    runs.append((run_start, coords[-1], run_color))
    print(f"scanline {axis} from ({a.x0},{a.y0}) to ({a.x1},{a.y1})  tol={a.tol}")
    for (s, e, c) in runs:
        if horizontal:
            length = abs(e[0] - s[0]) + 1
            print(f"  {s[0]:>5} -> {e[0]:<5} ({length:>4}px)  {_hex(c)} rgb{c}")
        else:
            length = abs(e[1] - s[1]) + 1
            print(f"  {s[1]:>5} -> {e[1]:<5} ({length:>4}px)  {_hex(c)} rgb{c}")


def cmd_crop(a):
    im = _load(a.img)
    im.crop((a.x, a.y, a.x + a.w, a.y + a.h)).save(a.out)
    print(f"saved {a.out} ({a.w}x{a.h} from {a.x},{a.y})")


def cmd_grid(a):
    im = _load(a.img).copy()
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 11)
    except Exception:
        font = ImageFont.load_default()
    step = a.step
    for x in range(0, im.width, step):
        d.line([(x, 0), (x, im.height)], fill=(255, 0, 0), width=1)
        d.text((x + 2, 2), str(x), fill=(255, 0, 0), font=font)
    for y in range(0, im.height, step):
        d.line([(0, y), (im.width, y)], fill=(255, 0, 0), width=1)
        d.text((2, y + 2), str(y), fill=(255, 0, 0), font=font)
    im.save(a.out)
    print(f"saved {a.out} (grid step={step}px)")


def cmd_compose(a):
    ref = _load(a.ref)
    shot = _load(a.shot)
    target_w = a.width

    def scale_to_w(im):
        h = round(im.height * target_w / im.width)
        return im.resize((target_w, h))

    ref2 = scale_to_w(ref)
    shot2 = scale_to_w(shot)
    gap = 24
    out = Image.new("RGB", (target_w * 2 + gap, max(ref2.height, shot2.height)), (255, 255, 255))
    out.paste(ref2, (0, 0))
    out.paste(shot2, (target_w + gap, 0))
    out.save(a.out)
    print(f"saved {a.out} (ref|shot, each normalized to {target_w}px wide)")


def cmd_diff(a):
    im1 = _load(a.a)
    im2 = _load(a.b)
    if im1.size != im2.size:
        im2 = im2.resize(im1.size)
    d = ImageChops.difference(im1, im2)
    # amplify so small mismatches are visible
    d = d.point(lambda p: min(255, p * 4))
    d.save(a.out)
    bbox = ImageChops.difference(im1, im2).getbbox()
    print(f"saved {a.out}  changed-region bbox={bbox}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("dims"); s.add_argument("img"); s.set_defaults(fn=cmd_dims)

    s = sub.add_parser("color")
    s.add_argument("img"); s.add_argument("x", type=int); s.add_argument("y", type=int)
    s.add_argument("--box", type=int, default=1); s.set_defaults(fn=cmd_color)

    s = sub.add_parser("bbox")
    s.add_argument("img"); s.add_argument("x", type=int); s.add_argument("y", type=int)
    s.add_argument("--tol", type=int, default=12); s.set_defaults(fn=cmd_bbox)

    s = sub.add_parser("edges")
    s.add_argument("img")
    s.add_argument("x0", type=int); s.add_argument("y0", type=int)
    s.add_argument("x1", type=int); s.add_argument("y1", type=int)
    s.add_argument("--tol", type=int, default=24); s.set_defaults(fn=cmd_edges)

    s = sub.add_parser("crop")
    s.add_argument("img"); s.add_argument("x", type=int); s.add_argument("y", type=int)
    s.add_argument("w", type=int); s.add_argument("h", type=int); s.add_argument("out")
    s.set_defaults(fn=cmd_crop)

    s = sub.add_parser("grid")
    s.add_argument("img"); s.add_argument("out")
    s.add_argument("--step", type=int, default=50); s.set_defaults(fn=cmd_grid)

    s = sub.add_parser("compose")
    s.add_argument("ref"); s.add_argument("shot"); s.add_argument("out")
    s.add_argument("--width", type=int, default=600); s.set_defaults(fn=cmd_compose)

    s = sub.add_parser("diff")
    s.add_argument("a"); s.add_argument("b"); s.add_argument("out")
    s.set_defaults(fn=cmd_diff)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
