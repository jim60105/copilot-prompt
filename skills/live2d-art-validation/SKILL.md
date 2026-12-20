---
name: live2d-art-validation
description: Check Live2D source art before rigging. Compare a PNG, a flattened PSD export or registered SVG renders against approved art. Use for layer recomposition, silhouette overlap, contour offsets, repaint drift, missing details, matte halos and gaps behind removable clothes.
---

# Validate registered artwork

Set `S` to this skill's absolute directory. Run [compare.py](scripts/compare.py) locally with Python 3.10+, Pillow, NumPy and SciPy. Keep the approved reference read-only. Use a fresh report directory per check.

## Establish the comparison

1. Record which change is intentional, the approved reference, canvas coordinates, density and visible layer set. Use decoded 8-bit PNGs in the same color space. Export PSD masks, blend modes and adjustment effects in the authoring application before comparing. Keep a transparent isolated render for silhouette checks.
2. Confirm scale and position using two distant unchanged anchors. Do not auto-align on the feature under review. Stop on a mismatched crop, color profile, camera or unknown origin.
3. Define limits before measuring. Use exact equality for unchanged regions and lossless round trips. Set contour tolerances from the approved stroke or seam clearance at display scale. A large garment can lose a thin strap without much change in overlap.

## Select a check

**Recomposition.** Supply an approved composite and a candidate PNG or a layer manifest. Add `--under clean.png` only when the clean underlying surface is missing from the candidate. Require the same backing as the reference.

```sh
python3 "$S/scripts/compare.py" original.png parts/layers.json rebuilt --max-delta 0
```

Use this interchange format for simple source-over layers, back to front. Resolve filenames inside the manifest directory. Set `x,y` to the crop's top-left corner on the logical canvas. Give each texture an integer pixel density and a size divisible by that density. Set `--scale 2` for a reference twice the logical dimensions. Compare at native density before reducing to display scale; the helper uses a box filter per layer.

```json
{
  "canvas": [640, 800],
  "layers": [
    {"id":"Sleeve", "file":"sleeve.png", "x":80, "y":180, "density":1},
    {"id":"Cuff", "file":"cuff.png", "x":92, "y":310, "density":2}
  ]
}
```

**Redraw.** Compare isolated transparent silhouettes, including holes. For a part allowed one reference pixel of boundary drift, run:

```sh
python3 "$S/scripts/compare.py" traced-source.png render.png contour --alpha 128 --max-edge 1
```

Read `edges.png` with cyan for reference-only edges, magenta for candidate-only edges and white for overlap. Inspect both worst `(x,y)` positions in `metrics.json`. Distances measure nearest boundary pixel centers in each direction, including the 95th percentile and maximum. Use `--min-iou` for an agreed intersection-over-union floor. Check a second alpha threshold for translucent edges. Never judge a part from the alpha of an opaque background.

**Protected pixels.** Compare an approved parent against a new outfit pass. Paint an independent protection mask over areas that must remain fixed. White (128 or higher) demands exact equality including alpha and hidden RGB. Use the original protection intent; deriving this mask from observed differences would hide drift.

```sh
python3 "$S/scripts/compare.py" parent.png locked.png identity --protect preserve.png --pixels-only
```

Open `protected-changes.png` for violations. Check the same eye centers and cheek patches on both frames. Stop if the allowed edit overlaps a landmark that should remain fixed. Repair the mask or regenerate the pass.

## Review evidence and route failures

- Inspect `candidate.png` and `delta.png`. Read delta as the maximum absolute change across premultiplied RGB and alpha per pixel, on a 0–255 scale. Inspect `worst_xy` even when the mean is small. Increase contrast on a copy for faint errors. For missing or contradictory metadata, return to layer assembly before adjusting the artwork.
- For a colored rim visible mainly on dark backing, inspect the original semi-transparent edge RGB. For paired contours displaced by the same amount across a part, check offset and density. For missing holes or broken strands, inspect the source mask before changing the renderer.
- Toggle each occluder off and shift it through the planned travel in both directions. Inspect exposed paint, endpoints and contact shadows on light, dark and saturated backgrounds. Mark coverage unverified if travel bounds are unknown. Test runtime deformation separately after rigging.

Treat exit 1 as a failed comparison and exit 2 as invalid input or setup. Investigate an empty silhouette; for intentionally transparent comparisons use `--pixels-only`. Exit 0 means the requested checks passed. Without explicit limits, treat numeric results as measurements, not approval. Deliver the report directory with a decision for each check, the worst discrepancy, allowed exceptions and any untested views.
