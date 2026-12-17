---
name: live2d-head-turn
description: Calibrate Live2D head turns against drawings or rendered references. Use for yaw, pitch, roll, cheek and jaw shape, sliding features, brow perspective, scalp and fringe gaps, neck height, landmark grids and overlay measurements.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# Calibrate a head turn

Keep the camera fixed when comparing motion. When matching a drawing, estimate the pose first and exclude the features under review from the final alignment. Aligning on the eyes can hide an eye placement error.

## Separate two measurement tasks

For motion comparisons, lock the crop and lighting. Hold expression and gaze constant with blinking and physics off. Export a 5 × 5 grid with neutral, half and full turns in both directions on each axis. Normalize each model once using its frontal face width and the midpoint between its eyes. Keep that origin through every turn.

Track a point on the painted surface with a fixed triangle and barycentric weights. Measure the lowest visible point on the chin separately. As the head turns, a different vertex can become the lowest point.

For each measurement f, compare changes from neutral. Compute `I(u,v) = f(u,v) - f(u,0) - f(0,v) + f(0,0)` to expose diagonal effects. Use signed eye and mouth line angles, far/near opening widths, nose offset from the lip center, lip-to-chin clearance and ear height. A wrong diagonal with good axes suggests a coupled key. Preserve approved axes with a residual weighted by `abs(u*v)` for normalized yaw u and pitch v, then fit intermediate keys.

For a single illustration, verify the original file and trace at native resolution. Mark ambiguous or occluded strokes unknown. Estimate camera-relative pose; camera tilt and head motion cannot be separated from one drawing. Do not assign angles from prompt labels.

## Estimate pose before judging features

Use x right, y down, z toward camera. Positive yaw turns screen right, positive pitch looks up. Convert angles to radians. Build a shallow depth template from the matching frontal drawing. Place the nose ahead of the cheek plane and the ears behind. Rotate centered points in order, using simultaneous assignments:

```text
x,z = x*cos(yaw)+z*sin(yaw), z*cos(yaw)-x*sin(yaw)
y,z = y*cos(pitch)-z*sin(pitch), z*cos(pitch)+y*sin(pitch)
x,y = x*cos(roll)-y*sin(roll), x*sin(roll)+y*cos(roll)
```

Use visible eye corners, lip corners, nose, chin and ear landmarks. Search the supported yaw and pitch range in 5° steps. Include roll if the drawing tilts. For each candidate, let P be the rotated points with z discarded and Q the corresponding drawing points. Use the same visible subset throughout the search.

```text
p = P - mean(P)                          # subtract the 2D centroid
q = Q - mean(Q)
scale = sum(dot(p_i,q_i)) / sum(dot(p_i,p_i))
translation = mean(Q) - scale*mean(P)
error = sqrt(mean(norm(scale*P_i + translation - Q_i)^2))
```

Reject coincident anchors and nonpositive scales. Search within one coarse step of the lowest error at 1° intervals. Vary the assumed depths and repeat without the ear to see how much the angles change. Report that range alongside the fitted pose. The registration script below operates on an already posed render; it does not estimate 3D angles.

Render the fitted pose. If it exceeds the rig limits, label the nearest available pose or extend a temporary calibration rig. Keep production bounds unchanged without approval.

For the final feature comparison lock orientation and register **only** homologous cheek, jaw hinge and chin points. For hair review register to stable facial points instead. Never stretch one axis to improve agreement. Keep the same registration anchors across revisions and record the transform. Use the bundled `scripts/register.py` with Python 3.10+ and Pillow. Resolve the script relative to this skill. Supply CSV in native pixels, with at least two separated anchors and one independent probe. Example:

```csv
role,name,model_x,model_y,ref_x,ref_y
fit,leftJaw,20,60,30,67
fit,chin,50,90,60,97
fit,rightJaw,80,60,90,67
test,nose,50,45,61,50
```

Run `python3 scripts/register.py model.png drawing.png points.csv overlay.png --grid 40`. The example gives scale 1 and translation `(10,7)`. The jaw fits exactly, but the nose still needs `(1,-2)` drawing pixels. Divide the residual by the scale to get model-image pixels. Convert through the render's camera scale before editing the rig. Arrows point toward the drawing. If the fit error rivals the test error, revisit the pose and anchors first.

## Construct the deformation

1. Draw the complete skull-to-chin profile with hair hidden. Preserve the change of curvature from temple through cheek into jaw. Parameterize arcs separately above and below the hinge. Match samples by arc length within each arc. Spread boundary displacements inward on a lattice with smooth neighboring differences. Inspect bidirectional contour distances and signed triangle areas. A single sharp chin correction can create a secondary notch.
2. Give each feature a local frame. For neutral center c and basis B, use `q = c_pose + B_pose * inverse(B) * (p-c)`. Fit pose columns from projected corner spans and local verticals. Carry iris and lids with one socket, then narrow the far lid independently. Rotate the brow ridge separately; the far brow slope can reverse. Shear the bridge about the nose tip. Allow the far lip corner to recede faster. On down-turns shorten only below the lip seam if the lower lip crosses the jaw.
3. Move the head relative to the neck before roll. Try `dy = -lever*sin(pitch)` for the missing vertical travel, accounting for existing projection first. Fit the lever from observed jaw displacement. Couple the ears and rear hair to the skull. Fade neck displacement from the hidden top to zero at the clavicles. Slide the shadow along the jaw. Measure crown, eyes, studs, chin and neck root separately. They need not travel equally.
4. Fit the scalp as curved depth bands. For a row of half-width R, use `z = depth*sqrt(max(0,1-(x/R)^2))` about its center. Use positive depth on the front fan and negative depth on the rear dome. Project each with the rotations above. Fit offsets to the whole outer arc. Preserve volume when a far lock narrows. Blend the part from rear anchor to front root. Interpolate lock travel along arc length with a smooth monotone ramp; let long ends hang rather than inherit jaw rotation. Attach clips to the supporting sheet.
5. Place a hidden backing edge inside the covering lock with spare travel on both sides. Make just the seam share the covering lock's motion. Fade back to the backing's own field toward its interior. Preserve intentional negative space between tips.

## Verify the export

Render each pose with the following layer combinations:

- **Hair hidden:** trace the upper skin boundary at 50% alpha. Mark both ends of each brow.
- **Front hair over skin:** hide rear fill and ornaments. Sample hair coverage along the recorded skin boundary to find gaps.
- **Full model:** trace the first hair pixel per column and the outermost hair pixels per row. Mark the exposed parting peak and measure the gap to the brow directly beneath it.

A closed seam can hide a lost peak. If the whole cap rides high, move the shells and long roots together before adjusting overlap.

Inspect both diagonals at raised and lowered pitch, the neutral and intermediate turns. Sweep a circle and both diagonals between keys. Check for reversals, flipped cells, ear jewelry in front of far hair and lip clearance while speaking. Restore physics and replay fast reversals. Deliver paired renders, registration residuals and the worst pose, including untouched views checked against baseline.
