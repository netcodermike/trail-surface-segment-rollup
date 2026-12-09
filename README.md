# Trail Surface Segment Rollup

Aggregate synthetic distance-marked trail segments by surface and find gaps or overlaps.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

Run `python app.py sample.json --csv` to export every consecutive span, including classified
surfaces, disputed spans, and gaps. Redirect to a file if needed. The `surfaces` and `segments`
columns contain JSON arrays, keeping labels with commas or quotes unambiguous.

## Input and interpretation

Set `length_m` for the survey and provide `segments` with a unique `id`, start `from_m`, end `to_m`, and a surface name. Positions increase from zero along the trail. Distances can be fractional meters to millimeter resolution. Segment endpoints may touch.

The rollup reports segments by half-open distance span. Overlapping measurements with the same surface count once for that surface. Where the assigned surfaces differ, the contested distance is reported separately. Unrecorded distance is listed as gaps. The classified, conflicted, and gap totals partition the entire trail.
