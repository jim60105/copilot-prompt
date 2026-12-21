---
name: live2d-body-rig
description: Design and debug Live2D full-body deformation, grounded stance, arm gestures, hand contact, outfit toggles and garment seams. Use for rubber arms, sleeve swaps, floating fingers, exposed cut edges and disappearing meshes.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# Rig body movement and hand contact

## Establish the baseline

Check how each limb and garment follows its parent in the exported model. A sleeve should move with the wrist without shortening the arm when the cloth gathers.

Compare the exported hierarchy with the editable rig. Record draw order, masks, keyed ranges, rest pivots, hit priorities and which controls allow interruption.

For each outfit, capture the same front view with physics off and again after the simulation settles. Mark the shoulder, elbow, wrist, fingertip, chin contact, pelvis, knee and ankle in canvas coordinates. Label sides from the character's perspective.

Isolate one control at a time with idle, tracking and physics off. Measure both the intended movement and the largest change in a protected landmark from the same reset pose. Sweep intermediate values and both limits before restoring the default.

- Bend one elbow. The cuff must follow the wrist while the opposite wrist stays fixed relative to its shoulder.
- Move a free hem. Its tip should travel while the sewn edge stays within the agreed seam clearance in the torso frame.
- Switch an outfit. Check actual garment visibility and compare the underlying skin vertices with the previous pose. Exclude any deliberate pose change by holding the same gesture on both runs.

Record the writer, pose, allowed coupling and measured drift in canvas pixels. Mark binding **fail** if a required response is missing or a protected sample exceeds tolerance. A binding **pass** still leaves unsampled views **unverified** and ambiguous silhouettes in **review**.

## Shape the body field

1. Separate lean, yaw and weight shift. Model a torso row as an ellipse with horizontal radius a and depth b. For a front surface angle t use `x = a*sin(t)`, `z = b*cos(t)`. At yaw u add `x*(cos(u)-1)+z*sin(u)` to x. Fit a and b per row, blend across shoulders and waist, and reuse the field on fitted layers. Keep loose cloth offsets separate.
2. Delay the shoulder response to head and body, drive pelvis from body balance, and taper leg movement toward planted ankles. Try `w = 1-s*s*(3-2*s)` with s clamped from 0 at pelvis to 1 at ankle. Watch knee travel and heel drift in the rendered output. Countershift only where the stance supports it.
3. Attach a resting arm to the transformed shoulder. Sampling the torso at every arm vertex lets shoulder and hip slides bend a straight forearm. Rotate upper arm about shoulder, propagate the new elbow, then rotate the forearm and wrist in sequence. Blend only near joint creases. Measure distance from interior forearm markers to the elbow-wrist line relative to rest. Use separate delayed rotations for life instead of widening the bend region.
4. Fade loose arm swing out as a grip or support gesture takes ownership. Keep cuff and wrist pivots together. Put sleeve gathering on a cloth child so the upper arm retains its length. Extend elbow paint through the transition before adding flex.

### Compute arm pivots without stretching the forearm

Let S, E, W and F be rest positions of shoulder, elbow, wrist and fingertip. Read the posed shoulder S′ from the torso. Use the upper arm's total rotation a in canvas space, including inherited shoulder rotation once. Let b and c be additional elbow and wrist rotations. With `R` the 2D rotation matrix, compute:

```text
E′ = S′ + R(a)     * (E-S)
W′ = E′ + R(a+b)   * (W-E)
F′ = W′ + R(a+b+c) * (F-W)
```

Use the same transform for every vertex of a rigid segment. Near the elbow, blend the upper and lower predictions with `w = t*t*(3-2*t)` where t increases from 0 to 1 across the joint band. In a nested rig, key only the additional rotation at each joint. Use the equations above as canvas-space checks. If the wrist follows twice as far as expected, check for inherited rotation baked into child keys.

## Keep the fingers on the chin

Use alternate art when the pose reveals a different surface or reverses overlap. For a chin rest, draw bent forearm and cuff with an elbow pivot shared with hanging art. Split fingers across the jaw if a thumb belongs behind it. Preserve grain, stitching and shadows from the approved sleeve. Start the bent sleeve aligned with the hanging sleeve. Cover the lapel cut first, then retire the hanging cuff and its shadow. Switch the hand at its own best overlap. Avoid two opaque exterior contours in a crossfade.

At the approved contact pose, identify the jaw triangle beneath the fingertip. Record its vertex indices and the barycentric weights of the contact point. Preserve any deliberate fingertip offset in the jaw's local frame. At pose p compute `target = sum(w_i * jaw_i(p)) + rotated_contact_offset`.

For a posed arm parent P, the local correction is `inverse(P)(target) - inverse(P)(F′)`. Invert both points separately. Applying the inverse to a displacement as if it were a point introduces a translation error. Increase the correction weight from zero near the elbow to full near the fingers. Rotate the wrist for large corrections.

Sample pitch, yaw, roll and jaw opening together. If the rig cannot bind all axes together, split the corrections across nested deformers and measure the remaining error at the corners. Fade contact weight with grip. Measure drift during approach separately from the hold.

## Preserve coverage and switch safely

- Use a keyed opacity carrier supported by the exporter. Part membership alone may leave art visible. An identity gate must reproduce the parent's lattice and extents. A coarse one-cell gate reinterpolates curved motion from corners. Compare coincident interior material points along waist and shoulder while twisting.
- Cover the entire legal parameter domain on every keyed ancestor. A control with a negative gesture and a positive cover needs keys through the positive limit even on an unchanged branch. A missing branch can hide a drawable with opacity still at one. Inspect actual visibility and rendered pixels.
- Drive switches from current pose progress. On cancellation release the grip and return the arm before restoring hanging sleeves. Interrupt at multiple times, reverse the transition, and repeat taps during return. Verify shadow ownership and check the exposed base with each removable layer off.
- Bind hit polygons to the same moving parents. Convert pointer coordinates through the inverse camera transform. At overlaps define explicit priority, for example face, raised arm, then hair. Test newly exposed neck and shifted wrists with zoom and pan.

## Reject folds before delivery

For each indexed triangle compute `A = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)` in one consistent coordinate frame. Flag degenerate rest triangles separately. Track `A_pose/A_rest` after all parent transforms. Reject zero or negative ratios. Investigate small positive minima and rapid changes even on currently hidden art. Widen the displacement falloff before reducing intended travel. A positive ratio cannot detect distant surfaces crossing. Check actual alpha coverage and draw order too.

Sweep midpoints as well as extremes with opposed body and cloth inputs. Track fixed points on the painted surface because mesh centroids shift as the shape changes.

Report these measurements alongside the neutral comparison and a transition strip with and without outerwear:

- Minimum signed area ratio, mesh name and pose.
- Fingertip contact error as a fraction of hand length.
- Ankle drift as a fraction of character height.
- Frame number and affected layer for any visibility loss.
