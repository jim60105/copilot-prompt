# Anima prompt format (target format)

Anima is run through SD-WebUI / Forge, so emphasis uses AUTOMATIC1111 syntax. It reads Danbooru tags and natural language in the same prompt.

## Rules (from the user)

- **Quality template, positive:** `masterpiece, very aesthetic, best quality, {prompt}, (official art),`
- **Quality template, negative:** `worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts, sepia, watermark, signature`
- **Artist tags:** `@name` (NAI `artist:name` → `@name`).
- **Separators:** tags are separated by `, `. Words inside a multi-word tag are separated by spaces, not underscores (`long hair`, not `long_hair`).
- **Natural language:** may go before or after the tags; this skill puts it after the tags, inside `{prompt}`.
- **Negative weights:** concepts NAI suppresses with a negative weight go into the negative prompt. The positive prompt holds positive concepts only.
- **Tags:** NAI tags are already Danbooru-like. Convert their format only; do not rename, reorder or rewrite them.

## SD-WebUI emphasis syntax

| Syntax | Effect |
| --- | --- |
| `(tag:1.2)` | explicit weight |
| `(tag)` | ×1.1 (avoid; always write explicit weights) |
| `[tag]` | ÷1.1 (avoid) |
| `\(` `\)` | literal parenthesis |

Because `( )` means emphasis here, every literal parenthesis from NAI must be escaped: `fate (series)` → `fate \(series\)`.

## Rating

NAI `rating:*` maps to Anima's safety tags, placed right after the quality tags:

| NAI | Anima |
| --- | --- |
| `rating:general` | `safe` |
| `rating:sensitive` | `sensitive` |
| `rating:questionable` | `nsfw` |
| `rating:explicit` | `explicit` |

This mapping was not part of the user's rules; mention it in the notes so the user can correct it.

## NAI-only tags

These have no Danbooru meaning. Drop the pure quality ones; turn the ones that describe the picture into natural language.

| NAI tag | Do |
| --- | --- |
| `low complexity` | NL: "a simple, sparse composition" |
| `medium complexity` | drop |
| `high complexity` | NL: "richly detailed" |
| `ultra complexity` | NL: "densely packed with intricate detail" |
| `depthness` | NL: strong light-and-shadow depth |
| `attractive male` | NL: describe the man as handsome |
| `has alpha`, `alpha transparency` | NL: semi-transparent elements, if any are in the scene; otherwise drop |
| `meta:novel era` | NL: "early-2000s anime art style" |
| `meta:golden era` | NL: "late-2000s to early-2010s anime art style" |
| `visual novel art` | NL: "visual novel art style" |
| `visual novel bg` | NL: "a visual novel background with no characters" |
| `visual novel cg` | NL: "a visual novel event CG" |
| `visual novel chibi` | tag `chibi` + NL "visual novel style" |
| `visual novel sprite` | NL: "a visual novel character sprite, standing pose" |
| NAI quality presets (`very aesthetic`, `masterpiece`, `amazing quality`, `no text`, `location`, `absurdres`, …) | drop; the Anima template supplies quality |
| Year tags (`year 2025`, `year 2026`, …) | drop; treated as quality tags |
