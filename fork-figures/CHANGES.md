# Changes in this fork

One commit on branch [`grid-support-to-ispyb`](https://github.com/kyledent/scaup-backend/tree/grid-support-to-ispyb),
on top of upstream `master`: **Send grid material, foil, mesh and hole size to ISPyB**.

## What changed

`src/scaup/models/samples.py`:

- `build_support(details)` joins the sample's `supportMaterial`, `foil`, `mesh` and `hole` into
  one line, e.g. `Quantifoil gold, Holey carbon, 300 mesh, R 1.2/1.3`.
  - Blank fields are left out.
  - The mesh number is followed by " mesh".
  - A sample with none of the four fields gets `null`.
  - The result is cut at 255 characters, the proposed width of the column; the form's own
    options never come close.
- `SampleExternal`, the model SCAUP sends to Expeye, gains a `support` field. It is filled for
  every sample, cryo-EM and MX alike.

### Records saved before 2024-10-11

The sample form renamed its fields on 2024-10-11: the material used to be saved as `foil` and
the foil as `film`. Records saved before then were not migrated, and SCAUP's own test data
contains them. When `film` is present and `supportMaterial` is not, `build_support` reads the
old keys, so an older grid is not described with its material in place of its foil.

## Tests

`tests/shipments/test_push.py`:

- the exact request body of an existing test now includes the `support` it derives from the
  test data;
- a new parametrised test checks four cases: all four fields, some fields blank, the old field
  names, and no grid fields at all.

`tests/shipments/samples/test_create.py`: the expected body includes `"support": null`.

The suite (225 tests) passes against the database image in `database/`, run as
`.github/workflows/_integration.yml` runs it, and `ruff format`, `ruff check` and `mypy` are
clean.

## Before deploying

- **ISPyB:** `BLSample.support` is 50 characters wide today, and 801 of the 1,512 descriptions
  the form can produce are longer. The column must be widened first; see
  [kyledent/ispyb-database](https://github.com/kyledent/ispyb-database/tree/blsample-support-length).
- **Expeye:** its sample model has no `support` field yet. If Expeye rejects unknown fields,
  every push would fail until it accepts this one.

The full order is in [SCHEME.md](SCHEME.md#order-of-deployment).
