# Open Design Studio

A lightweight, open-format design and asset library for the **OpenPencil** workflow.

This repository is the durable source of truth for original design assets, reusable foundations, source files, and provenance. It is intentionally separate from the ArtFlow Infinite and Coin It! application repositories.

## Workspace

- **Design editor:** [OpenPencil](https://openpencil.dev/)
- **Project source:** [open-pencil/open-pencil](https://github.com/open-pencil/open-pencil)
- **Live exploration:** [MagicPath workspaces](integrations/WORKSPACES.md)
- **Asset generation ledger:** [OpenArt pipeline](integrations/ASSET_PIPELINE.md)
- **License:** OpenPencil editor and core packages are MIT-licensed; see the upstream project for component-specific terms.
- **Formats:** Prefer editable SVG, JSON, CSS, and native OpenPencil documents. Keep exports reproducible from source.

## Repository map

- foundations/ — shared tokens and cross-project design primitives.
- coin-it/ — Coin It! identity, coin systems, templates, and interaction concepts.
- artflow-infinite/ — ArtFlow Infinite living-core identity, motion, and visual systems.
- provenance/ — asset origins, licenses, modifications, and verification records.
- integrations/ — links and operational records for connected design/asset tools.

## Working standard

Every contribution follows **Observe · Discover · Build**:

1. Observe and measure the reference, behavior, or design problem.
2. Discover by testing interpretations and recording evidence versus hypotheses.
3. Build editable, reproducible assets and validate them in their target workflow.

## Asset guarantees and limits

Original assets in this repository are maintained as editable source wherever practical. Third-party assets are included only when their license permits redistribution, with attribution and license records. A source URL alone is not proof of redistribution rights. No workflow can guarantee perpetual availability of third-party hosting or future license terms; independent source copies and provenance records reduce that dependency.

See [ASSET_POLICY.md](ASSET_POLICY.md) and [provenance/PROVENANCE.json](provenance/PROVENANCE.json).
