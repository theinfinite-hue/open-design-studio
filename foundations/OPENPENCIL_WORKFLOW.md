# OpenPencil workflow

OpenPencil is the preferred editable design workspace. This repository remains the independent source-of-truth backup.

## Current interoperability

The repository currently stores portable SVG, JSON, CSS, and Markdown source. These files are suitable inputs for a design workflow, but the component inventory has not yet been imported into a native `.pen` document or validated inside the editor.

## Workflow

1. Open the repository's SVG assets and inspect their layer structure.
2. Import SVG artwork as editable layers where supported.
3. Rebuild reusable controls as native components with variants, properties, and responsive constraints.
4. Map the JSON tokens to editor variables/styles.
5. Save native OpenPencil documents under the product's `designs/` directory.
6. Export preview assets and verify that source and exports agree.
7. Record native document paths, export paths, tool/editor version, date, and verification result in the provenance register.

## Acceptance checks

- Source remains editable and is committed beside exports.
- Coin It! and ArtFlow Infinite retain distinct visual identities.
- Component states and variants are documented.
- Mobile layout remains usable at narrow widths.
- Keyboard, touch, focus, disabled, and reduced-motion behavior are represented.
- Exported SVGs parse and render without missing linked assets.
- No third-party asset is committed without a verified redistribution basis.
