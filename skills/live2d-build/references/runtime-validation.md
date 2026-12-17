# Validate a Cubism export in a manual Web player

Use one clock and one writer per parameter. First render a fixed pose with no motion or physics. Add timed playback after the fixed pose matches the source. The API names below apply to PixiJS 6.5.10, pixi-live2d-display 0.4.0 and Cubism Core 6.0.1. The private fields can change in other versions.

## Bring up one frame

1. Serve a small test page and the runtime package over loopback HTTP. Expose only the files needed for playback. Load `live2dcubismcore.min.js`, `pixi.js` and `cubism4.js` in that order. Resolve the `.model3.json` URL relative to the page and all referenced assets relative to the manifest. A `.moc3` response containing an HTML fallback page can look like a Core failure.
2. Construct `PIXI.Application` with the canvas as `view`, explicit width and height, `resolution: 1`, `backgroundAlpha: 0` and `autoStart: false`. Use `preserveDrawingBuffer: true` for immediate PNG readback. Await `PIXI.live2d.Live2DModel.from(url, {autoInteract:false, autoUpdate:false})`. Add the result to `app.stage`.
3. At unit scale and the default top-left anchor, record the model width W and height H. For output w × h use `s=min(w/W,h/H)`, `model.scale.set(s)` and `model.position.set((w-s*W)/2,(h-s*H)/2)`. Keep the same transform across comparisons. Render a texture-backed frame before signalling readiness.
4. Let `internal=model.internalModel`, `wrapper=internal.coreModel`, `raw=wrapper._model`, `p=raw.parameters` and `d=raw.drawables`. Check these fields on startup. For this adapter, if `d.renderOrders` is missing and `raw.getRenderOrders` exists, expose a getter on `d` returning `raw.getRenderOrders()` before the first render. Do not cache a copy of the render order.

### Drive the pose

Build the ID lookup from `p.ids`. For each independent pose, call `p.values.set(p.defaultValues)`. Reject unknown IDs and nonfinite inputs. Bound each value by `p.minimumValues[i]` and `p.maximumValues[i]` before assigning `p.values[i]`. Call `wrapper.update()` and then `app.render()`. Capture the canvas immediately after rendering. Keep automatic updates off so a second tick cannot replace the requested pose.

Try the neutral pose, a nonzero turn, a closed eye and a return to neutral. Compare the returned frame with the original. If the parameter changes while the mesh stays still, inspect binding ranges and parent visibility. If vertices move while the image stays still, inspect draw order, clipping and renderer updates.

## Sample the mesh after Core updates

Resolve `i=d.ids.indexOf(meshId)` and reject `-1`. Read `d.vertexPositions[i]` as interleaved x,y and `d.indices[i]` as triangle triples. Read `d.opacities[i]` and `wrapper.getDrawableDynamicFlagIsVisible(i)` separately. Even a visible mesh can lie behind an opaque layer. Compare the rendered crop with that layer hidden to confirm occlusion.

- **Coordinates:** for the raw Core arrays with y up, read `raw.canvasinfo` and convert to canvas pixels with `x=CanvasOriginX+X*PixelsPerUnit`, `y=CanvasOriginY-Y*PixelsPerUnit`. Check the neutral origin against a painted landmark. Skip this conversion on arrays the adapter already maps to pixels. For a view with no rotation, multiply by the camera scale and add the view translation to get image coordinates.
- **Stable point:** pick a rest triangle and weights `(a,b,c)` summing to 1. At each frame sample `a*V0+b*V1+c*V2` using the same indices. A moving silhouette minimum can switch vertices. Track it separately from the material point.
- **Fold scan:** save mesh ID, pose label, flat coordinates and indices at rest. For each later pose save coordinates in the same order. Divide each posed signed triangle area by its rest area. Reject degenerate rest triangles separately. A ratio at or below zero indicates a collapse or flip.
- **Buffer lifetime:** copy snapshots with `Array.from` before the next update. Complete consistency checks and other model loads before holding Core views. WebAssembly heap growth can invalidate old arrays. Use a separate Core instance for diagnostics if needed.

## Replay a timed stimulus

For physics, inspect each `PhysicsSettings` entry's `Input[].Source.Id` and `Output[].Destination.Id`. Initialize inputs to rest and settle the solver, for example 60 calls to `internal.physics.evaluate(wrapper,1/60)` for the pinned adapter. Check residual velocity before treating the state as settled. Skip evaluation if no physics file is present.

At each solver tick sample authored curves and live input at the same simulation time. Preserve chained physics outputs and solver state. Apply the physics step before `wrapper.update()`. For a 60 Hz solver and 30 fps capture, advance two ticks per recorded interval. At higher display rates interpolate the two latest output snapshots for drawing without feeding the interpolation back into the solver. Reset and replay the same warm-up before each comparison.

Record a turn with identical drivers once with physics disabled and once enabled. Subtract the off trajectory from the on trajectory at each timestamp. Measure peak displacement and time to half peak at the first moving segment and tip. Repeat with a reversal and a release. For a garment switch, sample actual visibility and wrist coverage on every transition frame.

## Record reproducible clips

Drive the test page through a local browser automation session. With `agent-browser`, use `open` on the loopback URL, then `eval` to wait for your page's readiness flag, set the pose and read the canvas. Close the session after capture. For long clips, have the page send each PNG to a loopback-only receiver and wait for acknowledgement before advancing. Restrict writes to numeric frame names in an isolated output directory.

For duration T and frame rate F, sample `t=n/F` for integer `0 <= n < T*F`. Use a fresh directory and names starting at `000000.png`. Avoid duplicating the loop endpoint. Composite transparency over a known background and choose even dimensions for yuv420p. From the parent of `frames/`, encode and decode-check with:

```sh
ffmpeg -v error -framerate 30 -start_number 0 -i frames/%06d.png -c:v libx264 -pix_fmt yuv420p review.mp4
ffmpeg -v error -xerror -i review.mp4 -f null -
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_read_frames,duration review.mp4
```

Match the input frame rate to F. Check decoded count against the captured PNG count, then inspect the first, contact and final frames for timing and coverage. A clean decode says nothing about whether the correct outfit or gesture was recorded.
