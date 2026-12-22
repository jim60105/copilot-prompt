---
name: live2d-art-validation
description: Audit Live2D SVG masters, export groups, local references, paths and coordinate systems. Check contour overlaps, nail clearance and mirrored views in registered renders. Trace source reuse to ArtMesh bindings and verify moving coverage in the player.
---

# Validate artwork from the master to the moving model

Keep references read-only and run checks locally. Set `S` to this skill's absolute directory.

## Check the SVG masters

Run [audit_svg.py](scripts/audit_svg.py) with Python 3.10+ before extraction. Pass a file or directory. This check uses the standard library and does not render images.

```sh
python3 "$S/scripts/audit_svg.py" path/to/masters
```

Use static SVG with positive integer dimensions and named paint groups directly under the root or one anonymous wrapper. Start group IDs with an ASCII letter and use letters, digits or underscores thereafter. The JSON report maps each path to `errors`, `warnings` and `groups` (export ID to fingerprint). Exit 1 indicates errors. Fix duplicate IDs, broken references, invalid geometry, unsupported resources and invalid viewport dimensions at the source. Inspect empty groups and unused definitions before deleting anything. A module may use local coordinates, a negative viewBox origin or a deliberate scale.

## Review overlapping outlines before rigging

Use the grid and anchors from [SVG reconstruction](../live2d-svg-reconstruction/SKILL.md). Keep the same crop for the original reference and both revisions. Overlay only the visible ink on the reference. Outlining a closed nail fill invents a line where the artist left an open arc.

For a second proof, give each digit's ink a distinct temporary color in a render copy. Keep the original clips and paint order. Follow each color from the web around the tip. At each T junction the nearer line should continue smoothly past the end of the farther one. Compare the unmodified render at display size beside an approved limb.

Check each view separately on transparent backing. These checks require rendered masks or isolated groups. `audit_svg.py` checks the document only.

- **Clearance.** Render a detail such as a nail, including its ink, separately from the surrounding contours. Exclude cast shadows. Check that both masks contain paint before testing for unintended intersections. Inspect close calls at higher density and at display size. A gap alone cannot establish that the detail follows the reference.
- **Coverage.** Stack only matching variants in draw order. For each pair of overlapping layers, mark the region where the front must fully hide the rear. Exclude intentional openings. Within that region, inspect pixels where the rear has nonzero alpha and the front is less than opaque. Confirm that the isolated rear layer contains paint in the test region.
- **Reflection.** Verify the source ID and axis. Apply the inverse reflection to the mirrored group in vector space before rendering it against the source. A pixel flip after rasterization can shift a faint antialiased edge by one sample. Inspect the edge before changing the path.

## Trace artwork to bindings

Use the editor's object hierarchy or an export manifest for this step. The SVG checker does not read a rig. If you only have artwork, report binding and visibility as unverified.

- Map each drawable to its source file and group, reflection or procedural generator. Record the source revision at extraction. A structural pass cannot establish whether retained art matches today's master.
- Matching fingerprints identify reuse. Only consider merging meshes with the same placement, topology, keyed geometry, masks, ancestor gates and draw-order role. Check for independent consumers, physics and pose transitions. If both can appear, verify whether their combined opacity is intentional. Never auto-delete a match.
- A closed gate at rest does not prove that a layer is unreachable. Check whether the layer and all its parents can contribute together, including between keys. Keep hit areas and mask sources separate from visible paint.
- Divide reserved tile area by actual packed page area to measure utilization. For RGBA8, count four bytes per page pixel. For each additional mip level, halve each dimension, round down and clamp to one through the final 1×1 level. This estimates storage, not GPU usage.

## Check moving coverage

In the target player, freeze time and isolate the intended receiver and cover at the same pose. Require material in the control region and check depth. Sample intermediate states and vacated areas, such as rear hair behind a turning cheek or a sleeve across an arm swap. A background, neutral composite or shifted crop cannot establish coverage after deformation.

For vector masters, fix the SVG, generator or binding. Skip raster cutout checks and repairs.

## Optional render comparisons for other workflows

Use these tools for an explicit comparison of registered renders or original raster work. They require Pillow, NumPy and SciPy. Use a new report directory under an existing parent. Check two unchanged anchors, density, color space, backing, camera and crop origin first. Never auto-align on the feature under review.

```sh
python3 "$S/scripts/compare.py" original.png parts/layers.json rebuilt --max-delta 0
python3 "$S/scripts/compare.py" traced-source.png render.png contour --alpha 128 --max-edge 1
python3 "$S/scripts/compare.py" parent.png locked.png identity --protect preserve.png --pixels-only
python3 "$S/scripts/coverage.py" parts/layers.json hair-check --front Face --rear BackHair --erode 12 --shift -24 0 --shift 24 0
```

For [compare.py](scripts/compare.py), use two aligned renders or a reference and a manifest like the one below. Store crops inside the manifest directory in back-to-front order. `x,y` are logical canvas origins. `density` is an integer. Use `--scale 2` for a double-size reference. The tools also read native layouts with `rect` and `image` fields.

```json
{"canvas":[640,800],"layers":[
  {"id":"BackHair","file":"back.png","x":80,"y":100,"density":1},
  {"id":"Face","file":"face.png","x":92,"y":120,"density":2}
]}
```

Read `metrics.json` and inspect the worst locations. `delta.png` shows maximum premultiplied channel differences. `edges.png` shows reference-only edges in cyan, candidate-only in magenta and common edges in white. Use transparent isolates for contour checks. Choose the tolerance from the approved stroke or seam clearance. Define protection masks independently of observed changes.

[coverage.py](scripts/coverage.py) tests **translation only** for unrigged illustrations. The required region defaults to the unshifted front silhouette. `--mask` replaces it. The first pose removes the front unless `--shifts-only` is set. Use measured offsets and keep thin seams in scope when choosing erosion. `gaps.png` marks missing coverage across poses. For both comparison tools, exit 1 indicates a failed comparison and exit 2 indicates invalid input or setup. Without explicit limits, report measurements rather than approval.
