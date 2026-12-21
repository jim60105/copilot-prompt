---
name: live2d-svg-reconstruction
description: Redraw raster character parts as editable, registered SVG groups for Live2D. Use to trace PNG layers, recover occluded contours, preserve line weight across densities, rasterize named groups or diagnose differences between a vector drawing and its separate textures.
---

# Rebuild a part in SVG

Start with one high-risk part such as a cuff overlapping a hand. Keep the original, mask and approval renders local. Set `S` to this skill's absolute directory. Use a trusted, self-contained SVG. Run [render_layers.py](scripts/render_layers.py) with Python 3, Pycairo, PyGObject with Cairo support and librsvg 2.46+ (`Rsvg` introspection namespace `2.0`). Use the system interpreter if the image-processing environment lacks GI bindings.

## Register before tracing

1. Recover the logical canvas, crop offset and texture density. Map a local texture point `(u,v)` to `(x + u/density, y + v/density)`. Use pixel centers consistently. Never fit the part to its own new bounding box after tracing.
2. Fix the SVG's integer width and height. Record the `viewBox` origin and scale, which can differ from the output dimensions. For a full document, keep canvas coordinates throughout. For a small module, use local coordinates and carry its origin into the assembly manifest exactly once. Keep the reference outside the export copy.
3. Mark two immovable anchors and one point that must slide, such as a cuff seam endpoint. Identify the surfaces visible in each legal pose. Preserve approved line positions on visible spans. Flag inferred contours behind occluders for review.

## Design groups for motion

- Trace the silhouette first. Put Bézier nodes at corners, inflections and extrema. Keep handles tangent across smooth joins. Trace both sides of tapered ink as a filled shape. Use constant-width strokes only where the original line stays uniform.
- Extend paint through the maximum relative motion plus the filtering margin. Overlap mating fills under a single owner of the seam ink. Toggle the front layer off to check the hidden extension. Redraw a folded replacement if the underside becomes visible.
- Put each independently moving or masked surface in its own top-level `<g id="CuffFront">`. Keep a surface's inseparable ink, grain and highlights inside it. Put shadows that slide across another surface in separate groups. Order groups back to front. Use unique IDs beginning with an ASCII letter followed by letters, digits or underscores.
- Keep gradients, patterns and clips in `defs`. Use explicit coordinate units for continuous material across adjacent panels. Avoid parent opacity, blend modes or filters spanning split groups. A translucent parent applied twice changes the overlap. Outline text and use local vector references only.

## Check the vector source first

Inspect the XML tree. Check that each `href` and `url(#id)` resolves once inside the document. Follow references through nested uses and gradients. Reject cycles, missing paths, nonfinite coordinates and transforms that collapse an axis. Remove empty clipped subgroups and definitions that no longer have consumers. Preserve independent instances that have different masks, poses or physics.

If the model already has a vector export pipeline, regenerate only the changed groups and verify their coverage in the target player at neutral, intermediate and extreme poses. Change the SVG or generator, not the crops. Skip the standalone comparisons below.

## Render two proofs for a standalone redraw

```sh
python3 "$S/scripts/render_layers.py" cuff.svg proof1
python3 "$S/scripts/render_layers.py" cuff.svg proof2 --density 2
```

Choose new output directories. Expect `whole.png`, numbered full-viewport transparent PNGs and `layers.json`. Keep all export groups visible and nonempty, including variants. Export incompatible visibility states separately. Discard incomplete directories on render failure. Split large documents into registered modules before increasing density beyond the renderer's pixel limit.

1. **Check separation at export density.** Composite the numbered renders back to front at native size on transparent backing. Toggle the result against `whole.png`. Inspect clip boundaries and shared gradients. Resolve missing paint or incorrect group compositing before judging the trace.
2. **Check the redraw at the approved scale.** Compare the isolated render with the registered source using identical backing and visibility. Overlay contours in distinct colors and blink the images at the same origin. Review both outline sides, anchor displacement and the thinnest strokes at display size. Compare only approved visible spans for hidden extensions; review the extensions separately.

For doubled contours, inspect origin and density before adjusting paths. For a disappearing line, compare 1× against 2× reduced to display size. Increase density on the affected module only if the intended renderer preserves the improvement. Never accept an aggregate silhouette score in place of checking holes and contact points.

## Deliver

Return editable SVG, layer manifests, proof renders and unresolved deviations. Use `canvas: [width, height]` in logical pixels and back-to-front `layers` entries with `id`, relative `file`, `x`, `y` and `density`. The renderer writes zero offsets for full viewports. For local modules, place each group at the recorded module origin in a separate full-canvas manifest. Preserve explicit pivot and mask notes for the rig. Keep generated PNGs separate from the vector masters.
