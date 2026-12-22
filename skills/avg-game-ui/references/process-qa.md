# Process, review and release

Read this when planning UI work, running a playtest, auditing an existing game, or preparing a release.

## Contents
- Production stages
- Handoff
- Stress tests
- Playtest
- Audit method and report format
- Release checklist

## Production stages

| Stage | Do | Leave with |
|---|---|---|
| 1. Verbs and states | List what players do in each scene. Rank information per screen. Fill the state matrix | Screen list, state matrix, priorities |
| 2. Gray box | Paper or gray layout with **real script**, at real pixel sizes, on the smallest device | Format chosen, column and size fixed |
| 3. Reading core in engine | Text, advance, auto, skip, log, save, settings, no art | Behavior tests pass |
| 4. Direction | Three looks on the same gray box, read ten lines in each | Tokens, one finished scene |
| 5. Production | All screens, all states, motion and sound specs | Assets and specifications |
| 6. Hardening | Languages, devices, accessibility, old saves | Release checklist passes |

Build stage 3 before stage 4. Paper prototypes cost little and expose most flow problems, and testers judge structure even without finished art.

A slice that proves the interface: title, prologue, one choice with branches, log, save, load, settings, one full CG, one subgenre screen.

**State matrix**, one row per component: default, hover, focus, pressed, selected, disabled, read, new, locked, loading, empty, error, longest text, 200% text. Blank cells are future bugs.

## Handoff

Fill `assets/ui-spec-template.md`. For each component include: size and anchors, text area and maximum em × lines, tokens, slice margins, states, focus neighbors, input, motion numbers with interruption behavior, sound event, string IDs, accessible name, platform differences.

## Stress tests

- Contrast on the brightest, busiest and darkest backgrounds (`scripts/contrast_check.py`).
- Longest line, longest name, longest label in each language, plus pseudo-localization (`scripts/text_fit.py`).
- 200% text in the longest language on the smallest screen.
- Mash advance through transitions, choices, menus and loading.
- Pad only, keyboard only, touch only, and switching device mid-scene.
- Sound off. Grayscale. Color-vision simulation. Reduced motion.
- Save at every choice, quit, load. Load saves from the previous build.
- Suspend, unplug the controller, rotate, resize, lose focus during auto.
- Two hours of continuous reading by someone outside the team.

## Playtest

Run 3–5 people per round and repeat after fixes. Mix habitual VN readers with newcomers, and vary devices. Recruit players with disabilities as their own rounds.

Tasks, without explaining the interface:
1. Start and read to the first choice.
2. "Someone talked to you. Go back and check what they said."
3. "Stop here for today, and come back tomorrow."
4. "You have read this part. Get to the new part."
5. "Make the text easier to read."
6. "See what would have happened with the other choice."

Watch first action, wrong turns, unintended advances and squinting. Afterward ask what they remember of two plot facts: an interface that costs attention shows up as lost story. Record what happened separately from what people say they like. SUS, NASA-TLX or an immersion questionnaire helps compare two versions, given enough participants. With five people, report observations and not averages.

## Audit method and report format

1. State platform, input, distance, build, language and what was not examined. A screenshot cannot show timing, focus or saves; list those as untested.
2. Measure: body height, line length, line height, worst contrast, target size.
3. Walk the six tasks above and the behavior tests.
4. Rate severity.

| Severity | Meaning |
|---|---|
| Blocker | Loses progress, cannot continue, or excludes a group of players |
| Major | Repeated on every line, or hides a core function |
| Minor | Occasional friction |
| Polish | Taste, consistency |

Weigh by frequency: a small annoyance in the advance loop outranks an ugly gallery.

```markdown
### [Severity] Finding in one sentence
- Where: screen, state, platform
- Evidence: measurement, observation, or guideline (label it)
- Effect: what the player experiences
- Fix: specific value or behavior
- Check: how to confirm it is fixed
```

End with the three changes to make first, and with what already works and should stay.

## Release checklist

**Reading**
- [ ] Worst-case contrast at 4.5:1 or better; opacity setting; high contrast at 7:1
- [ ] 25–30 CJK or 50–75 Latin characters per line, line height 1.5, no long italics
- [ ] Smallest text meets the platform minimum on the real device
- [ ] Speaker clear without color, and with the name covered

**Systems**
- [ ] Instant text, two-step advance, no accidental choices
- [ ] Skip stops at unread text; read history survives a new game and a patch
- [ ] Auto waits for voice and for reading time
- [ ] Log with voice replay, opens at the newest line
- [ ] Save, load and settings open at any reading moment
- [ ] Slots show picture, time and chapter; load returns to the same line, art, music and variables
- [ ] Old saves load; storage failure is reported

**Access and input**
- [ ] Text size, font, motion, volumes and screen-reader entry visible in the main settings, before the prologue
- [ ] Title to ending to quit using only keyboard, only pad, only touch
- [ ] Focus always visible, contained in dialogs, restored on close
- [ ] No hover or right-click-only function; targets 44 pt / 48 dp; safe areas respected
- [ ] Timed text and choices can be extended or turned off
- [ ] No flashing above three per second

**Motion, sound, language**
- [ ] Frequent motion under 300 ms and interruptible
- [ ] Text sounds on their own channel
- [ ] No text in images or code; no missing glyphs in any language
- [ ] Labels survive 3× length, paragraphs 1.5×; line-break rules hold in the exported build
- [ ] Prompts match the active device and remapped keys
