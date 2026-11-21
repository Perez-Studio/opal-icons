# Drawing rules

Every Opal icon follows the same rules, so the set reads as one family at 14–24 px and lines up with text on iOS.

## Grid and layers

- **Canvas:** 24 × 24 units (`viewBox="0 0 24 24"`). Centre is (12, 12).
- **Two layers**, both in `currentColor`:
  - **Fill** (optional): a soft shape under the outline at `fill-opacity="0.12"`.
  - **Outline**: `stroke-width="1.6"`, `stroke-linecap="round"`, `stroke-linejoin="round"`, no fill.
- **One line weight.** Every outline uses 1.6. No icon gets a heavier or lighter line, and the SF Symbols keep this weight at every font weight. `tools/audit.py` fails any icon that breaks this, with no exceptions.
- **Paths only.** Draw each layer as a single `<path>`: no groups, transforms, circles or rects in the SVG. Dots are zero-length segments (`M12 16v.01`) so they get round caps.

## Size and position

These are checked by `tools/audit.py`. Existing exceptions, mostly small glyphs like carets and maths signs, are listed in `tools/audit-baseline.json`.

- **Full shapes** (frames, circles, objects) fill about 17 units, at most 18 units of path (19.6 with the stroke). A typical frame runs from 3.5 to 20.5.
- **Line glyphs** (arrows, chevrons, text marks) should still read: at least about 13.4 units of path (15 with the stroke).
- **Centring:** the drawn box (fill and outline, including stroke) is centred on (12, 12) within ±0.75.
- **Spacing:** separate strokes stay at least about 2.25 units apart, centre to centre, so the gap stays open up to weight 2.0. The audit flags anything closer than 2.24, except strokes that touch or cross.

## Style

- Draw original icons from the concept, not by tracing SF Symbols or other sets.
- Reuse the shared shapes in `tools/opal_shapes.py` (page, frame, cursor, folder and others) so related icons match.
- Rounded corners are usually 1.5–2 units on frames and 1 unit on small parts.
- Check every new icon at 132, 40 and 16 px (`tools/sheet.py`) before adding it. At 16 px each icon should still read as its idea and not as another icon.

## SF Symbols mapping

`sh tools/make_symbols.sh` turns each outline into a custom SF Symbol:

- **Outline only.** The 1.6 stroke is turned into a filled outline with CoreGraphics, and overlaps are merged. The 12% fill layer is left out, because monochrome symbols draw every layer at full strength.
- **Placement.** 1 grid unit = 4.15 template units. The 24-unit square becomes the symbol's left and right margins, and the icon is centred on the cap height of the small scale (cap height 70.459), so it sits on the text baseline like a system symbol.
- **Weights.** Ultralight, Regular and Black share one drawing, so the line weight doesn't change with font weight. Xcode scales the small drawing for the medium and large symbol scales.
