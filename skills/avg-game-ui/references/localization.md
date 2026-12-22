# Localization

Read this when the game ships in more than one language, uses CJK text, ruby, vertical writing or right-to-left scripts, or when text overflows.

## Contents
- Decide at the start
- Text expansion
- CJK line breaking
- Ruby and vertical text
- Fonts and fallback
- Strings and variables
- Right-to-left
- What to leave untranslated
- Testing

## Decide at the start

Before the first box is drawn, fix: shipped and possible languages, the source language, whether players can switch at any time, whether two languages can show at once, and which names and terms are locked. Retrofitting any of these touches every screen.

## Text expansion

Average length of a European translation compared with the English source (IBM figures, quoted by W3C):

| English characters | Length of translation |
|---|---|
| up to 10 | 200–300% |
| 11–20 | 180–200% |
| 21–30 | 160–180% |
| 31–50 | 140–160% |
| 51–70 | 151–170% |
| over 70 | 130% |

These are totals, not additions. "Save" may become 8–12 characters.

- Buttons: width by content with a minimum, two lines allowed, room for 3× the English label. Never auto-shrink below the platform minimum.
- Paragraphs: 50% spare capacity.
- **Chinese or Japanese source to English**: character count roughly doubles or triples. Width at the same font size grows less, since a Latin letter is about half an em, but a line that filled three rows of CJK will often need four or five in English. Let the English script split into more lines of dialogue, with IDs that support one-to-many.
- German and Finnish compounds do not wrap. Supply soft hyphens or allow hyphenation.
- English to CJK is shorter in characters but needs a larger size and line height.

## CJK line breaking

Text without spaces may break almost anywhere, except:

- **Never at line start**: `、。，．：；！？）」』】》〉…—～・ー々` and small kana `っゃゅょァィゥェォ`.
- **Never at line end**: `（「『【《〈`.
- **Never split**: `……`, `——`, numbers with units, names, Latin words.

Strictness varies. The W3C Chinese requirements list four levels and recommend *basic*; Japanese *strict* also protects small kana and the long-vowel mark. Choose one level per language and use it throughout.

- Resolve a violation by moving the previous character down with the mark, or by letting a full stop hang outside the edge. Do not compress visibly in one line only.
- Chinese ellipsis is six dots, `……`, two characters. The dash is `——`, two characters. Check that the font draws the dash without a gap and centers both.
- Automatic breaking is legal but not always pleasant. Let writers place a manual break or a "keep together" mark for key lines. Avoid leaving one character on the last line.
- Korean breaks at spaces for prose. Set word-based breaking for it.

Run `scripts/text_fit.py` on the string table with the box width in em.

## Ruby and vertical text

- Ruby at 45–50% of body size. Reserve its height on **every** line, with or without ruby, or line spacing jumps from line to line.
- Keep ruby with its base when wrapping. Reveal both together. Exclude it from character counts for timing.
- Offer all, first appearance only, or off, for learners and children.
- Bopomofo sits to the right of the character even in horizontal text, with tone marks. Few engines support it, so prototype early or use a font with built-in Bopomofo.
- Vertical text runs top to bottom, columns right to left. Punctuation, brackets, dashes and long-vowel marks need vertical forms, and short numbers stand upright (tate-chu-yoko).
- Do not stack Latin letters vertically or rotate long passages. Design a horizontal variant for non-CJK languages, or limit vertical text to titles.

## Fonts and fallback

- Assign a font set per language: story, interface, bold, fallback. Set fallback order by language, because a shared CJK fallback shows Japanese forms in Chinese text.
- Collect the characters actually used from the script, UI, names and credits, and subset. Add digits, punctuation, currency and full kana. If players can type (names, notes), keep a full font as dynamic fallback.
- Rebuild subsets in the build pipeline and fail the build on a missing glyph. Empty boxes usually arrive with a late script fix.
- Normalize baseline and scale between story and fallback fonts.
- Check that the license covers subsetting, conversion and each platform.

## Strings and variables

- All text comes from tables with stable IDs. No text in code, prefabs, scenes or images.
- Never join sentence fragments. Use full sentences with named placeholders: `{name} gave you {item}`.
- Support plural and gender rules (ICU MessageFormat or the engine's equivalent). Player-chosen names and pronouns need variants from the first draft.
- Give translators: speaker, listener, scene, screenshot, character limit in em, and voice status.
- Wrap by the engine, not by line breaks inside strings. Manual breaks belong to one language only.
- Format dates, times and numbers by locale.
- Sort names and glossary entries by local rules: stroke or Zhuyin, pinyin, kana.
- Store read history, log and saves by ID, so switching language keeps everything.

## Right-to-left

Mirror layout, progress, sliders, back arrows and the order of the quick menu. Do not mirror media controls, clocks, logos or the art. Mixed names, numbers and punctuation need the full bidirectional algorithm; test sentences that end in a Latin name. Arabic letters join, so letter spacing and per-letter typewriter effects break them: reveal by word.

## What to leave untranslated

Japanese players know SAVE, LOAD, AUTO, SKIP, LOG and CONFIG as interface words, and many games keep them. Chinese players generally expect 存檔、讀檔、自動、快進、紀錄、設定. Follow local commercial games, not a dictionary. Traditional Chinese for Taiwan needs its own vocabulary, not a character conversion from simplified.

Check confirm/cancel button conventions, symbolic colors (red for up on East Asian stock-style charts), honorifics, name order, and age-rating text.

## Testing

1. Pseudo-localize from the first playable: `text_fit.py --pseudo en`, or the engine's own mode.
2. Run the longest real language and the tallest script at 200% text size.
3. Screenshot every screen in every language automatically and compare in a contact sheet.
4. Have native speakers play in context. Reading a table does not reveal who is speaking.
5. Watch for: clipped descenders, a lone punctuation mark, wrong regional glyphs, truncated names, overlapping toasts, unlocalized save dates.
