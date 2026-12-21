---
name: live2d-performance-qa
description: Author Live2D idle, gaze, touch and interrupted motions and validate them in the exported Cubism player. Use for robotic loops, blink timing, drag release, motion handoff, deterministic previews, sudden frame changes, mesh fold scans and delivery acceptance.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# Compose a performance and test the shipped result

Test each authored clip in the target player with tracking off. Then replay the tracker input alone before combining the two. This separates motion in the asset from movement the host adds.

Read the model manifest and record parameter ranges and defaults, supported curve types, loop flags and hit regions. Identify which parameters the host overrides and which the physics solver controls. Map each requirement to an event you can observe. Preserve public names when replacing choreography.

## Author in seconds

- Build a long deterministic idle score. Schedule breathing, stance, gaze and blinks independently. Vary holds and amplitudes, insert an occasional double blink and let a glance drift before returning. Leave some rests quiet. Keep planted feet still and measure the upper arm separately from the hand. For a supported pose suppress any sway that breaks contact.
- Give each touch a local onset at the contacted joint, then transmit a smaller reaction to neighbors. Mark anticipation, contact, hold and return times. Use the minimum hand shape set needed for readable gestures. Preview transitions at real speed and as frame strips.
- Respect the actual sampler. If it accepts linear segments only, sample easing into increasing timestamps, merge coincident keys and bound the approximation error. Match first and last values for a seamless loop and compare slopes across the seam. A one-shot may finish elsewhere if the host explicitly blends its exit.

## Compose one frame

1. Start from the authored base, without accumulated physics from the previous display frame. Apply explicit per-channel ownership. For attention refresh a fixation deadline on pointer samples, for example 1.25 s. Decide whether a stationary pointer sends refreshes. On expiry ease back to idle. Drive eyes toward the target, head toward eyes, torso toward head with `value += (target-value)*(1-exp(-dt/tau))`. Start eye tau at 83 ms, then tune slower followers by measuring actual material travel. Fade torso follow out while supported or dragged.
2. Blend a new expression from the currently displayed offsets without restarting the motion. Delay tint relative to muscle movement. Multiply eyelid openness by a blink gate; preserve live vowel control over opening. On large reversals schedule a blink with enough common closed time for both eyes at the minimum frame rate. Sample several offsets within one display frame.
3. Start drag travel immediately. Delay the sustained facial response slightly to distinguish a tap. Keep independent return state for each region so the next press cannot reset a previous release. On interruption carry bounded velocity into the new target. For a moving destination D(t), use `D(t) + (2s^3-3s^2+1)*positionError + (s^3-2s^2+s)*duration*velocityError`, with initial errors old minus incoming and s clamped elapsed/duration. Limit overshoot near parameter bounds. Start with 120 ms for face and 240 ms for body. Give contact hands longer and preserve their return clock across repeated taps.
4. Clamp to the legal domain, advance physics at its intended rate, then update the model and draw. Sample a one-shot endpoint before passing excess elapsed time to the next clip. Keep direct pose sampling distinct from elapsed-time integration. Define pause and seek behavior for expression overrides and physics history.

### Reproduce an interrupted return

Choose a one-shot with a visible hand contact. Record the time the fingers first leave the target and the time the hand reaches rest. Replay from the same initial state twice:

1. Capture an uninterrupted control. At each sample save elapsed time, wrist and fingertip positions, cuff visibility and grip weight.
2. On the second run, trigger an unrelated facial reaction halfway through the release. Trigger it again before the hand reaches rest. Compare both runs at matching elapsed times in the shoulder's local frame so a torso reaction does not count as hand drift.

If only the face owns the new reaction, the hand should finish on the original schedule. A delayed finish points to a restarted return clock. A position jump at the first tap suggests the blend started from a preset instead of the displayed pose. For an incoming gesture that takes over the same arm, test continuity at takeover rather than requiring the old path.

## Obtain evidence

Run the target player locally. Wait for the model and textures to load, then lock the viewport, pixel ratio, camera and lighting. Save the model hash with each capture. To reproduce the shot, record the parameter overrides, outfit, clock, seed, active clip, expression, input timeline and warm-up duration.

Reset dynamic state between cases. Replay identical inputs on the baseline and candidate. Compare both renders at the same scale and inspect the absolute difference image. Use native-resolution crops for edges and a full-body view for broad movement.

