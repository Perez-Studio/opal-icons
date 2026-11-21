# Opal Icons

The icon set for Admiral and Downballot: a 24 px grid, one 1.6 px rounded line for every icon, and a soft fill at 12% of the line colour.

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

Both packages publish to GitHub Packages, so projects need this line in their `.npmrc`:

```
@perez-studio:registry=https://npm.pkg.github.com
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
