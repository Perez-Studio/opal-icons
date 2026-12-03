# Opal Icons: notes for agents

- **Sources:** `svg/<name>.svg` is the drawing for each icon. `icons.json` holds metadata only. `tools/opal_data.py` merges the two.
- **Generated files:** `opal-icons.svg`, `docs/icons.md`, `docs/browser.html` (template: `tools/pages/browser.html`), `docs/previews/`, `docs/triage.md`, the files under `packages/*/src`, `Sources/OpalIcons/OpalIconData.swift` and `Sources/OpalIcons/Resources/` are generated. Never edit them by hand: run `python3 -I tools/build_packages.py`, and on macOS `sh tools/make_symbols.sh`.
- **Rules:** follow [docs/drawing-rules.md](docs/drawing-rules.md). Every outline is `stroke-width="1.6"` with round caps and joins on a 24×24 grid. `python3 -I tools/audit.py` must pass.
- **New batches:** follow [docs/workflow.md](docs/workflow.md). Keep drawing scripts in `tools/batches/`, not in a temp folder (one was wiped once and the old tools were lost).
- **Before pushing:** run `python3 -I tools/audit.py`, `python3 -I tools/build_packages.py --check`, `python3 -I tools/update.py verify`, `python3 -I tools/triage.py --check`, `npm run build && npm test`, and `swift test`.
- **CI** runs on self-hosted runners (`[self-hosted, homelab]`). Releases come from `vX.Y.Z` tags on `main`.
