# Asset register

This register complements `PROVENANCE.json`. Record exact license terms and a checksum for every third-party or externally sourced asset before committing it.

| Asset | Origin | Rights | Status |
|---|---|---|---|
| `foundations/design-tokens.json` | Original | Repository MIT license | Initial |
| `foundations/tokens.css` | Original | Repository MIT license | Initial |
| `foundations/component-library.json` | Original | Repository MIT license | Specified |
| `coin-it/assets/coin-it-foundation.svg` | Original | Repository MIT license | Concept |
| `artflow-infinite/assets/artflow-living-core.svg` | Original | Repository MIT license | Concept |

## Required record for future external assets

- Asset ID and repository path
- Creator / rights holder
- Canonical source URL
- Acquisition date
- Exact license name, version, and license URL
- Attribution text, if required
- Permission to modify and redistribute
- Modifications made
- SHA-256 of source and committed file
- Verification date and reviewer
- Any restrictions or expiry

Do not assume that a public URL grants redistribution rights. When rights are unclear, retain a source link and do not commit the asset itself.
