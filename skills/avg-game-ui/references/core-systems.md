# Core reading systems

Read this when specifying or implementing text display, advance, auto, skip, log, rollback, saves, settings, title menu, gallery or confirmation.

## Contents
- Priority tiers
- Advance: one input, one meaning
- Text reveal
- Auto
- Skip
- Log, jump and rollback
- Saves
- Settings and persistence
- Quick menu and hide
- Title menu, confirmation, toasts
- Gallery, glossary, voice collection
- Behavior tests

## Priority tiers

| Tier | Features |
|---|---|
| **1. Ship-blocking** | Instant text and speed control; auto that respects voice; skip read text with a global read record; log with voice replay; save anywhere with exact restore; hide UI; separate volumes; Continue |
| **2. Expected in a commercial release** | Jump from log or rollback; next-choice skip; autosave at choices; marks on chosen options; box opacity; per-character voice volume; gallery, music room, scene replay |
| **3. Distinctive** | Flowchart; bilingual display or one-key language swap; glossary; favorite voice lines; notes on saves |

Quick save divides players, so it can come after tier 1. If it ships, it must not leave a thumbnail or dialog on screen.

## Advance: one input, one meaning

Resolve every advance input (click, tap, confirm, Space, wheel down) in this order and stop at the first match:

1. Interface hidden: show it.
2. Auto or skip running: stop it.
3. Text still revealing: show the full line.
4. Choice open: do nothing. Only an option can answer.
5. Line complete: go to the next line.

Rules that prevent the usual bugs:

- Act on press, not release, except for touch, where tap must be told apart from swipe.
- Ignore key repeat for advancing. Holding Ctrl is the conventional temporary skip.
- A click on a button never also advances. After a mouse click on a quick-menu button, release its focus, or the next Space press will activate it again.
- Never lock input for an animation. A new input completes the animation.
- Scripted pauses are short, rare and skippable.
- Going back to reading (closing a menu, returning to the window) never counts as an advance.

## Text reveal

Lay out the full line, then reveal it by visible-character count (`maxVisibleCharacters`, `visible_characters`, hidden spans). Appending characters to a string re-wraps lines and costs a rebuild per character.

- Start values: 25–35 characters per second for CJK, 40–60 for Latin. Offer instant.
- Pause after sentence punctuation (about 6 character-times) and commas (about 3). Do not pause at the end of the line.
- Reveal whole grapheme clusters. Keep inline tags, ruby and variables atomic.
- With voice, either finish text quickly at its own speed or match voice length. Do not stretch slow voice over short text.
- Show the click-to-continue mark only when the line is complete. Use a different mark for page end if NVL is used.
- Text sounds: every second or third visible character, no sound for spaces, own channel. Stop when the line is completed early.

## Auto

`wait = max(voice end, base + characters / rate)`

- Start values: base 1.2 s; 9 characters per second for Chinese and 18 for Latin script. Slower for Japanese players reading in a second language, and for foreign-language voice. Expose the delay as a slider.
- Wait for voice by default, then keep the reading time as a floor. Voice end alone cuts off slow readers.
- Count visible characters, not markup.
- Keep auto running through scene changes. Stop at choices, on advance input, when the window loses focus, and when a menu opens. Resume after a menu only if it was running.
- Show that auto is on, in the quick menu and with a small persistent indicator.

## Skip

- Default: read text only. Stop at the first unread line and at choices, and say why.
- **Store read history globally, outside save slots.** In a slot, a new game forgets everything the player has read. This is the most common AVG systems bug.
- Key read history by stable line ID, not by line number or text hash alone. Editing a typo must not mark a line unread. Inserting a line must not shift the rest.
- Mark a line read when its full text has been shown, not when it starts.
- Skip shows a line every 30–80 ms and shortens transitions and waits. Do not start voice, and collapse sound effects.
- Next-choice skip jumps straight to the next unread line or choice. Run all state changes on the way.
- Set variables during skip exactly as in normal play. Test routes both ways.
- Offer "skip unread" and "keep skipping after choices" as settings, both off by default.

## Log, jump and rollback

