# Figures

Every figure in this folder is drawn by [`make_figures.py`](make_figures.py) (Python
standard library only). To redraw them all, from the repository root:

```bash
python3 fork-figures/make_figures.py --fork scaup-backend --out fork-figures/figures
```

The same command prints the description counts quoted in the documents.

| Figure | Drawn by | Shows |
|---|---|---|
| [`figures/scheme_overview.svg`](figures/scheme_overview.svg) | `scheme_overview()` | The whole scheme, with this fork's part highlighted |
| [`figures/export_flow.svg`](figures/export_flow.svg) | `export_flow()` | One export of the cassette layout |
| [`figures/deployment_order.svg`](figures/deployment_order.svg) | `deployment_order()` | Order of deployment across the forks |
| [`figures/support_text.svg`](figures/support_text.svg) | `support_text()` | How SCAUP builds a grid's support line |
