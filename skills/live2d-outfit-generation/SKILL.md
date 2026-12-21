---
name: live2d-outfit-generation
description: Design and produce a new Live2D outfit on an approved body with masked repainting or local image generation. Use for outfit variants, registration drift, an open coat that redraws the shirt, or preserving face, hair and hands across clothing passes.
---

# Dress a registered character

Keep approved art and generation records local. Use a local painting tool or an authorized local inpainting backend. Never upload private references. Work on copies. Set `S` to this skill's absolute directory. Use Python 3.11+, Pillow, NumPy and SciPy for [lock_pass.py](scripts/lock_pass.py). Use it to reconcile a finished pass; supply the drawing or generation step separately.

## Lock the base and plan the order

1. Choose one approved neutral with the intended hand positions. Preserve the original canvas, color space, scale and padding through every pass. Use an opaque working plate for RGB-only generators. Keep the original alpha and the backing color separately. If given only a clothed reference, recover or redraw the missing base before promising a removable outfit.
2. Mark the neck, shoulder seams, elbows, wrists, waist and feet. Mark protected skin, face, hair, fingers and any approved embroidery. Save a binary protection mask, white where parent pixels must survive. Split hair or fingers into foreground layers when new fabric must continue behind them.
3. Sketch a draw-order map for the neutral and the widest requested gesture. Work inside out. For a cardigan, approve the blouse first, then the front panels and sleeves, then buttons or accessories. Keep hidden lower layers from earlier passes. Give each removable piece its own contact shadow.

## Produce one candidate at a time

- Start each candidate from the last **approved** parent. Paint an edit mask past the desired outer ink by at least the stroke and feather widths. Limit growth near fingers. Give loose garments their own silhouette instead of dilating the body uniformly.
- For manual work, paint on a separate layer and export a full-canvas composite. For local inpainting, confirm mask polarity with a small pass. Keep output dimensions fixed and disable automatic face restoration, framing changes and whole-image enhancement. Record the actual crop transform if the backend processes a subregion. Reject unregistered returns.
- Specify the garment and overlap explicitly. For example, request “open blue cardigan, two continuous front edges over the ivory blouse, ribbed cuffs ending at the wrist, matching ink width and light direction”. Hold the seed fixed while adjusting one variable. Widen the edit zone for clipped ink; reduce repaint strength for lost stitching. Compare multiple seeds only after registration holds.
- Save the parent, candidate, masks and actual per-image settings locally. Record model revision, prompt, seed, sampler, repaint strength, crop and selected image index. Avoid inferring the selected seed from the first item in a batch.

## Restore the parent outside the pass

Use same-size 8-bit images with matching backing and color space. Supply **full replacement pixels**, not a transparent clothing overlay. Export separate hard grayscale masks (0 or 255) for the tool. Keep generator feathering inside the approved edit boundary.

```sh
python3 "$S/scripts/lock_pass.py" base.png blouse.png blouse-zone.png pass01 \
  --protect locked-areas.png --seed 417
```

Review `pass01/locked.png` against the parent. Check `pass.json` for discarded changes and input hashes. Treat widespread changes outside the edit as a registration warning even if the tool restored those pixels. Inspect the seam at native size. Move it to unchanged paint if the hard boundary crosses a gradient.

### Recover an inner layer between open panels

Paint or derive a binary `barrier.png` with the entire outer garment and its ink white. Close gaps at the lapels and waist where an interior flood could escape. Keep the visible inner opening black. Choose an interior coordinate on the shirt, measured from the top left of this canvas. Replace the example coordinates below.

```sh
python3 "$S/scripts/lock_pass.py" pass01/locked.png coat.png coat-zone.png pass02 \
  --protect locked-areas.png --barrier barrier.png --restore 310 420
```

Use another `--restore X Y` for each disconnected opening. Inspect `restored.png`: the four-connected flood should cover the visible shirt and stop at the outer line. If it reaches a sleeve, correct the barrier or paint the exact restore region into `--protect` and omit both flood options. Use the parent shirt for the interior. Paint any new contact shadows separately after restoration.

## Accept and hand off

- Blink between parent and result at the pupils, jaw and wrists. Demand zero changed RGBA pixels in protected zones. Check a fixed iris and cheek sample for accidental color shifts before accepting any newly exposed face region. Reject drift rather than warping the head to fit a garment.
- Toggle the garment off. Check for duplicate cuffs, stray shadows and missing underlying material. Inspect a contrasting background after restoring transparency. Reuse the approved base matte outside garment changes. Never apply white-background removal to straight RGBA.
- Hand off the approved parent, `locked.png`, `effective-mask.png`, `pass.json` and a note on occlusions for each pass. Use the effective mask as a search area, not a finished boundary. Trace each independent surface and extend it behind its occluders. Keep all files together in the private project. Do not promote a composite to a finished moving layer without checking hidden paint.
