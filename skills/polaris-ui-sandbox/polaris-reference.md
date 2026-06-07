# Polaris 13.9.5 measurement reference

Values verified against the installed `@shopify/polaris@13.9.5` +
`@shopify/polaris-tokens@9.4.2` build. The sandbox renders the **desktop**
theme (`.p-theme-light`, the AppProvider default) at every viewport width, so
the **desktop** column is what you screenshot and what `getComputedStyle`
returns.

> **Measure, never memorize.** These tables are for *mapping a measured number to
> the right token* — not for guessing. Always confirm the rendered value with
> `getComputedStyle` (see "DOM assertion" below). When a sampled color or size
> sits between two tokens, the reference wins: sample it, then pick the token
> whose real value matches.

---

## Spacing scale (padding*, gap, Box margins) — `token ÷ 25 = px`

| token | px | token | px | token | px |
|---|---|---|---|---|---|
| `0` | 0 | `300` | 12 | `1000` | 40 |
| `025` | 1 | `400` | 16 | `1200` | 48 |
| `050` | 2 | `500` | 20 | `1600` | 64 |
| `100` | 4 | `600` | 24 | `2000` | 80 |
| `150` | 6 | `800` | 32 | `2400` | 96 |
| `200` | 8 | | | `2800` | 112 |

**There is no `250`, `350`, `450`, `550`, `700`, `900`, `1100`, `1400`.**
An invalid spacing token is **silently dropped → 0 spacing** (collapsed rows,
touching elements). Before using any `paddingX`/`gap` value, confirm it is on
this list. To hit a measured N px, the token is `N × 25` — and it must exist
here, or N isn't on the Polaris grid (re-measure; you're probably ±1px off a real
token).

## Text variants (desktop) — `variant` → font / line-height / weight

| variant | font px | line px | weight |
|---|---|---|---|
| `bodyXs` | 11 | 12 | regular |
| `bodySm` | 12 | 16 | regular |
| `bodyMd` | **13** | 20 | regular |
| `bodyLg` | **14** | 20 | regular |
| `headingXs` | 12 | 16 | semibold |
| `headingSm` | 13 | 20 | semibold |
| `headingMd` | **14** | 20 | semibold |
| `headingLg` | 20 | 24 | semibold |
| `headingXl` | 24 | 32 | bold |
| `heading2xl` | 30 | 40 | bold |
| `heading3xl` | 36 | 48 | bold |

- Measured **14px regular** body text → `bodyLg` (**not** `bodyMd`, which is 13px).
- Measured **14px bold/heavier** label → `headingMd`.
- Desktop body text tops out at 14px (`bodyLg`). There is **no** 15–19px body
  variant. A measured 16px+ body usually means the reference is **2×** (halve it)
  or it's a heading. Run the scale check before trusting large sizes.

## Font weight (numeric → name)

`regular` = **450** · `medium` = **550** · `semibold` = **650** · `bold` = **700**.
Polaris uses 450/550/650/700, *not* 400/500/600/700. `getComputedStyle` returns
the number — `550` means `fontWeight="medium"`. References usually create
emphasis with **color/tone**, not weight; don't add `fontWeight="medium"` unless
the measured weight is actually ≥550.

## Border radius (`borderRadius`)

`0`=0 · `050`=2 · `100`=4 · `150`=6 · `200`=8 · `300`=12 · `400`=16 · `500`=20 ·
`750`=30 · `full`. **No `250`/`350`.** (8px pill/row = `200`; card = `300`/`400`.)

## Border width (`borderWidth`)

`0` · `0165`≈0.66px (default control/divider hairline) · `025`=1px · `050`=2px ·
`100`=4px. Polaris inputs/cards use `0165`; for a crisp opaque 1px rule use `025`.

## Shadows (`shadow` on Box)

`100` hairline raise (cards) · `200` small · `300` dropdown · `400` popover/overlay
· `500`/`600` large modal. Popover surfaces ≈ `400`; resting Card ≈ `100`.

## Colors — sample the reference, then match (getComputedStyle returns `rgb()`)

