# OpenAnima Hub

Official community catalog & downloadable extension repository for **[OpenAnima](https://github.com/fobakic/OpenAnima)**.

## Categories

| Folder | Category | Who can publish? | Description |
| :--- | :--- | :--- | :--- |
| `packs/png/` | `PNG` | Community & Maintainer | Static transparent overlays |
| `packs/jpg/` | `JPG` | Community & Maintainer | Images (can use built-in Chroma Key Studio) |
| `packs/gif/` | `GIF` | Community & Maintainer | Animated GIF overlays |
| `packs/apng/` | `APNG` | Community & Maintainer | True-alpha animated PNG overlays |
| `packs/pets/` | `Pets` | Community & Maintainer | Interactive `.opanim` desktop pet packs (animations + effects + Blueprints) |
| `packs/packages/` | `Packages` | **Maintainer only (`fobakic`)** | Optional modular runtime extensions (e.g. AI Background Removal / ONNX) kept separate so core stays ~6.9 MB |

## How Community Authors Can Publish

1. **Pull Request (recommended)**:
   - Place your file in the matching folder: `packs/png/`, `packs/jpg/`, `packs/gif/`, `packs/apng/`, or `packs/pets/`.
   - Optionally add `<filename>.meta.json` beside images (`name`, `author`, `description`, `version`) — `.opanim` pet packs automatically read metadata from their internal `manifest.json`.
   - Open a PR! GitHub Actions validates the format and updates `index.json` automatically upon merge.
   - Pull requests from external contributors targeting `packs/packages/` are **automatically rejected**.
2. **GitHub Issue**:
   - Use the **Submit Community Pack** issue template (available for `PNG`, `JPG`, `GIF`, `APNG`, and `Pets`).
