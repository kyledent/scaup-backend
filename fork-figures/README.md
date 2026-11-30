# SCAUP: grid support to ISPyB

This fork makes SCAUP send each grid's material, foil, mesh and hole size to ISPyB when a
shipment is pushed, as one line in `BLSample.support`. Until now these stayed in SCAUP's own
database, so acquisition and processing software could not see them.

![How SCAUP writes a grid's support](figures/support_text.svg)

It is one part of a scheme that carries grid details from sample shipping to the microscope:

![Grid details from sample shipping to the microscope](figures/scheme_overview.svg)

## Documents

| Document | What it covers |
|---|---|
| [SCHEME.md](SCHEME.md) | The whole scheme across the three forks: data path, files, deployment order, what is not covered |
| [CHANGES.md](CHANGES.md) | What this fork changes and how it was tested |
| [MANIFEST.md](MANIFEST.md) | Every figure, the function that draws it, and the command that regenerates it |

## Branches

| Branch | Purpose |
|---|---|
| [`grid-support-to-ispyb`](https://github.com/kyledent/scaup-backend/tree/grid-support-to-ispyb) | The change itself, kept ready for review |
| [`fork-figures`](https://github.com/kyledent/scaup-backend/tree/fork-figures) | The change plus this folder |
