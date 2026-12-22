# Type, color and accessibility

Read this when choosing sizes, fonts, colors or settings, or when auditing readability and access.

## Contents
- Text size by platform
- Setting text
- Choosing fonts
- Contrast and color
- Settings players need
- Screen readers and self-voicing
- Time, motion and flashing
- Stylized fonts without excluding players

## Text size by platform

XAG 101 minimum default sizes, measured as **body height** (top of the tallest ascender to bottom of the lowest descender in a screenshot), not the font-size field:

| Platform | Minimum | At 4K |
|---|---|---|
| PC, VR | 18 px at 1080p | 36 px |
| Console on a TV | 26 px at 1080p | 52 px |
| Phone, tablet, streaming | 18 px per 100 DPI: 36 at 200, 72 at 400 | |
| Subtitles over video (GAG) | 46 px at 1080p, by default or as an option | |

These are floors for the *smallest* text, including button labels and save dates. Body text in a reading game sits well above them: start at 36–42 px on a 1080p canvas.

**Handhelds.** Test on the device. Physical size is `px / PPI × 25.4` mm.

| Device | Canvas | PPI | Body start value |
|---|---|---|---|
| Switch, 6.2 inch | 1280×720 | 237 | 28 px. Designers report thin CJK breaking up at 14–18 px; treat 20–22 px as the floor for secondary text |
| 7.9 inch handheld | 1920×1080 | 279 | 40 px |
| 5.5 inch phone | 1920×1080 | 400 | 72 px body height |

A 1080p layout with 38 px body shrinks to about 25 px on a 720p handheld, which is usable. Its 21 px quick-menu labels shrink to 14 px, which is not. Check the smallest label, not the body.

To preview handheld size on a monitor, zoom to `monitor PPI / device PPI`. A 127 PPI laptop shows a 237 PPI screen at true size at 54%.

Text scales to at least 200% of the minimum with nothing lost and scrolling in one direction only. Decide what gives at 200%: let the box grow upward, or split the line into pages. Never clip.

## Setting text

| Property | CJK | Latin | Basis |
|---|---|---|---|
| Line length | 25–30 characters, max 40 | 50–75, max 80 | Practice; XAG ceiling |
| Fast or voiced-over subtitles | about 20 | max 40, two lines | GAG, XAG 104 for 40 |
| Line height | 1.5–1.7× | 1.5× | XAG at least 1.5 |
| With ruby above | add half the body size or more, on every line | | Practice |
| Paragraph gap | 2× line spacing | same | XAG |
| Letter spacing | 0–0.05 em | up to 0.12 em when no spacing option exists | XAG |
| Alignment | start-aligned, ragged end | start-aligned | XAG: no centering or justification for blocks |

- Use sentence case. Reserve capitals for one- or two-word labels.
- Emphasize with weight, color plus weight, or CJK emphasis dots. Avoid synthetic italics for CJK.
- Lay out the whole line before revealing it, so words do not jump to the next line while typing.
- Set a minimum box height for the usual line count, so the name and controls hold still.

## Choosing fonts

Shortlist by checking, in this order: license for embedding in games and for each platform; glyph coverage for every shipped language, including character names and rare characters; clarity at the smallest size used; at least regular and bold weights; then character.

- Medium weight often reads better than Regular for light text on dark, especially for Ming/Song faces with thin horizontals.
- Pair one story face for dialogue with one plain sans for interface and settings.
- Choose the CJK face as deliberately as the Latin one. Default Noto in the Chinese version of an ornate game looks unfinished.
- Match apparent size when mixing scripts. CJK glyphs fill the em box; Latin needs roughly 105–115% to match.
- Check confusable pairs in names, codes and clues: `I l 1`, `O 0`, `己已巳`, `ー 一`, `シ ツ`.
- Give traditional Chinese, simplified Chinese, Japanese and Korean their own regional fonts. Shared code points are drawn differently.

Offer these alternatives in settings: story font, plain sans, and where coverage allows a low-vision face (Atkinson Hyperlegible) and OpenDyslexic. The last two are essentially Latin faces, so confirm the CJK fallback and hide options that do nothing in the current language.

## Contrast and color

| Case | Minimum (XAG 102) |
|---|---|
| Body text, icons and controls that carry meaning | 4.5:1 |
| Large text; text on disabled items | 3:1 |
| High-contrast mode, all UI | 7:1 |

Measure against the *worst* pixel area behind the text. Use `scripts/contrast_check.py` with real backgrounds and the text region. Outlines and shadows help but do not excuse a failing panel.

- Default to light text on a dark, neutral panel. Soften to about `#f2f0ea` on `#101216` to reduce glare in dark rooms while staying above 15:1.
- Avoid saturated red for body text: it scored worst for fatigue in a negative-polarity study, and it is invisible to some players on dark panels.
- Meaning never rides on color alone. Add a name, icon, shape, position or word.
- Character colors: choose lightness first (all at 4.5:1 or better on the panel), then hue. Run a color-vision simulation for characters who appear together.
- Focus must be unmistakable: outline plus fill or size change, visible on both light and dark areas.
- Name colors by role (`text`, `panel`, `accent`, `focus`, `danger`, `read`, `unread`), so high contrast is one swap.

## Settings players need

Put accessibility on the first settings page and offer it before the prologue plays. A shortcut that only the manual mentions does not count.

**Text**: size (80–200%), speed including instant, font, box opacity 0–100%, line spacing if possible, high contrast.
**Playback**: auto delay, wait for voice, skip read or all, continue skipping after choices.
**Audio**: master, music, effects, voice, interface, text sounds; per-character voice volume; mono; keep voice playing after advance.
**Motion**: reduce motion, screen shake, flash reduction.
**Input**: remap, single-key shortcuts off, hold or toggle, cursor speed.
**Captions**: speaker names, captions for meaningful sounds, subtitles for songs and background chatter.

Behavior: apply immediately with a live sample line that uses the current speed and box; save without an Apply button; reset per page with confirmation; reachable at any moment, including during voiced lines, choices and cutscenes. Read the platform's own caption, contrast and motion preferences for first-run defaults.

## Screen readers and self-voicing

- Speak the complete line once, when it starts: name, then text. Never announce each typed character.
- Reading order: name, line, choices, quick menu.
- Label icon buttons, sliders (name, value, unit), save slots (slot, chapter, date) and toggles (state).
- Describe CGs and silent action that the plot needs. Write the description with the scenario, not after release.
- Speak choices with their state: "Open the envelope, chosen before".
- Self-voicing should duck music rather than talk over it.
- Puzzle and investigation screens need a list alternative to pointing. See [subgenre-systems.md](subgenre-systems.md).

## Time, motion and flashing

- Player-paced text is the baseline. When text disappears on its own, let players extend it up to 10× or turn the limit off (XAG 116). Timed choices that are part of play are exempt from the guideline. Still offer an option for more time or no limit.
- Reduced motion: replace slides, zooms and parallax with a cut or short fade. Stop looping background motion behind text. Disable shake.
- Nothing flashes more than three times per second over a large area. Saturated red flashes are riskier. Check glitch, lightning and camera-flash effects with a photosensitivity tool, because a disclaimer does not make them safe.
- Do not require button holds for destructive confirmation.

## Stylized fonts without excluding players

Follow Pentiment's two guardrails. First, an easy-reading mode that swaps every stylized face for a clear one, reachable at any time. Second, whatever the lettering implies (class, education, mood) is redundant with something else in the text, so players in easy-reading mode miss no clue.

Keep stylized faces for titles, chapter cards, short interjections and props. When a prop is handwritten, offer a plain transcript of it.