- Sweep normalized yaw and pitch on `(cos(t),sin(t))` for t from 0 through 2π, then on `(s,s)` and `(s,-s)` for s from −1 to 1. Map each sign from the default toward its own limit. Include the last sample. With physics off and other inputs fixed, compare the first and last orbit positions. Report the largest adjacent landmark jump and its pose.
- Combine each expression with both diagonal signs, a blink and each supported vowel. Sample actual clip peaks and in-between frames. Check eye closure, mouth clearance and tracked contact. Render suspect occluders alone and hidden. Re-render at high resolution before declaring a jagged edge a paint defect.
- Sweep controls through both signs and intermediate values. Track actual visibility, parent opacity, draw order, masks and rendered coverage. Inspect hidden geometry for folds.
- For occlusion, isolate the receiver and the expected cover in separate renders of the same pose. Check their order and require a nonempty receiver region. Include areas vacated during motion. A solid background or unrelated mesh must not hide a gap. Probe immediately before and after a pose swap, then restore visibility and the neutral pose. Record the worst pose, location and covering alpha.

### Locate one-frame changes

Capture consecutive lossless frames at a fixed rate, with no clock, cursor or other changing UI in the image. Keep a single numbered PNG sequence in the input directory, e.g. `frame8.png`, `frame9.png`, `frame10.png`. Include at least five frames, preferably six on either side of the suspect event. Use Python 3.10+ and Pillow locally:

```sh
python3 scripts/motion_scan.py frames --fps 60 --start 0.5 --out review/jumps.png
```

The first input has index 0 at `--start` seconds (default 0). `jumps.json` maps indices to filenames. For frame i, `changes[i-1]` describes the transition from i−1 to i. Read `mean` as the average absolute luma change on an 8-bit scale, compositing transparency over gray. Each 32 px tile is compared with its own history. `tile_mean` reports the rounded average of the tile furthest above its threshold, or the busiest tile if none exceeded it. `tile_box` uses image pixels with right and bottom exclusive.

`spikes` lists transitions exceeding three times the local median of up to six other transitions on either side, for either the whole image or the strongest tile. Floors are 0.05 and 1 respectively. `selected` indexes up to three distinct peaks for five-frame crops. With no flags, the sheet shows the strongest transition for context. Exit 0 means the analysis completed; exit 2 indicates bad input or setup.

Check both sides of each jump. Blinks, cuts and contact can be intentional. Re-render the crop without physics and with the suspect layer isolated. A constant shake or a color change at equal luma can escape this scan. Record the affected mesh and timing before changing the rig. Compare uninterrupted playback separately from independent seeks.

### Scan indexed triangles

Run `python3 scripts/areas.py frames.jsonl --floor 0.1` from this skill's directory. The script uses the Python 3.10+ standard library. Export one JSON object per line:

- **First record for each mesh:** use `pose: rest` and group the vertex indices into triples.
- **Later records:** keep the same vertex order and coordinate system. If the runtime exposes live arrays, copy the values before the next update.

```json
{"mesh":"sleeve","pose":"rest","xy":[0,0,2,0,0,2],"indices":[0,1,2]}
{"mesh":"sleeve","pose":"half","xy":[0,0,2,0,0,1]}
```

The floor is a review threshold for signed area relative to rest. Choose it for the design. A flip always fails. The scan cannot detect two distant surfaces crossing. Inspect the reported pose and intermediate frames.

### Check playback and delivery

- Replay fast target changes, press, drag, release, second-region press and repeated interruption at 30 and 60 Hz and the highest supported rate. Compare each frame of hand return with an uninterrupted control. Verify tap priority under pan and zoom. For a loop, inspect the wrap and play beyond one full duration.
- Load the actual distribution in a clean runtime. Avoid retaining stale typed views across heap growth. Run consistency checks before loading or in an isolated runtime if they can invalidate views. Check expression and motion IDs against the manifest and load every referenced texture. Decode preview videos through the last frame and verify duration, frame rate and required wardrobe passes.

Report each requirement with stimulus, expected observation, measured result, worst frame and artifact. Distinguish simulated refresh from device performance and runtime loading from an editable project round-trip. Mark checks without evidence unverified.