**Surfaces**
| token | hex | rgb |
|---|---|---|
| `bg-surface` (card) | `#FFFFFF` | 255,255,255 |
| `bg` (page) | `#F1F1F1` | 241,241,241 |
| `bg-surface-hover` (neutral row highlight) | `#F7F7F7` | 247,247,247 |
| `bg-surface-active` | `#F3F3F3` | 243,243,243 |
| `bg-surface-selected` (**neutral** gray) | `#F1F1F1` | 241,241,241 |
| `bg-surface-emphasis` (**blue** brand select) | `#F0F2FF` | 240,242,255 |
| `bg-surface-emphasis-hover` | `#EAEDFF` | 234,237,255 |
| `bg-surface-info` | `#EAF4FF` | 234,244,255 |
| `bg-surface-success` | `#CDFED4` | 205,254,212 |
| `bg-surface-caution` | `#FFF8DB` | 255,248,219 |
| `bg-surface-critical` | `#FEE8EB` | 254,232,235 |
| `bg-surface-magic` | `#F8F7FF` | 248,247,255 |

> ⚠️ `bg-surface-selected` is **neutral gray**, not blue. The blue tint people
> reach for is `bg-surface-emphasis`. A neutral keyboard/hover highlight is
> `bg-surface-hover` (#F7F7F7). At thumbnail size these look identical; at 1× they
> are obviously different — sample before choosing.

**Text** · `text` `#303030` · `text-secondary` (tone="subdued") `#616161` ·
`text-disabled` `#B5B5B5` · `text-emphasis`/link `#005BD3` · `text-info`
`#003A5A` · `text-success` `#014B40` · `text-critical` `#8E0B21`.

**Border** · `border` `#E3E3E3` · `border-hover` `#CCCCCC` · `border-focus`
`#005BD3`.

**Icon** · `icon` `#4A4A4A` · `icon-secondary` (tone="subdued") `#8A8A8A`.

**Badge tones** (bg / text — confirm by sampling): `info` `#EAF4FF`/`#003A5A` ·
`success` `#CDFED4`/`#014B40` · `attention`/caution `#FFF8DB`/`#4F4700` ·
`warning` `#FFF1E3`/`#5E4200` · `critical` `#FEE8EB`/`#8E0B21` · `magic`
`#F8F7FF`/`#5700D1`.

---

## DOM assertion (paste into `mcp__playwright__browser_evaluate`)

A green screenshot is not enough. Read the rendered numbers and compare them to
your measured spec. Add a unique class/text to target, or query Polaris classes.

```js
() => {
  const sel = ".Polaris-Popover__Content";        // <- the element to assert
  const el = document.querySelector(sel);
  if (!el) return { error: "not found: " + sel };
  const r = el.getBoundingClientRect();
  const s = getComputedStyle(el);
  return {
    rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right), bottom: Math.round(r.bottom) },
    fontSize: s.fontSize, fontWeight: s.fontWeight, lineHeight: s.lineHeight,
    color: s.color, backgroundColor: s.backgroundColor,
    borderRadius: s.borderRadius, borderTopWidth: s.borderTopWidth, borderTopColor: s.borderTopColor,
    paddingTop: s.paddingTop, paddingRight: s.paddingRight, paddingBottom: s.paddingBottom, paddingLeft: s.paddingLeft,
    columnGap: s.columnGap, justifyContent: s.justifyContent, alignItems: s.alignItems, boxShadow: s.boxShadow,
  };
}
```

**To catch the trailing-icon-not-pinned bug:** measure the icon and its container,
then assert `iconRect.right ≈ containerRect.right − paddingRight` (±2px).
`justify-content: space-between` reads "correct" in CSS yet still centers a lone
trailing child — only the geometry exposes it.

```js
() => {
  const box = document.querySelector(".Polaris-Popover ...activator-box");
  const icon = box.querySelector(".Polaris-Icon");
  const b = box.getBoundingClientRect(), i = icon.getBoundingClientRect();
  return { gapToRight: Math.round(b.right - i.right), boxRight: Math.round(b.right), iconRight: Math.round(i.right) };
}
```

---

## Canonical recipes

### Select-style Popover trigger (label left, chevron pinned far-right)

`InlineStack align="space-between"` does **not** reliably pin a lone trailing
icon — it can center it. Use a growing label box instead, and put the width on
the **activator box itself** (Popover wraps the activator in a shrink-to-content
container, so an outer wrapper width is ignored):

```tsx
<Box width="<measured>px" borderWidth="0165" borderColor="border" borderRadius="<measured>"
     paddingInlineStart="<measured>" paddingInlineEnd="<measured>" paddingBlock="<measured>">
  <InlineStack blockAlign="center" wrap={false} gap="100">
    <Box width="100%"><Text as="span" variant="bodyMd">{value}</Text></Box>
    <Icon source={SelectIcon} tone="subdued" />
  </InlineStack>
</Box>
```

### Rich option list with an *inset rounded* hover band

The highlight is an **inset pill**, not edge-to-edge. Pad the list container
horizontally; that padding becomes the band's side gutter. Round each row and use
the **neutral** hover color:

```tsx
<Box paddingInline="200" paddingBlock="200">
  <BlockStack gap="0">
    {items.map((it) => (
      <Box key={it.id}
           background={it.active ? "bg-surface-hover" : undefined}  /* neutral #F7F7F7, not blue */
           borderRadius="200" paddingInline="300" paddingBlock="300">
        {/* row content */}
      </Box>
    ))}
  </BlockStack>
</Box>
```

### Scale check (do this before any measurement)

Measure a known 1px Polaris hairline (a card/input border) with
`measure.py edges`. If the border run is ~2px and control heights look ~2× the
table above, the reference is **2× (Retina)** — divide every measured px by 2
before mapping to tokens. Record `imagePxPerCssPx` and use it for `compose`.

---

## States & edges checklist (answer per interactive element)

- Hover / selected / active background: **inset pill or full-width fill?** corner
  radius? exact sampled color (neutral `#F7F7F7` vs blue `#F0F2FF`)?
- Trailing element (icon, count, toggle): flush to the edge, or measured gap?
  (assert geometry, not just `justify-content`.)
- Surface: border vs shadow vs none? border width (`0165` vs `025`)? radius?
- Text: size **and** weight separately — is the contrast from weight (≥550) or
  from color/tone? Default to color unless the measured weight says otherwise.
- Dividers, focus ring, disabled/empty states if the reference shows them.

---

## Example — the shape of a finished spec (a format to copy, not numbers to copy)

> ⚠️ **Illustrative only — not an answer key.** These are placeholders, not a
> solution for any real screen. Derive every number yourself with `measure.py` +
> `tokens.py` for *your* reference. If your target resembles this, you still
> measure it; matching this table is **not** "done".

A converged spec is a table of *measured* numbers mapped to tokens, plus the DOM
assertions that prove the build hit them. Generic shape, for a select-style
trigger opening an option list:

| Element | Spec (yours will differ — fill from measurement) |
|---|---|
| Reference scale | confirm 1× vs 2× first (`measure.py edges` on a 1px border) |
| Trigger | `Box` width `<measured>`px, `borderWidth="0165"`, `borderRadius="<measured>"`, label left, `SelectIcon` flush-right via `<Box width="100%">` |
| Overlay | Popover content wrapper `paddingInline`/`paddingBlock` = the list's hover-band gutter |
| Option label | variant from measured font px (13px→`bodyMd`, 14px→`bodyLg`); weight from measured weight (≥550→`medium`, else `regular`) |
| Secondary text | `tone="subdued"`, variant from measured px |
| Row | `borderRadius`, `paddingInline`, `paddingBlock` from measured insets |
| Hover band | sampled color → `tokens.py nearest-color` (neutral `#F7F7F7`=`bg-surface-hover` vs blue `#F0F2FF`=`bg-surface-emphasis`); inset = container padding; radius from the measured corner |

**Assertions that close the classic bugs** (run regardless of the element):

- **trailing icon:** `icon.right ≈ container.right − paddingRight` (±2px) — *not* "`justify-content` is space-between".
- **inset highlight:** `left-inset == right-inset` (symmetric pill, not edge-to-edge fill).
- **color:** `getComputedStyle(...).backgroundColor` == the sampled `rgb(...)` exactly.
- **text:** resolved `fontSize`/`fontWeight` == the variant you chose (remember 14px ≠ `bodyMd`'s 13px).

> A true regression fixture (a real reference image + its expected spec) belongs
> in a **held-out** test harness the agent does *not* read while solving — never
> inline here, or it becomes a copyable answer.
