---
name: live2d-secondary-motion
description: Tune Live2D physics for segmented hair, cloth, accessories and body follow. Use for snapping or crossing locks, delayed tips, sticky pendulums, drag release, frame-rate dependence and measuring secondary movement from paired traces.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# Separate motion from inertia

Replay the same pose change with physics off. If a gap remains, inspect the painted edges and draw order before adjusting the projection. Check that hair roots follow the turned scalp and sleeves follow the joints before tuning oscillation.

Record the runtime's physics version, normalization, solver rate, gravity, output scales and any damping the host applies. Assign one writer to each output so the host cannot overwrite the solver's result.

## Design the response

1. Mark the root, middle and tip of each silhouette group. Paint continuous underlayers beneath separating locks. Use independent links where travel differs visibly. Start with two for short pieces and three for long ones. Drive middle from root and tip from middle. A set of independent springs all driven from the skull can peak together.
2. Keep lateral bend separate from vertical stretch. For a point at normalized arc length s use piecewise local rotations about successive pivots. For vertical stretch with uniform response use `dy = gain*s*s`. To segment it, allocate each interval `[a,b]` a contribution `gain_i * (clamp(s,a,b)^2-a^2)` and sum. Equal gains recover the original quadratic. Apply as offsets from the posed rest strand. Pin the root.
3. Blend neighboring lateral signals across the full sheet width. For normalized position t use `local = (1-t)*left + t*right`, then `drive = shared*common + (1-shared)*local`. Try shared fractions 0.6 for fringe and 0.7 for long rear locks. A small angle moves a long end by approximately `length*angle_in_radians`. Bound differential travel by the painted overlap. Test opposed extremes before increasing gain. Use separate wind input if requested.
4. For a particle of fixed length r, avoid a direct anchor throw near or beyond r in one solver step. Inspect the unclamped response when outputs jump between opposite limits. Start below 0.75r and tune from reversal tests. For slow stick-slip inspect the runtime's small-motion cutoff relative to the normalization range. Reduce an oversized dead band while preserving the full-scale mapping.
5. Make jackets follow a sustained drag while absorbing part of the rapid bounce. Separate common sway from a delayed lower edge. Gather along the compressed side on yaw. Fade offsets at sewn edges, let free hems move, and check sleeve coverage on reversals. Bind accessories to their material anchor first. Measure only their residual swing.

### Wire a two-link fringe in Cubism

Use two ordered `physics3.json` settings when the second link needs its own input normalization. Create signed output parameters `Swing1` and `Swing2` with range `[-1,1]` and default 0. Bind the first to the upper bend and the second to an additional bend about the moving middle pivot. Leave the root fixed.

| Setting | Input type and weight | Position range | Radius | Mobility | Delay | Acceleration | Angle output |
|---|---|---|---:|---:|---:|---:|---|
| Upper | Head yaw as X, 60% | ±3.696 | 3.08 | 0.90 | 0.5236 | 1.4 | `Swing1`, scale 1.4 |
| Lower | `Swing1` as Angle, 100% | ±0.01 | 6.16 | 0.82 | 0.748 | 1.4 | `Swing2`, scale 1.45 |

These are starting values for an isolated yaw test. Use zero-centered angle normalization of ±30° in both settings. Give each setting a root at `(0,0)` and a particle at `(0,radius)`. Read `Angle` from vertex 1 with weight 100% and reflection off. `Delay` is a Cubism particle coefficient, not seconds. Update the physics metadata counts if generating the file by hand.

At full positive yaw the horizontal input is `3.696*0.60 = 2.2176`, or 72% of the upper radius. Verify the tip initially trails the turn. If the direction is wrong, reverse the sign in one place. If the lower link stays still, check that the runtime evaluates the upper setting first and passes its output to the next input. Add torso and roll inputs separately after this test.

## Run the simulation on a clock

Check for an existing fixed-step solver before adding one. For a host that damps per call, use a fixed interval h, initially 1/60 s. Initialize both snapshots to the same settled state. Sample inputs at simulation times, including ramps and releases.

```text
accumulator += elapsed_seconds
while accumulator >= h:
    previous = current                     # retain distinct buffers
    current = step(previous, input_at(time+h), h)
    time += h
    accumulator -= h
render(lerp(previous, current, accumulator/h))
```

Use the interpolated output for display only. The solver needs the last full step as its next input. This interpolation adds one tick of display latency.

