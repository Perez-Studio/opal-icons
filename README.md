# Opal Icons

The icon set for Admiral, Downballot and Hacienda: a 24 px grid, one 1.6 px rounded line for every icon, and a soft fill at 12% of the line colour.

## Status

Latest release: **v0.0.1**. See the [release](https://github.com/Perez-Studio/opal-icons/releases/tag/v0.0.1).

- **914 icons:**
  - 90 reviewed (`set`), from the original Admiral set: 48 concept icons and 42 interface icons.
  - 811 drafts from batches 1–15 and 26, waiting for design review.
  - 4 brand logos (LinkedIn, GitHub, Dribbble and X), also drafts.
  - 9 found in mockups and not yet added to the set.
- **SF Symbols coverage:** of 3,802 families, 857 have an Opal icon and 2,530 are still to draw. 287 are restricted to Apple products and 128 come from type, so neither group gets drawn. Of the 2,530, 545 are relevant to the products ([docs/triage.md](docs/triage.md)).
- **59 aliases** map names used in the mockups and in Hacienda to existing icons. Weak matches are marked for their own icon.

More detail:
- [docs/icons.md](docs/icons.md): every icon with a preview, by section.
- [docs/browser.html](docs/browser.html): open it locally to search every icon and group by batch, category, product or status.
- [docs/triage.md](docs/triage.md): the undrawn SF Symbols families sorted into relevant, twins, maybe and out of scope, with the proposed batches 15–25. Each batch has a GitHub issue; the [roadmap issue](https://github.com/Perez-Studio/opal-icons/issues/21) tracks them all.
- [docs/drawing-rules.md](docs/drawing-rules.md): the grid, line weight, size and spacing rules, and how icons map to SF Symbols.
- [docs/workflow.md](docs/workflow.md): picking, drawing, checking and adding a batch, the review pages, the tools and CI.

## What's where

- `svg/<name>.svg` is the source drawing for each icon: a 24×24 SVG with an optional fill path and one outline path (`stroke-width="1.6"`, round caps and joins). Edit these.
- `icons.json` holds the metadata: label, status (`set`, `draft` or `mockup`), aliases, missing icons and the batch pick lists.
- `opal-icons.svg` is a generated sprite with every icon as a `<symbol>`.
- `packages/react`, `packages/svelte` and the Swift package (`Package.swift`, `Sources/OpalIcons`) are generated from the two sources above.
- `sf-symbols.json` / `sf-symbols.csv` track which SF Symbols families Opal covers; `tools/` holds the helpers, audits and generators.

Every icon ships, whatever its status. Check `iconMeta` (React), `icon.status` (Svelte) or `OpalIcon.status` (Swift) if a screen should only use reviewed icons.

## Using the icons

### SVG files

Use `svg/<name>.svg` directly. Both layers use `currentColor`, so they take the surrounding text colour.

### Sprite

```html
<svg width="24" height="24"><use href="opal-icons.svg#session"/></svg>
```

### React

```bash
npm install @perez-studio/opal-icons-react
```

```tsx
import { SessionIcon, NewSessionIcon } from '@perez-studio/opal-icons-react';

<SessionIcon size={20} />
<NewSessionIcon fill={false} title="New session" />
```

### Svelte

```bash
npm install @perez-studio/opal-icons-svelte
```

```svelte
<script>
  import { OpalIcon, sessionIcon } from '@perez-studio/opal-icons-svelte';
</script>

<OpalIcon icon={sessionIcon} size={20} />
```

Both packages publish to GitHub Packages, and they're private, so a project needs two things:
- this in its `.npmrc`;
- a GitHub token with `read:packages` in `NODE_AUTH_TOKEN`: a personal access token locally, or the workflow's `GITHUB_TOKEN` in Actions, once the package grants that repository access.

```
@perez-studio:registry=https://npm.pkg.github.com
//npm.pkg.github.com/:_authToken=${NODE_AUTH_TOKEN}
```

### Swift (SF Symbols)

Add `https://github.com/Perez-Studio/opal-icons.git` as a Swift package. Every icon is a custom SF Symbol in the package's asset catalog, so it sizes with text, sits on the baseline like a system symbol and follows `.font`, `.imageScale` and `.foregroundStyle`:

```swift
import OpalIcons

Image(opal: .session)
    .font(.body)
    .foregroundStyle(.secondary)

Label("Sessions", opal: .session)

UIImage(opal: .newSession, with: UIImage.SymbolConfiguration(textStyle: .headline))
```

The symbols keep Opal's single line weight at every font weight, and they are outline-only: SF Symbols draw every layer at full strength in monochrome, so the 12% fill layer is left out.

## Changing icons

1. Edit or add `svg/<name>.svg` (and its metadata in `icons.json`), or draw a batch with the helpers in `tools/`.
2. `python3 -I tools/audit.py` checks the line weight (1.6, round caps and joins, 24×24 grid, no exceptions), plus size, centring and stroke spacing.
3. `python3 -I tools/build_packages.py` regenerates the sprite and the React, Svelte and Swift sources.
4. On a Mac, `sh tools/make_symbols.sh` regenerates the SF Symbols (it outlines the strokes with CoreGraphics).

For a whole batch (picking, drawing helpers, contact sheets and the review pages), follow [docs/workflow.md](docs/workflow.md).

CI runs the audit and checks that the generated files and SF Symbols are up to date on every pull request, then builds and tests the React, Svelte and Swift packages.

## Releasing

Tag a commit on `main` and push the tag:

```bash
git tag v0.2.0 && git push origin v0.2.0
```

The release workflow then audits the drawings, builds and tests the packages, and:

- publishes `@perez-studio/opal-icons-react` and `@perez-studio/opal-icons-svelte` to GitHub Packages at that version;
- makes the tag the Swift package version;
- creates a GitHub release with notes listing icons added, promoted, redrawn and removed, plus a zip of `svg/` and the sprite.

Icon names are part of the API. Adding or redrawing icons is a minor or patch release; removing or renaming one is a major release (the notes flag it). Preview the notes with `python3 -I tools/release_notes.py v0.2.0`.

## Known gaps

- **Drafts need review.** 815 icons are drafts. Promote one by setting its `status` to `"set"` in `icons.json`.
- **No batch picker.** The script that picked batches was lost; picks are made by hand from `sf-symbols.json` for now (see [docs/workflow.md](docs/workflow.md)).
- **SF Symbols are outline-only.** There are no filled variants yet for screens that want the soft-fill look on iOS.
- **Not in the apps yet.** Admiral and Downballot still draw their icons inline; they should move to the packages, using the aliases in `icons.json` to map old names.
