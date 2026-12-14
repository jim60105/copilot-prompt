# NovelAI prompt syntax (source format)

Compiled 2026-12-15 from NovelAI documentation (docs.novelai.net) as supplied by the user. Latest model at that date: NovelAI Diffusion V5 Full / V5 Curated (released 2026-08-20). Older V3 / V4 / V4.5 prompts use a subset of this syntax.

## Tags

Comma-separated, Danbooru-like tags. Multi-word tags use spaces. Official ordering advice: count, character name, series name first; the rest is free. Artist tags are written `artist:name`.

```
1girl, solo, character name, series name, artist:name,
appearance, clothing, expression, pose,
composition, background, lighting, art style,
year 2025, high complexity, very aesthetic, masterpiece, rating:general
```

Tags may also carry a category prefix: `count:1girl`, `character:frieren`, `copyright:sousou no frieren`, `general:…`. The prefix is NAI-only; the bare tag is the Danbooru tag.

Parentheses are literal characters in NAI (`fate (series)`), never emphasis.

## Weights

| Syntax | Effect |
| --- | --- |
| `{tag}` | ×1.05 per brace pair, nestable (`{{{tag}}}` ≈ 1.158) |
| `[tag]` | ÷1.05 per bracket pair (`[[tag]]` ≈ 0.907) |
| `1.5::tag::` | explicit weight 1.5 |
| `1.3::rain, night::` | one weight over several tags |
| `-1::hat::` | negative weight: suppress a concept (V4.5+) |

Braces inside an explicit segment multiply with it. An explicit segment with no closing `::` runs to the end of the section.

## V5 NAI-only tags

Not Danbooru tags; the target model has no meaning for them. See `anima.md` for what to do with each.

`low complexity`, `medium complexity`, `high complexity`, `ultra complexity`, `depthness`, `attractive male`, `has alpha`, `alpha transparency`, `meta:novel era`, `meta:golden era`, `visual novel art`, `visual novel bg`, `visual novel cg`, `visual novel chibi`, `visual novel sprite`.

`transparent background` is a real Danbooru tag and stays.

## Multi-character prompts

Base prompt plus up to 22 character prompts. In text form they are separated by `|`:

```
2girls, outdoors, sunset, side-by-side, high complexity, masterpiece |
girl, blonde hair, blue eyes, white dress |
girl, black hair, red eyes, black dress
```

In the web UI they are separate "Character Prompt" boxes, each with optional position (a 5×5 grid, A1–E5, columns A–E left to right, rows 1–5 top to bottom) and its own Undesired Content. Users may paste them labelled (`Base Prompt:`, `Character 1:` …) instead of with `|`.

Interaction prefixes, used inside character prompts:

| Syntax | Meaning |
| --- | --- |
| `source#hug` | this character does the action |
| `target#hug` | this character receives the action |
| `mutual#hug` | both do it to each other |

## Quality tag presets

NAI appends these automatically when "Add Quality Tags" is on, so pasted prompts may or may not contain them.

- V5 Light: `very aesthetic, amazing quality, no text`
- V5 Standard: `very aesthetic, masterpiece, no text`
- V4 / V4.5 commonly: `..., location, very aesthetic, masterpiece, no text`
- V3: `best quality, amazing quality, very aesthetic, absurdres`

## Text in image

V5 renders text given in quotes in the UI, which becomes a `Text:` block at the end of the prompt: `..., Text: OPEN 24 HOURS`. Everything after `Text:` is the text to draw.

## Image metadata

NAI PNGs carry generation parameters in a `Comment` JSON chunk: `prompt`, `uc`, and for V4+ `v4_prompt.caption.base_caption`, `v4_prompt.caption.char_captions[].char_caption` with `centers[{x, y}]` (0–1), and `v4_negative_prompt` of the same shape. `scripts/convert.py --metadata` reads this.
