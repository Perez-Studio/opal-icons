# How the set grows

New icons arrive in batches of about 50, chosen from SF Symbols families that Opal doesn't cover yet. Each batch is picked, drawn, checked, added to the repo and reviewed.

## The data

| File | What it holds |
| --- | --- |
| `svg/<name>.svg` | The drawing for each icon (fill path and outline path). This is the source; edit these. |
| `icons.json` | Metadata for each icon: `label`, `category` (`concepts`, `interface`, `mockups`, `batch1`…), `status` (`set`, `draft`, `mockup`), `sources` and `note`. Also `aliases` (mockup names that map to an icon), `missing`, and `batchN` pick lists. |
| `sf-symbols.json` / `.csv` | Every SF Symbols family (3,802, from 9,524 names) with its status: `covered` (Opal has an icon), `todo`, `apple` (restricted to Apple products; never drawn) or `type` (numbers and letters in shapes; generated from type). Picked families carry `batch` and `batchName`. |

`tools/opal_data.py` merges `svg/` and `icons.json` so every tool sees each icon with its `fill` and `stroke` paths.

## 1. Pick a batch

Start from the batch's GitHub issue, which lists its families from [docs/triage.md](triage.md). `tools/triage.py` sorts every undrawn family into `relevant`, `twin` (a renamed copy of a covered family), `maybe` or `out`, and groups the relevant ones into batches. Correct it with `tools/triage-overrides.json`.

The picks should be families with `status: "todo"` in `sf-symbols.json` that matter to the products:

- **Admiral**: a coding-agent desktop app (agent work, files, windows, computer use, security).
- **Downballot**: a campaign CRM (voters, canvassing, events, outreach, issue tags).
- **Shared**: charts, text formatting, layout, arrows, status.

Skip any family whose idea Opal already has under another name: check the icon names and aliases in `icons.json` first. Record the picks in `icons.json` as `batchN: [{name, sfFamily, sf, product, why}]`, and set `batch` and `batchName` on those families in `sf-symbols.json` and the CSV.

> The old picker script was lost with a temporary folder. A new one should read `sf-symbols.json` (it has every variant name and the Apple-only flags), check names against `icons.json`, and write the pick list. Until then, picks are made by hand as above.

## 2. Draw it

Write `tools/batches/draw_batchN.py`, using `tools/batches/draw_batch14.py` as the model. It imports the helpers from `tools/opal_shapes.py`:

- `rr`, `circ`, `star`, `arc_seg`, `spark`, `arrowhead`, `dots_ring`: basic shapes
- `rotate(d, deg, cx, cy, s, mirror, tx, ty)`, `transform(d, s, dx, dy)`, `T` (scale from the origin) and `C` (scale about the centre)
- `S(name)` and `F(name)`: an existing icon's outline and fill, for reuse
- `PAGE`, `PAGE_S`, `FRAME`, `CURSOR`: shared parts

Run it to write `tools/batches/batchN_icons.json` (`name → [label, fill, stroke, sf_hint]`).

## 3. Check it

```bash
python3 -I tools/batches/draw_batchN.py
python3 -I tools/check.py tools/batches/batchN_icons.json          # size, centring, spacing
cd tools && python3 -I pairs.py batches/batchN_icons.json <names>  # which strokes are too close
python3 -I tools/sheet.py tools/batches/batchN_icons.json <outdir> # contact sheets at 132, 40 and 16 px
```

On macOS, render the sheets with `qlmanage -t -s 1200 -o <outdir> <outdir>/s0.svg`. Fix every problem, then look at every icon. Redraw any that read as something else at 16 px, or that repeat an existing icon.

## 4. Add it

```bash
python3 -I tools/update.py drawn N "One-line description of the batch for the Opal Icons page."
python3 -I tools/build_packages.py   # sprite, React, Svelte, Swift names
sh tools/make_symbols.sh             # SF Symbols (macOS)
python3 -I tools/triage.py           # drops the drawn families from the triage
python3 -I tools/audit.py
```

`update.py drawn` writes `svg/<name>.svg` for each icon, adds the metadata to `icons.json` with status `draft`, marks the families `covered` in `sf-symbols.json` and the CSV, and rewrites both review pages in `tools/pages/`. `update.py verify` checks the pages still match the repo data.

### Icons with no SF Symbols family

Brand logos have no SF Symbols family, so they skip the pick list and sit in their own `brands` section. Draw them in `tools/batches/draw_brands.py`, name them `logo-<brand>`, check them as in step 3, then run:

```bash
python3 -I tools/update.py section brands Brands "Section blurb for the Opal Icons page."
```

Follow it with the same `build_packages.py`, `make_symbols.sh` and `audit.py` steps as a batch.

## 5. Review pages

`tools/pages/` holds two HTML pages that are published as private Claude artifacts:

- **Opal Icons** (`opal-icons.html`): every icon by section and batch, with SVG and React code for each.
- **SF Symbols Coverage** (`sf-symbols.html`): every SF Symbols family, its status and the Opal icon drawn for it, filterable by batch.

Republish both after each batch. Reviewers use them to approve drafts. To promote a draft, set its `status` to `"set"` in `icons.json`; the next release notes list it under "Promoted".

## 6. Release

Merge to `main`, then tag. See [Releasing](../README.md#releasing).

## Tools

| Script | Purpose |
| --- | --- |
| `tools/opal_data.py` | Reads and writes the drawings and metadata |
| `tools/opal_shapes.py` | Drawing helpers and shared shapes |
| `tools/check.py` | Audit a batch file before adding it |
| `tools/audit.py` | Audit the whole set: line weight (strict), size, centring, spacing (against `audit-baseline.json`) |
| `tools/pairs.py`, `bounds.py`, `gaps.py` | Geometry used by the audits; `pairs.py` shows which strokes are too close |
| `tools/sheet.py` | Contact sheets for visual review |
| `tools/update.py` | Add a drawn batch to the repo and rebuild the review pages; `verify` checks them |
| `tools/build_packages.py` | Generate the sprite, React, Svelte and Swift sources; `--check` for CI |
| `tools/make_symbols.sh` + `tools/symbols/` | Generate the SF Symbol templates (macOS, CoreGraphics) |
| `tools/triage.py` | Sort undrawn families and write `docs/triage.md`; `--check` for CI |
| `tools/release_notes.py` | Release notes for a tag |

## CI

`.github/workflows/ci.yml` runs on every pull request and on pushes to `main`. `.github/workflows/release.yml` runs on version tags. Both use the org's self-hosted Linux runners (`[self-hosted, homelab]`):

- **Audit and generate:** `audit.py`, `build_packages.py --check` (which also catches stale SF Symbols and the catalogue in `docs/icons.md`), `update.py verify` and `triage.py --check`.
- **React and Svelte:** `npm ci`, build and test.
- **Swift:** installs Swift 6.0 with swiftly if the runner has none, then `swift build` and `swift test`. On Linux this covers the icon list and symbol templates. The SwiftUI and UIKit helpers are tested on a Mac.