- Keep at least 200 entries. Open at the newest. Let wheel up, a button and a key open it. Close it with wheel down past the end, back, and Escape.
- Each entry: speaker, full text, replay voice, jump here. Include choices made. Show NVL and ADV entries in order.
- Store line IDs and variables, then render text from the current language and settings. A log of baked strings breaks on language switch.
- Jump needs a state snapshot per entry, or a snapshot every N lines plus deterministic replay. Truncate the log to the target. Drop variables set later.
- Decide what jump does to autosaves and unlocked achievements. Global unlocks stay.
- Rollback (one line back, wheel or button) can share the same snapshots. Offer one of wheel-opens-log and wheel-rolls-back, not both, or make it a setting.
- Block rollback only for a stated reason, such as a puzzle answer, and say so.

## Saves

A slot stores: format version, stable line ID, variables, scene, background, sprites, music with position, log tail, timestamp, play time, chapter title, thumbnail, last line, note.

- Restore to the same line with the same picture, music and variables. Restoring to the scene start is a defect.
- Show the restored line complete, so the player can read on at once.
- Render the thumbnail from the scene without the menu. Offer to hide it, for streamers and spoilers.
- Slot layout: thumbnail, slot number, chapter, date and time, first words of the line. Mark the newest. Label autosaves and quick saves as separate pages.
- Overwrite and delete ask for confirmation. An empty slot saves at once. Loading asks only if progress would be lost.
- Autosave before choices, at chapter starts and on exit. Rotate several.
- Report failure. Full disks, private browsing and cloud conflicts happen. Write to a temporary file and rename, so a crash cannot destroy the old save.
- Version the format from the first public build. Add a migration for each change. For saves whose line was removed, map old IDs to a safe nearby line.
- Block saving only while state is inconsistent (mid-minigame), and show it as disabled with the reason.

## Settings and persistence

Four lifetimes, four stores:

| Store | Contents | Reset by |
|---|---|---|
| Device settings | Volume, resolution, text, input | Reset settings |
| Global progress | Read lines, choices taken, endings, gallery, flowchart | Explicit "erase all progress" |
| Slot | One playthrough | Delete slot |
| Session | Scroll positions, current focus | Closing the game |

The settings list is in [typography-accessibility.md](typography-accessibility.md#settings-players-need).

## Quick menu and hide

- Default set: Log, Auto, Skip, Save, Load, Hide, Settings. Drop the least used first when space is short.
- Use words, or an icon with a word. Icon-only is acceptable only for universal symbols with accessible names.
- Fade it when idle only if any input brings it back and it stays reachable by keyboard and pad. Do not auto-hide on touch.
- Hide removes box, name, choices and menu. Any input restores them and does nothing else.

## Title menu, confirmation, toasts

- Title order when a save exists: Continue (newest save of any kind), New game, Load, Extras, Settings, Quit. Focus Continue. Without saves, disable or omit Continue and focus New game.
- Let players change language, text size and volume before anything plays.
- Confirm only for losses: overwrite, delete, load or quit with unsaved progress, reset. Name the action on the button ("Overwrite", not "OK"). Focus the safe option.
- Toasts report results the player did not directly see (autosaved, item added, glossary entry added). Show 2–4 s, one at a time, away from text. Queue them during menus and key scenes. Anything important also lives in a screen the player can open later.

## Gallery, glossary, voice collection

- Gallery: locked items show a silhouette or lock and a total. Never show a spoiler title. Support zoom and hidden UI, and show variations as one group.
- Scene replay runs in a sandbox: no writes to saves, flags or read history.
- Glossary: mark a term at first appearance only, and open the entry without leaving the line. The main text must still make sense to someone who never opens it.
- Voice collection: save from the log and the current line. Store line ID and character.
- Bilingual display: main language larger, second language under it, both in the log. Reserve the height when it is on.

## Behavior tests

`assets/web-adv-starter/` implements these systems and can serve as the reference behavior. Test each on every engine:

1. First press completes the line, second advances. Box height does not change while typing.
2. Twenty rapid presses into a choice select nothing.
3. New game, skip: read lines pass, the first unread line stops it.
4. Fix a typo and insert a line, reload: read history and saves still work.
5. Save on a mid-scene line, quit the process, load: line, art, music and variables match.
6. Log jump back past a choice clears the variables it set.
7. Auto with a long voice line waits for it. Auto with a short voice line still leaves reading time.
8. Open settings during auto: nothing advances behind it.
9. Switch language mid-line: line, log, save list and menus all change.
10. Fill the storage or remove write permission: the game reports the failure and keeps the old save.
