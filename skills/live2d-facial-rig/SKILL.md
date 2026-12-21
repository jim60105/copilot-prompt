---
name: live2d-facial-rig
description: Rig or refine Live2D eyes, blink rebound, iris highlights, brows, lip sync, vowels and expressions. Use for eye clipping, gaze convergence, drifting pupils, mouth seams, jaw collisions or expressions that override speech.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# Rig facial controls independently

Keep the eyelids able to close during any expression. Let live speech control mouth opening while the expression controls lip shape.

Save the approved neutral pose and expression sheet before editing. For each parameter, record its range, default and which part of the player writes it. Normalize eye opening to the resting value. A wide-open key can exceed that value.

Work in canvas pixels with y increasing downward. Render close-ups directly at high resolution and check the result at the intended display size.

## Eye construction

- Separate aperture mask, sclera, upper ink and lashes, lower rim, iris disk, pupil, reflections and brow. End the white on a curved corner and let ink taper past it. Reconstruct the full iris behind the lids. Align distinctive markings to the pupil axis at rest. Keep reflections inside both the disk and aperture by using an appropriate composite mask or clipped art supported by the target runtime.
- Use a socket parent for head perspective. Map neutral local offsets onto the projected eye axes. Narrow the far opening independently from the disk. Check both pupil centers relative to their own inner and outer corners. Do not offset both toward the bridge to fix one eye. Move the lids with vertical gaze, upper more than lower, fading gaze lift to zero at closure.
- Draw one closed seam `C(t)` from inner to outer corner. For each lid use `C(t) + open * (rest(t)-C(t))` as a starting key, then sculpt intermediate contours. Keep the smile arc controllable at closure. Hide residual iris and sclera at full closure, including fractional head angles. Keep each brow on its own forehead arc; trace inner and outer tips with hair hidden. Move both paint impressions together if a second brow is drawn over fringe.

## Make the blink readable

Try closing the lids in 84 ms and reopening them over 154 ms. Ease the last fifth of opening. If one eye trails by d seconds, hold each eye shut longer than `d + 1/minimum_fps`. This gives the player time to display both eyes closed in the same frame. Test several blink start times within a frame at the lowest supported rate.

Use lid closure `c = 1-clamp(open/rest,0,1)`. For a host implementation, update two lag states in order with `lag(a,b,tau) = a + (b-a)*(1-exp(-dt/tau))`. Drive fast from c and slow from fast. Try 25 and 70 ms. Set `j = clamp(gain*(fast-slow),-1,1)`. A held lid settles and reopening reverses the sign. For a physics asset use consecutive pendulum outputs and tune against the same pulse. Avoid applying both implementations.

Measure offsets from the moving disk center. For a pronounced rebound, try `x' = x*(1+0.063*j)` and `y' = y*(1-0.105*j)+D*j`. Start D at a small fraction of iris height. Apply this deformation once to all layers.

Keep the pupil close to the disk center while the upper glint trails it. Move the lower reflection a shorter distance in the opposite direction. For saccades, calculate separate fast-minus-slow signals for gaze X and Y. Hold the gaze steady and check that the reflections return to their original positions on the disk. Keep transient compression separate from static eye size.

## Build a mouth surface

1. Start with a grid of five openings by five frown-to-smile values. Draw matching upper and lower seam coordinates at zero. Use a continuous gap envelope, for example `gap(t) = height*open*4*t*(1-t)` for t from left to right. Allocate more travel to the lower lip. Shape the corners separately. Mask teeth and tongue to the cavity; hide the cavity at closure.
2. Author spread, funnel, pucker and lateral bias as independent deltas. Weight shape deltas by `smoothstep(0,smallOpening,open)` so closed lips stay sealed. Smoothstep means clamp the normalized input s to 0..1 then use `s*s*(3-2*s)`. Start A tall, I shallow and wide, U narrow and pursed, E medium and spread, O open and rounded. Preserve the host's phoneme mapping. Normalize competing viseme weights during transitions.
3. Lower the jaw with opening, fading toward the hinge. Move the chin contact point and neck shadow with the same jaw. Measure the lower lip against the visible jaw at the lip's x coordinate through bias and pucker extremes. Limit compression below the seam to preserve the upper line. If a thin lip thickens after export, inspect transparent atlas margins first.

### Map speech weights to mouth controls

For a five-vowel driver, accept finite weights in `[0,1]` and treat omitted vowels as zero. Use these normalized starting values, then tune against the painted shapes:

```text
d = max(1, a+i+u+e+o)
opening = (a + 0.22*i + 0.34*u + 0.58*e + 0.84*o)/d
spread  = (i + 0.55*e)/d
pucker  = u/d
funnel  = o/d
cornerOffset = 0.12*spread - 0.18*(u+o)/d
```

For `a=0.7, o=0.3`, expect opening `0.952` and funnel `0.3`. A lone `a=0.2` should open the mouth only one fifth. Dividing by the raw weight sum would turn that quiet sound into a full opening.

Distinguish an active all-zero sample (closed pause) from an absent speech stream (return control to the expression). Add the corner offset to emotional form and clamp to the rig's range. When a new expression interrupts a fade, interpolate from the current expression offsets. Keep cheek lift independent of blush opacity. Check the transition during a sustained vowel without restarting the motion.

## Check the exported face

Isolate one writer first. Freeze head, gaze, automatic blinking, speech, expression offsets and physics. Capture neutral, midpoint, limit and reset on each side. Check the actual aperture or vertices in socket coordinates as well as rendered visibility. Record the largest unintended displacement in canvas pixels against a tolerance chosen from the artwork.

| Driven control | Required response | Protected sample |
|---|---|---|
| One brow | Its inner and outer tips follow the authored arc | Opposite brow and both iris centers |
| One lid | Its aperture narrows and hides the iris at closure | Opposite aperture and the unmasked iris disk's shape with rebound off |
| Jaw opening at fixed form | Lower lip follows the jaw and the cavity appears | Brow tips and eye corners |

Account for authored links explicitly. A stationary protected point proves little if the target also failed to move. Reset and compare with neutral before restoring live writers. Report binding **pass** or **fail** independently of visual **review** or **unverified** views.

- **Eyes:** wink on each side and look up and down through diagonal head turns. Check pupil clipping, shared shut time, peak rebound and settling.
- **Mouth:** hold a full smile and then a frown through each vowel and silence. Check jaw clearance and look for exposed teeth or tongue at closure.
- **Unexpected motion:** repeat the failing pose with physics disabled to distinguish paint and keyform defects from transient overshoot.

Return neutral and expression crops plus the worst intermediate frame.