Specify how much elapsed time to simulate after a pause or a long gap. To reproduce a seek, replay from the initial state or a saved checkpoint. If the host supplies the lag, use `alpha = 1-exp(-dt/tau)` instead of a fixed per-frame fraction. Skip this filter when the chain already supplies the delay.

## Measure from the export

Use identical warm-up, camera, idle phase and timestamps. Track fixed vertices or barycentric anchors in one space. For swing, subtract the physics-off trajectory at the same moving pose. For whole-body response, subtract a run without the stimulus and with identical idle. Record x,y for each point and each time, including a pre-step baseline. Example CSV for bundled `scripts/trace.py` (Python 3.10+, standard library):

```csv
time,point,x,y,base_x,base_y
0,tip,10,10,10,10
0.05,tip,16,10,12,10
0.10,tip,13,10,13,10
```

Run `python3 scripts/trace.py samples.csv --onset 0 --epsilon 0.2` from this skill's directory. Supply one event per file. Specify time in seconds and epsilon in the same units as the coordinates.

By default the tool subtracts the initial paired offset and measures displacement magnitude. Read the output according to the stimulus:

- **Step:** compare `half` across links. It marks the first interpolated crossing of half the peak displacement. Use `final` for a sustained step.
- **Release:** `settled` marks the first return within epsilon that lasts through the final sample.
- **Reversal:** inspect the signed x and y differences in the input. Magnitude alone hides direction changes.

### Measure a signed response

First hold the tilted head still until the hair stops moving. Measure the root-to-tip angle relative to world down, then compare it with the neutral pose. This settled tilt includes gravity. Check the runtime's gravity input before adding a second counter-rotation. Use the settled position as the reference for dynamic overshoot during a fast turn to the same tilt.

Choose one axis and a positive epsilon above the paired trace's noise floor. Record a quiet interval strictly before onset and a sample at onset before motion begins. Signed mode subtracts the median pre-onset paired offset on that axis. Set `--equilibrium` to the independently measured **settled paired offset minus that baseline**, in coordinate units. Split points into separate files if their targets differ. For example, a tip with `x-base_x` of 2 at rest and 6 at a held tilt has these two events:

```sh
python3 scripts/trace.py turn.csv --onset 1 --epsilon 0.02 --axis x --event step --equilibrium 4
python3 scripts/trace.py return.csv --onset 3 --epsilon 0.02 --axis x --event release --equilibrium -4
```

For `step`, start the clock when the input changes and keep the new pose. For `release`, record the settled hold as the baseline and start the clock when the drive lets go. End each capture before the next input. The event labels share the same calculation; the sign of the equilibrium change sets the travel direction.

- `peak` keeps the sign of the largest absolute displacement. `onset_lag` marks the first sample beyond epsilon from baseline, bracketed by a quiet sample at or after onset and a second moving sample on the same side.
- `settled` marks the first sample of the final interval within epsilon of equilibrium. Capture at least three samples spanning 0.2 s or a full measured period, whichever is longer, after settling. `overshoot` measures distance past equilibrium in the travel direction. Excursions within epsilon count as zero. A positive measurement needs samples past tolerance on both sides of the peak. A target within epsilon of baseline gives no direction for overshoot.
- `frequency_hz` is the reciprocal of the median full period between same-side peaks. For successive same-side amplitudes A and B measured from equilibrium, use the median log decrement `d = ln(A/B)` to estimate `damping_ratio = d / sqrt((2π)² + d²)`. Treat this as a single-mode estimate. The tool requires at least three alternating, decaying excursions reaching 3× epsilon, each with samples on both sides of its peak outside the tolerance band. Half-periods must agree within a factor of 1.5 and each full cycle must lose more than epsilon.

`unresolved` means the trace does not support that measurement. A monotonic step can settle without a measurable frequency. Check the onset bracket and record a longer tail at a higher sampling rate before interpreting a missing estimate. Check for premature motion if the pre-onset samples exceed tolerance.

### Compare input and display rates

Replay a step, a ramp to the same target, a rapid reversal, a hold and a release. Compare root and tip half-peak times and peak travel. Inspect raw outputs as well as rendered vertices. Compare continuous input with a lower-rate tracker that holds each value until the next update. Keep the solver clock fixed and compare both traces at common timestamps, including the RMS of their signed differences. Repeat at 30, 60 and 120 Hz display rates with identical elapsed-time input. Check for differing residual motion after release, near-zero triangle area, opposite chain crossings and gaps. Report the worst frame at each rate and whether the test used simulated timing or hardware.
