# Reading layout

Read this when choosing a dialogue format, placing the text box, or designing choices, names, portraits and layers.

## Contents
- Pick a dialogue format
- ADV layout in numbers
- Text box surface
- Who is speaking
- Choices
- NVL, feed, bubble and hybrid rules
- Layer order
- Diegetic or not
- Common failures

## Pick a dialogue format

Decide from the script, not from taste. Count the share of dialogue, the length of narration blocks, the number of sprites per scene, and the CG budget.

| Format | Fits | Costs | Examples |
|---|---|---|---|
| **ADV**, box in the bottom quarter to third | Mostly dialogue, expressive sprites | Eyes stick to the bottom and miss expressions | Ace Attorney, most commercial VNs |
| **NVL**, text over most of the screen | Long monologue, horror, literary narration, few CGs | Covers art; hard to find the speaker after a pause | Tsukihime, Fate/stay night |
| **ADV/NVL hybrid** | Dialogue story with dreams, memories or other narrators | Two type systems and a transition to maintain | Grisaia, Tsukihime remake |
| **Side feed**, column that scrolls up | Isometric or free-roam view, dense text, skill checks | Loses symmetrical two-sprite staging | Disco Elysium |
| **Bubbles or free text** | Comic staging, walk-and-talk, cinematic scenes | Readability breaks on busy art; every line needs placement | Oxenfree, Paranormasight |
| **Phone or desktop frame** | Chat fiction, a single-location premise | Weak at long narration | Needy Streamer Overload |

Default to ADV when undecided. Switch formats only when the change means something (time, narrator, dream), and hold each format long enough to become familiar.

## ADV layout in numbers

For a 1920×1080 canvas. Scale proportionally, then check physical size per platform.

| Element | Start value | Basis |
|---|---|---|
| Text column | Centered, 60% width (1152 px), about 20% margin each side | Practice; Ren'Py's own default is similar |
| Body size | 36–42 px | Clears the 26 px TV floor with room for handhelds |
| Characters per line | 25–30 full-width, or 50–75 Latin | XAG ceilings: 40 CJK, 80 Latin |
| Line height | 1.5–1.6× | XAG: at least 1.5 |
| Lines per box | 3; hard limit 4 | Players dislike small text in big boxes |
| Box height | 24–30% of the screen | Practice |
| Name | Top-left of the text column, same size as body or slightly larger | Proximity |
| Click-to-continue mark | Directly after the last character, or one fixed corner | Never both |
| Quick menu | One row under the text, right or center | Thumb reach on touch |
| Outer safe margin | 5% on TV; safe-area insets on phones | Practice, platform APIs |

Check the arithmetic together: `column width = characters per line × font size`. 1152 / 38 ≈ 30 characters. If the column, size and count disagree, the column is wrong.

Leave faces and hands clear. Sprites are usually cropped at mid-thigh, so the box may cover legs but never a chin or a held prop. Give the artist the box as a template layer before CG composition starts.

## Text box surface

Order of preference for a story-first game:

1. **Bottom gradient**: dark, transparent at the top, full strength before the first text line begins. The name also needs full strength behind it.
2. **Translucent panel** with a quiet edge, when the art style wants a visible object.
3. **Letterbox** with text on the bar for cinematic scenes.
4. **No box** with a strong outline and soft shadow, only for short lines over art you control.

Opacity that guarantees contrast for white text over *any* background with a black scrim:

| Target | Engine blends in sRGB (Ren'Py, browsers, Godot 2D default, Unity gamma) | Engine blends in linear light (Unity linear, HDR 2D) |
|---|---|---|
| 4.5:1 | 0.54 | 0.82 |
| 7:1 | 0.66 | 0.90 |

The same slider value therefore looks lighter in a linear Unity project than in the Photoshop or Figma comp. Measure the engine's output. Run `scripts/contrast_check.py` on the brightest and noisiest backgrounds, using the real text region.

Blur behind the panel softens detail but does not lower brightness, so it cannot replace opacity. Give players an opacity slider covering 0–100%.

## Who is speaking

Use at least two cues, and never color alone:

- Name in a fixed place on every line, not only when the speaker changes.
- Speaking sprite at full brightness, others dimmed (start at 55–70% brightness). Keep one lighting change per speaker change, 150–250 ms. Do not dim during narration.
- Side portrait when the speaker is off screen, when more than three characters share the scene, or in NVL.
- Character color on the name only. Keep body text in one color.
- Text sounds with a pitch per character when there is no voice.

Mark thought, narration, phone and off-screen speech consistently: brackets, a different box edge, a small icon. Avoid italics, which are hard to read in CJK (synthetic slant) and slow for dyslexic readers. Hide standing sprites when a full-screen CG appears.

## Choices

- Write the option as what the character will say or do. If the spoken line will differ, the option must still predict its intent.
- Offer 2–4 options. Beyond 5, split the decision or use a scrollable list with clear focus.
- Keep the prompting line visible while the options are open.
- Place options in the middle or lower-middle, away from faces. On phones keep them in the lower two thirds.
- Hold options to two lines. Buttons grow in height; text does not shrink.
- Ignore clicks and confirms for about 300 ms after options appear, so rapid advancing cannot pick one. Do not preselect an option with the confirm button already held.
- Stop auto and skip at every choice. Autosave just before it.
- Mark options chosen in earlier playthroughs with a mark plus a word. Let players turn it off if it spoils a mood.
- Show locked options only when knowing they exist is useful. Then give the reason in text.
- For options with hidden conditions, decide deliberately whether to signal consequence. A route-deciding choice needs some cue, at the moment or in the log.
- Timed choices: see [subgenre-systems.md](subgenre-systems.md#real-time-dialogue).

## NVL, feed, bubble and hybrid rules

**NVL.** Darken the whole art layer (start at 0.65–0.75). Keep the same 25–35 character column rather than the full width. Limit a page to about 8–12 lines with a blank half-line between paragraphs. Break pages at paragraph ends, written by the author. Repeat names for dialogue. Dim earlier paragraphs slightly, staying above 4.5:1.

**Feed.** Put the newest text at the bottom and the options directly under it. Dim older entries. Do not move the feed while the player scrolls back; show a "new line" control instead. Allow at least 28% width on 16:9. Keep the panel orderly even when the art is loose and painterly.

**Bubbles.** Point the tail at the speaker and clamp the bubble to the safe area. Reserve size for the full line before typing. Define what happens when the speaker leaves the screen. Cap bubbles at about 3 lines and send long speech to the box. Provide a standard-box option.

**Free text.** Give each placement a contrast check. Keep a fallback position for translations that run longer.

**Hybrid.** Announce the switch with one transition (300–400 ms) and use the same font family in both. The log must merge both formats in order.

## Layer order

Let one shell own which screens are visible. Scattered show/hide conditions are the usual cause of overlapping menus. Name the layers instead of inventing numbers:

| Order | Layer | Input |
|---|---|---|
| 1 | Background, CG | none |
| 2 | Sprites, effects | none |
| 3 | Letterbox bars | none |
| 4 | Text box, name, quick menu | advance |
| 5 | Choices, investigation overlay | captures |
| 6 | Full screens: log, save, settings, evidence | captures |
| 7 | Confirmation | captures, blocks 1–6 |
| 8 | Loading, chapter transition | blocks all |
| 9 | Toasts | none, never blocks |
| 10 | Orientation notice (mobile) | blocks all |

Keep letterbox bars independent of the dialogue script's lifetime, so a camera move or wait command cannot remove them. Exactly one layer receives input at a time. Opening a full screen pauses auto, skip and any choice timer. Closing it restores focus to where it was.

## Diegetic or not

Decide per element, by what happens if the player misses it.

| Element | Default |
|---|---|
| Save, load, settings, log, skip | Plain, non-diegetic, always reachable |
| Route-deciding prompt | Plain, or diegetic plus an explicit cue |
| Phone, notebook, map, case file | Diegetic frame around standard controls |
| Mood: static, tearing, handwriting | Meta effect with a reduced version |
| Hotspots | Spatial marker, toggled or on demand |

Steins;Gate's phone trigger and Chaos;Head's delusion trigger show the risk: memorable, yet many players missed route conditions because nothing signalled them. Keep the fiction and add the signal: a notification sound, a persistent unread badge, an entry in the log.

Four strategies that have worked:

- **Disciplined wildness** (Persona 5): extreme style on a strict red/black/white palette with lines that lead the eye. Decoration drops where decisions are expensive, such as shops. Still tiring for long reading, so quiet the text box.
- **One frame for everything** (Needy Streamer Overload): a single fake desktop holds all systems. Saves transitions and suits short online-style prose.
- **Physical on transition only** (Obra Dinn): the book is a flat, instant UI while reading and becomes a 3D page only during the turn.
- **Deliberate friction** for horror or moral pressure. It must be a chosen effect, never a hard-to-read font or an unresponsive button, and it must stop at system menus.

## Common failures

- Large box, small text.
- Full-width lines on 16:9 or ultrawide.
- Patterned or saturated box competing with the text.
- Gradient that is still thin behind the name or first line.
- System functions behind unlabeled icons, right click, or a key nobody mentions.
- Save or settings disabled during voice or animation.
- Box position changing from scene to scene for variety.
- Text box covering the detail the line is talking about.
