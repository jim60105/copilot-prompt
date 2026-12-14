---
name: nai-to-anima-prompt
description: Convert a NovelAI (NAI Diffusion V3/V4/V4.5/V5) image prompt into an SD-WebUI / Forge prompt for the Anima model, written as Danbooru tags plus a natural-language description. Handles NAI weight syntax ({tag}, [tag], 1.5::tag::, negative weights), artist:name tags, multi-character prompts with `|` or separate character boxes, source#/target#/mutual# interaction tags, Text: blocks, quality presets, Undesired Content, and NAI PNG metadata JSON. Use whenever the user pastes a NAI prompt and wants it to work in SD-WebUI, Forge, A1111 or Anima, asks to "port", "translate" or "convert" a NovelAI prompt, or shares NAI image metadata to reproduce the picture locally, even if they do not name Anima.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# NAI → Anima prompt converter

Turn a NovelAI prompt into a positive and a negative prompt that Anima understands in SD-WebUI. The result has two parts inside the quality template: the original tags in SD-WebUI syntax, then one short English paragraph that carries what tags cannot.

NAI tags are already Danbooru-like, so the tag part is a **format conversion**: keep the user's tags, their order and their meaning. The craft goes into the natural-language part.

Reference files:

- `references/nai-syntax.md`: NAI syntax in full (weights, V5 tags, multi-character, Text:, metadata). Read it when the input uses syntax not covered below.
- `references/anima.md`: Anima's rules, the rating map and what to do with each NAI-only tag. Read it on every conversion that has NAI-only tags or a rating tag.

## Step 1: Collect the input

Gather from the user's message:

