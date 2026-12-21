---
name: live2d-art-separation
description: Split illustrations or aligned repaint passes into registered Live2D layers. Use for PNG cutouts, missing PSD layers, garment isolation, fringe halos, matte repair, contact shadow separation and painting behind moving parts.
---

# Separate artwork without losing registration

For vector artwork, identify surfaces and hidden contours in the original illustration. Trace each independently moving surface as a named SVG group at the original canvas coordinates. Keep local references intact and extend hidden paint through the full travel of the occluder. Review the master and the posed rig. Skip the cutout, matte and edge-repair commands below.

Keep the original untouched. Work locally on an 8-bit copy in one color space. Record the canvas size, top-left origin, draw order and character-relative left/right. Use a fresh output directory for each attempt. Set `S` to this skill's absolute directory. Run [cut_layer.py](scripts/cut_layer.py) with Python 3, Pillow, NumPy and SciPy.

## Choose the source of the boundary

1. Hide each proposed front part. Mark which surfaces move independently and which details must stay attached. Give the outer line to one surface. Split an arm behind a lapel and a hand in front of it if draw order changes along the limb.
2. For **one flat picture**, trace the visible contour or refine a segmentation mask manually at native size. Store coverage in an 8-bit grayscale PNG, white inside, black outside. Preserve gray edge coverage. Mark hidden contours as unknown. Stop for a mask if two materials merge and the boundary is ambiguous.
3. For **an aligned repaint**, compare the immediate parent and result on the same opaque backing. Blink between them over protected landmarks. Reject any rescaling, pose shift or global grade. Start with the edit mask as a search area, not a finished matte.
4. For **existing transparent art**, supply an inclusion mask. Use solid white over existing antialiasing so multiplying alpha does not thin the edge twice.

```sh
python3 "$S/scripts/cut_layer.py" drawing.png collar-matte.png Collar collar-cut
python3 "$S/scripts/cut_layer.py" jacket.png edit-zone.png Jacket jacket-draft \
  --before shirt.png --diff 12 --hsv 190,240,20,100,20,100 --min-area 20 --outline 2
```

Use the second command to seed a blue garment. Measure the maximum per-channel change in an unchanged patch and put `--diff` just above that noise. Sample the material in highlights and folds. Specify hue bounds in degrees and saturation/value bounds in percent. Repeat `--hsv` to include another material, or use a wrapped hue such as `345,15,30,100,20,100` for red. Omit color limits for a clean isolated change.

Inspect `selection-mask.png` on the full canvas. Increase `--outline` only enough to recover adjoining changed ink. Lower `--min-area` for detached buttons. Use `--hole` in square pixels only for small enclosed gaps known to be garment pixels. Keep it zero for lace. Recover same-color regions, unchanged pixels and soft edges by painting the mask, then rerun without `--before` on the approved drawing. Do not treat the binary difference as measured edge opacity.

## Repair edges and hidden paint

- For a known flat matte baked into opaque RGB, supply the actual soft coverage and `--background '#ffffff'` for white. Work in the space where the compositing occurred. The tool solves `F = B + (C - B) / alpha` and borrows nearby color below 32/255 alpha. Check fine strands for color bleeding. Avoid unmixing straight RGBA or textured backgrounds. Repaint contaminated edges from the same material instead.
- Move the front piece to both limits of relative travel. Trace the union of exposed gaps. Continue the rear surface across that region plus a filtering margin. Follow stroke tangents and grain. Stop for redraw when no source establishes the hidden silhouette. Keep the guesses on editable layers.
- Move cast shadows onto separate clipped layers. Hide the object casting each shadow and check that no stain remains on the receiver. Toggle pieces over black, white and a contrasting saturated background at display size and at high zoom.

## Match a pair of white-backed cutouts

For base and dressed plates with separate background-removal mattes, run [finalize_alpha.py](scripts/finalize_alpha.py) before splitting parts. Use it only if both cutouts still carry RGB blended against white. Skip the earlier `--background` correction in this branch.

```sh
python3 "$S/scripts/finalize_alpha.py" base-white.png dressed-white.png base-cut.png dressed-cut.png \
  base-clean.png dressed-clean.png --pad-top 0 --grow 6 --reach 4
```

Use matching white plates and RGBA cutouts of the same width. Set `--pad-top` explicitly to the number of rows added above the plates in both cutouts. Supply two new output paths. Inspect the reported `diff_outside_region_px` for zero and independently verify protected landmarks. A global recolor can make the inferred change region cover everything. Reduce `--lo` and raise `--hi` toward 255 if tightening erases soft strands. Bypass this cleanup for intentionally translucent detached details.

## Hand off the cut

Deliver the RGBA crop and `layers.json` with the full `canvas` size and a back-to-front `layers` array. Read each `file` relative to the manifest. Place its top-left at `(x,y)` in canvas pixels and divide texture dimensions by `density` for display. Keep the full mask for corrections. For several cuts, gather uniquely named PNGs beside one manifest, preserve offsets and sort by paint order. Include any reconstructed lower surfaces. Do not use this interchange file to replace a project's native layout.

Recompose in order over the clean underlying art. Compare with the approved neutral and inspect the largest discrepancy. Check the revealed surfaces separately; agreement at rest cannot verify hidden paint. Flag unresolved contours and supply a list of layers that must move or switch together before rigging.
