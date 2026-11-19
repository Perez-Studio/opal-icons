# Opal Icons

The icon set for Admiral and Downballot: a 24 px grid, 1.6 px rounded strokes, and a soft fill at 12% of the line colour.

- `icons.json` is the source of truth: every icon's fill and stroke paths, its status (`set`, `draft` or `mockup`), aliases and the batch pick lists.
- `sf-symbols.json` / `sf-symbols.csv` track which SF Symbols families Opal covers.
- `tools/` holds the drawing helpers, audits and page builders (see `tools/update.py`).

## Using the icons

Every icon has a status: `set` (reviewed), `draft` (drawn in a batch, waiting for review) or `mockup` (found in a mockup, not yet in the set). All of them ship; check `iconMeta` (React), `icon.status` (Svelte) or `OpalIcon.status` (Swift) if a screen should only use reviewed icons.

### SVG

Plain files in `svg/`, one per icon. Both layers use `currentColor`, so they take the surrounding text colour.

### React

```bash
npm install @perez-studio/opal-icons-react
```

```tsx
import { SessionIcon, NewSessionIcon } from '@perez-studio/opal-icons-react';

<SessionIcon size={20} />
<NewSessionIcon strokeWidth={2} fill={false} title="New session" />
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

### Swift (SwiftUI)

Add `https://github.com/Perez-Studio/opal-icons.git` as a Swift package, then:

```swift
import OpalIcons

OpalIconView(.session, size: 20)
    .foregroundStyle(.secondary)
```

## Changing icons

1. Edit `icons.json` (or draw a batch with the helpers in `tools/`).
2. `python3 -I tools/audit.py` checks size, centring and stroke spacing.
3. `python3 -I tools/build_packages.py` regenerates `svg/`, the React and Svelte icon modules and the Swift data.

CI runs all three on every pull request, then builds and tests the React, Svelte and Swift packages.
