---
name: live2d-build
description: Build a Live2D Cubism character from illustrations or a PSD, or repair a code-generated model pipeline. Use for art selection, cutouts, hidden paint, editable sources, atlas defects, export reproducibility and runtime delivery.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# Build an editable Live2D character

Keep the approved artwork separate from generated files. Before rigging the full character, export one working eye and test it in the target player.

## Choose the next step

- **Artwork preparation:** follow [Prepare registered art](#prepare-registered-art). Preserve the original canvas, crop offsets and hidden surfaces. For vector masters, resolve every local reference and ensure each moving surface has a unique group ID before extraction.
- **Starting from a clean machine:** read [Toolchain](references/toolchain.md) for the tested versions, acquisition steps and which dependencies your workflow can skip.
- **Generating the rig from code:** follow [Programmatic export](references/programmatic-export.md) for the Python point format, Kotlin adapter and separate MOC3 and CMO3 checks.
- **Checking an exported model:** run `python3 scripts/check_pack.py path/to/model.model3.json` from this skill before publishing the staged package. See [Programmatic export](references/programmatic-export.md) for offline checks. Then use [Runtime validation](references/runtime-validation.md) to drive a manual Web player, measure vertices and record fixed-rate clips.

## Establish the production contract

Trace the eye from the editable master through the ArtMesh and texture page to the rendered frame. Identify which build steps overwrite manual edits. If you have only a compiled MOC3, request the editable project before changing the rig.

Keep private art local. Check the licenses for the tools and artwork before redistributing any files.

Before splitting the art, record the constraints that affect layer boundaries:

- **Coordinates:** canvas size, model scale, origin, axis signs and whose left side each label denotes.
- **Appearance:** neutral outfit, supported pose range and which controls can run together.
- **Host interface:** exact parameter IDs, bounds, defaults, part switches, clip names, expressions and hit priorities. Preserve contracted names.
- **Input ownership:** mark each value as authored, live or driven by physics.

Import the eye with its mask and a movable lid. Load the export in the target Cubism Core and close the lid gradually. Check mask inversion, axis direction, resolution and parameter support. If the host lacks additive blend shapes, choose a compatible target or bake the required combinations into keyforms.

## Prepare registered art

For SVG projects, treat vector groups and procedural paint as the editable sources. Skip raster matte repair after tracing. Record the source file and group or generator, mirror, extraction state and final parent including visibility gates. Compare shared designs only after checking their motion and draw-order roles. Compute texture costs from actual packed page dimensions and tile reservations, not individual source crops.

1. Select the neutral by silhouette, identity landmarks and separation at wrists, armpits and legs. Require room beyond crown and soles. For generated art, save each candidate's actual seed, expanded prompt, model/version, dimensions, source hash, edit mask and parent. Batch metadata can point at the wrong candidate. Keep design paintovers distinct from references.
2. Lock the neutral body. Generate or draw clothing in masked passes on the same canvas, inside out. Restore approved pixels outside each mask. Compare pupil centers, iris hue and cheek color in unchanged regions. Keep original cloth grain and stitching when borrowing a bent sleeve silhouette. Get a rear view to design hair hidden behind shoulders.
3. Share the matte across unchanged regions. For a known flat background B and composited RGB C, recover straight foreground `F = (C - (1-a)*B)/a` in the compositing color space. At tiny alpha borrow nearby interior color instead of amplifying noise. Avoid unmixing already transparent art twice. Inspect on black, white and saturated backgrounds. Choose a diagnostic key color absent from accessories.
4. Make a reveal map. For each moving pair, hide the front layer and trace where the rear surface must continue at both limits. Extend the neck under the jaw, sleeve under the lapel, scalp under locks and torso below hems. Paint through the maximum relative travel plus filtering margin. Continue line tangents and shading. Restrict inpainting samples to the same material. Replace visible straight cut ends with drawn contours.
5. Separate contact shadows from the surface below. Use a clipped darkening layer without opaque skin or garment pixels. Keep directional light in a single scene pass when lighting varies. Group removable accessories with their outfit. Toggle each group against a contrasting backdrop.

## Make the build repeatable

Keep a layer manifest with stable ID, source, canvas offset, crop size, paint order, parent, masks and visibility group. Preserve offsets when cropping. Recompose the transparent layers in draw order and inspect the difference from the approved neutral before rigging. Keep mask-only art out of the visible composite.

For a scripted build, make extraction an explicit operation. Extract into a fresh directory and compare layer hashes before replacing approved paint. Normal builds should read the approved layers. Include measured contours, source transforms and the sampler version in geometry cache keys. For Editor reimports, save a versioned PSD and editable project first. Check that replacement layers kept their mesh IDs and offsets.

### Place a cropped layer in a scripted rig

Keep canvas coordinates separate from texture coordinates. For a vertex at `(x,y)` in a crop whose canvas origin is `(cx,cy)`, the rest point is `(cx+x,cy+y)`. If the packer puts the unrotated crop at `(tx,ty)` on a `W × H` page, its top-left-origin UV is `((tx+x)/W,(ty+y)/H)`. Use the content origin after padding. Flip v once if the target expects a bottom-left origin. Keep UVs fixed while deforming vertices.

Build parents first. If the authoring API takes parent-local points, invert the posed parent at each key. For a triangular parent cell with posed vertices A, B, C and target canvas point q:

1. Solve `q-A = u*(B-A) + v*(C-A)`. The point lies inside when `u >= 0`, `v >= 0` and `u+v <= 1`, allowing for rounding.
2. Apply weights `(1-u-v,u,v)` to the corresponding parent-local vertices. Forward-map that result and measure its distance to q.
3. For a bilinear warp, invert its actual four-corner interpolation instead. A diagonal triangle split changes the result inside a curved grid. If no cell contains q, inspect the parent extent and folds before clamping.

Keep vertex indices stable across keys. Add mesh rows where a joint bends or an edge changes curvature. When a key grid exceeds the exporter's binding limit, move shared motion to the parent and keep local corrections on children or supported blend shapes.

## Find where the image first changes

- Correct PNG, thicker lip or flat hair tip in the export: inspect the alpha crop, atlas bleed and UV boundary. Reserve transparent texels inside the tile before packing. Extrude RGB for filtering without turning clear texels opaque. Compare a native-resolution render with the source before redrawing.
- Correct editor, wrong runtime: inspect the exported ID ranges, actual draw order, parent opacity and masks. Reopen the editable project and check source links and page-relative UVs. After a round trip, compare `HitAreas` in the two model manifests by ID. Hit meshes can survive even when the exporter drops their declarations. Test a second build from identical inputs by comparing decoded outputs if editor metadata varies.
- Correct neutral, broken turn: hide occluders, freeze physics and sweep intermediate angles. If an edge exists in the isolated art, fix the paint. If relative anchors drift, inspect parenting and interpolation. If only the moving replay fails, inspect timing.

Deliver editable sources separately from runtime files. Resolve every relative file in the model manifest from its containing directory on a case-sensitive filesystem. Load the packaged MOC3 and textures in a clean host, play every clip, switch outfits mid-action and test hit regions after deformation. Keep SDK binaries, weights and working references out of redistribution unless explicitly authorized. Report reproducible build steps, version requirements, observed checks and any missing native Editor or device test.

## Report acceptance by evidence

For each requirement give the tested build, host, stimulus, expected result, observation and artifact. Assign **pass** only for a verified expectation, **fail** for a demonstrated violation, **review** for a candidate needing judgment and **unverified** for missing evidence. Report the following separately:

1. **Package and structure.** Attach the offline report, conversion losses and actual Core consistency/load results. Record editable-project readback and native Editor reopening separately. A readable file header cannot establish either.
2. **Binding behavior.** Reset to the same neutral, freeze competing writers and sweep one parameter through both sides of its default and intermediate keys. For each sample check a target that must respond and a protected control that must stay within a stated tolerance. Measure in the common parent's frame. Restore the default and compare with the original before testing combined inputs.
3. **Visual quality and timing.** Review registered neutral and close-up renders, continuous playback and the worst transition with neighboring frames. Cite unresolved seams or approvals still needed. Keep visual status independent of numeric results and report each target host separately.
