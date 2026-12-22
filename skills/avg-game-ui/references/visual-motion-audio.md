# Visual direction, motion and sound

Read this when defining the look of the interface, drawing UI assets, or specifying animation and sound.

## Contents
- Find a direction from the story
- Tokens
- Component states
- Asset production and nine-slice
- Icons
- Motion
- Sound
- Quality check

## Find a direction from the story

1. Write one sentence: what is this interface *in the world*? A case file, a rain-streaked window, a studio mixing desk, a letter. If the answer is "a dark rounded panel", look further.
2. Collect physical references from the setting: printed matter, signage, instruments, packaging. Avoid collecting only other games' UI.
3. Extract four things: a line quality, a material, a palette of 1 accent plus neutrals, a typeface pair.
4. Choose **one** signature element that carries the identity (title screen, chapter card, choice animation, menu transition) and spend the budget there.
5. Set a loudness for each screen:

| Loudness | Screens |
|---|---|
| Quiet | Text box, log, settings, save |
| Medium | Choices, quick menu, evidence, map |
| Loud | Title, chapter cards, key decisions, results |

6. Test three directions on the same gray layout with the same line of real text. Pick after reading ten lines in each, not by a glance at a still.

Citizen Sleeper started from letterbox bars that make the player look out of a station window. Code Geass: Lost Stories reused the anime's noise and honeycomb transitions, so the interface belongs to the property. Gakuen Idolmaster reduces solid UI over the characters and uses frosted translucency to keep them close.

Loose, painterly art needs *stricter* text panels, not rougher ones.

## Tokens

Define before drawing. Names describe role.

| Group | Tokens |
|---|---|
| Color | `text`, `text-dim`, `panel`, `panel-alpha`, `line`, `accent`, `focus`, `danger`, `read`, `disabled`, one per character |
| Type | `body`, `name`, `choice`, `label`, `small`, `title` with size, weight, line height, spacing |
| Space | One base unit (8 px at 1080p) and multiples |
| Shape | Corner, border width, frame style |
| Motion | `fast` 120 ms, `panel` 220 ms, `scene` 400 ms, easing in and out |
| Sound | `move`, `confirm`, `cancel`, `error`, `open`, `page`, `toast` |

Provide a high-contrast set and, if needed, one per chapter or route. A route can shift accent and texture. Positions and meaning stay.

## Component states

Every interactive element needs all of these before it goes to production:

default · hover · focus · pressed · selected or on · disabled (with reason) · read or already chosen · new or updated · locked · loading · empty · error

Focus and selected must differ. Disabled must stay readable at 3:1.

Screens also need: first use, empty, full, longest text, largest text, offline or save failure.

## Asset production and nine-slice

- Author for the largest target (4K, or 2× of a 1080p canvas) and downscale. Pixel art: author at native and scale by whole numbers with nearest filtering.
- Never paint words into images, apart from the logo. Text in art cannot scale, translate, or be read aloud.
- Nine-slice every frame that holds text. Corners hold all ornament. Edges are uniform or tile without a seam. The center is flat: a gradient or texture there smears when stretched. Put center texture on a separate tiled or fixed layer.
- Minimum size of a nine-slice equals the sum of its opposing corners. Test at that size and at 3× width.
- Pad sprites in atlases by 2–4 px and use premultiplied alpha to prevent dark fringes.
- Deliver layered source, exported slices, slice margins, padding for the text area, state variants, and a token sheet. Name files `component_part_state@scale`.
- Budget memory by pixels, not file size. One 1920×1080 RGBA image takes 8.3 MB uncompressed. Trim transparent areas.

## Icons

One grid, one stroke weight, one corner style. Pair with a word wherever space allows. Give each an accessible name. Test recognition with five people who have not seen the game. Save, load, auto and skip are easy to confuse: a floppy disk and a folder mean little to younger players.

## Motion

| Interaction | Duration | Easing | Notes |
|---|---|---|---|
| Hover, press | 80–150 ms | ease-out | Color or 1.03–1.06× scale, not everything at once |
| List items entering | 20–25 ms stagger, 200 ms total cap | ease-out | Usable from the first frame |
| Box, dialog, menu in | 200–300 ms | ease-out | |
| Same, out | 150–200 ms | ease-in | Leaving is faster than entering |
| Full-screen fade | 300–400 ms, max 500 | ease-in-out | Longer only as staging |
| Toast | 200–300 ms in and out, 2–4 s hold | | Queue |
| Click-to-continue mark | 800–1000 ms loop | sine | Small amplitude; static under reduced motion |

These are practice values from general UI guidance. Tune by repetition: watch the animation 50 times in a row. AVG players see some of them thousands of times.

- Any input completes the animation. Never queue input behind it.
- Move by transform and opacity. Animating size or position in layout costs a relayout per frame.
- Direction carries meaning: forward and back move opposite ways; a detail panel opens from its item.
- One moving thing at a time near the text. Background loops stop or slow while the player reads.
- Put drama in rare places: a first-time chapter card may take 2 s, and be skippable.
- Reduced motion: replace with a cut or fade, and keep the final state correct.
- Deliver motion as numbers: property, from, to, duration, delay, curve, interruption behavior, sound cue. "Make it smoother" is not a specification.

## Sound

- One small family in the material of the interface: paper, wood, glass, circuit. Keep move sounds quiet and short (under 80 ms), confirm distinct from cancel, and error soft.
- Vary pitch slightly on repeated sounds. Limit how often the move sound can fire during fast scrolling.
- Buses: master, music, ambience, effects, voice, interface, text. **Text sounds get their own channel**, so they never cut a door slam or replace a voice.
- Text sounds: one short sample per character, pitched by personality, every second or third character, slight randomness, silent for spaces and pauses. Ace Attorney's rhythm of short bursts with rests avoids a machine-gun effect. Turn off when voice plays.
- Duck music by 3–6 dB under voice. Keep loudness consistent across voice files.
- Everything told by sound is also shown: phone buzz, off-screen knock, heartbeat.
- The player controls each bus, with a sample played on release of the slider.

## Quality check

- Cover the logo: does a screenshot still look like this game?
- Read ten minutes without a break. What irritates?
- Turn the screenshot gray: is the reading order still clear?
- Turn sound off, then animation off: is anything lost?
- Replace the art with the brightest background: does the box still hold?