- **Positive prompt.** One string with `|` between base and character prompts, or labelled sections (`Base Prompt:`, `Character 1:` …). Join labelled sections with `|`, base first.
- **Character positions**, if given (grid cells like `B3`, or words like "left").
- **Undesired Content** (NAI's negative prompt), if given.
- **NAI metadata JSON**, if the user pasted the PNG `Comment` chunk. Save it to a file in the scratch area and use `--metadata`.

Do not ask for missing pieces; convert what is there.

## Step 2: Run the converter

```bash
python3 -I scripts/convert.py --negative '<undesired content>' '<positive prompt>'
python3 -I scripts/convert.py --metadata /path/to/metadata.json
```

Use the script instead of converting by hand. Brace arithmetic (`{{{tag}}}` = 1.158), escaping and negative-weight extraction are easy to get wrong in your head. The script prints JSON:

| Field | Meaning |
| --- | --- |
| `positive_tags` | base + character tags, converted, deduplicated, in source order |
| `characters` | per-character tag lists (including the leading `girl`/`boy`), with `position` when metadata had coordinates |
| `negative_tags` | negative-weight concepts + converted Undesired Content |
| `negative_from_weights` | the subset that came from negative weights |
| `rating` | Anima safety tag mapped from `rating:*`, or null |
| `nai_meta` | NAI-only tags removed from the tag list; handle them in Step 3 |
| `dropped_quality` | NAI quality tags and year tags (`year 2025`) removed; the Anima template replaces them |
| `interactions` | `source#`/`target#`/`mutual#` actions per character; the plain action tag is already in `positive_tags` |
| `text_in_image` | content of `Text:` blocks |
| `conflicts` | concepts one character has and another suppresses with a negative weight; kept positive, removed from the negative |
| `unmapped`, `dropped_zero_weight` | things to mention in the notes |

What the script already did, so you do not redo it: `{}`/`[]`/`n::…::` → `(tag:w)` with two decimals; literal `( )` → `\( \)`; `artist:name` → `@name`; category prefixes such as `count:1girl`, `character:frieren`, `copyright:…` stripped to the bare tag; `blue_eyes` → `blue eyes` (keeps `score_7`, `^_^`); character `girl`/`boy` words left out of `positive_tags` because the base count tag covers them.

If the script cannot run, do the same conversions by hand following `references/nai-syntax.md`.

## Step 3: Write the natural-language part

Write one English paragraph, usually 30–100 words. The tags still carry the details; the paragraph does the jobs tags do badly in SD-WebUI, where every tag applies to the whole image:

1. **Bind attributes to characters.** In a multi-character prompt, say which character has which hair, eyes, clothes and expression ("a blonde girl in a white dress on the left and a black-haired girl in a black dress on the right"). Without this, Anima mixes the characters' attributes. Name each character by their most visible trait, since the prompt has no names.
2. **State positions.** Turn grid cells or `position` into plain words (left, right, foreground, top). Grid: columns A–E run left to right, rows 1–5 top to bottom; C3 is the centre.
3. **Spell out interactions.** `source#hug` on character 1 and `target#hug` on character 2 becomes "the blonde girl hugs the black-haired girl from the side". `mutual#` becomes "each other".
4. **Carry NAI-only tags** from `nai_meta` as phrases, using the table in `references/anima.md` (for example `high complexity` → "richly detailed").
5. **Resolve `conflicts`.** For each one, say plainly in the paragraph which character lacks it ("the brown-haired boy is not wearing glasses"). Name the concept itself rather than a vague stand-in like "a bare face"; this is the one place where negative wording is right. A global negative tag would strip it from the character who should have it.
6. **Render requested text.** For each `text_in_image` entry, write `the words "…"`. Say where they appear only if the prompt implies a place (a sign, a shirt, a title area); otherwise leave placement to the model. If there is no `Text:` block, the paragraph mentions no text, signs or captions.
7. **Tie the scene together** in one sentence: setting, lighting and mood that the tags already name.

Keep the paragraph faithful. Describe only what the NAI prompt contains or directly implies; add no new characters, objects, clothing or style. The conversion should reproduce the user's picture, not a new one. Within that limit, use concrete, positive wording (`image-prompt-builder-nl` style): "an empty street", not "no cars"; no tag syntax or weights inside the paragraph.

Single-character prompts still get a paragraph, usually shorter: it covers jobs 4, 6 and 7.

## Step 4: Assemble

Positive, in this order:

```
masterpiece, very aesthetic, best quality, <rating>, <positive_tags>, <paragraph>, (official art),
```

- Leave out `<rating>` when `rating` is null.
- Add tags from the `nai_meta` table in `references/anima.md` that turn into tags (for example `chibi`) at the end of the tag list.
- If a tag in `positive_tags` duplicates a template tag, keep the template's copy only.

Negative:

```
worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts, sepia, watermark, signature, <negative_tags>
```

Drop any `negative_tags` entry that duplicates the template. Negative-weight concepts go here only; the positive prompt keeps no trace of them.

## Step 5: Reply

Use this shape:

````
**Positive**
```text
<positive prompt>
```

**Negative**
```text
<negative prompt>
```

**Conversion notes**
- <one line per non-trivial change>
````

Notes cover only what the user might want to check: removed quality and NAI-only tags and what replaced them, the rating mapping, negative weights moved to the negative prompt, conflicts you resolved in the paragraph, per-character Undesired Content that became global (SD-WebUI has one negative prompt for the whole image), zero-weight or unmapped tags, and any position you inferred. Skip notes on plain weight conversion. Keep it to six lines or fewer.

Write the notes in the user's language; the prompts stay in English.

## Example

Input:

```
2girls, outdoors, sunset, side-by-side, {{{artist:wlop}}}, -1::hat::, high complexity, very aesthetic, masterpiece, rating:general |
girl, blonde hair, blue eyes, white dress, source#hug |
girl, black hair, red eyes, black dress, target#hug
```

Output:

````
**Positive**
```text
masterpiece, very aesthetic, best quality, safe, 2girls, outdoors, sunset, side-by-side, (@wlop:1.16), blonde hair, blue eyes, white dress, hug, black hair, red eyes, black dress, A blonde girl with blue eyes in a white dress hugs a black-haired, red-eyed girl in a black dress as they stand side by side outdoors, the low sunset light washing over both of them in a richly detailed scene, (official art),
```

**Negative**
```text
worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts, sepia, watermark, signature, hat
```

**Conversion notes**
- `rating:general` → `safe`
- `-1::hat::` moved to the negative prompt
- `high complexity` written as "richly detailed"; `very aesthetic, masterpiece` replaced by the Anima template
````
