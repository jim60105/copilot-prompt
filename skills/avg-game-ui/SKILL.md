---
name: avg-game-ui
description: Design, build and review user interfaces for AVG games, meaning visual novels, galgames and otome games, text adventures, mystery and deduction games, point-and-click and other narrative adventures. Covers dialogue boxes (ADV, NVL, bubbles, side feed), choices, backlog, auto and skip, save and load, settings, title menus, flowcharts, evidence and investigation screens, chat-style UI, typography, contrast, accessibility, mobile, console and gamepad layouts, motion, sound, CJK localization, and implementation in Ren'Py, Unity (Naninovel, TextMeshPro), Godot (Dialogic) and web. Use when asked to design, prototype, implement, restyle, critique or QA the UI or UX of a story-driven game, to write its UI spec, or to fix unreadable text, broken read-skip, save or line-break problems. Also triggers on AVG, 視覺小說, 文字冒險, 對話框, 立繪, 選項, 快進, 存讀檔, 推理遊戲介面, ノベルゲーム.
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
---

# AVG game UI

An AVG interface is a reading surface used thousands of times per playthrough. Make reading effortless and progress safe first. Then give the interface a character of its own.

## Principles

Settle conflicts in this order:

1. **Nothing lost.** Progress, read history and the last line are always recoverable.
2. **Readable** on the worst background, the smallest supported screen and the longest language.
3. **Predictable.** The same input means the same thing. Positions hold still.
4. **Quiet while reading, loud at the peaks.** Spend style on the title, chapter cards and decisions.
5. **In the player's hands.** Speed, size, opacity, sound and motion are settings.

## Workflow

Do the steps the request needs. A question or a single-screen fix does not need the full process.

1. **Context.** Find genre, platforms, inputs, languages, engine and existing files. Read the project's script and current UI before asking. Ask only for what changes the design (usually platform, languages, engine). State other assumptions and go on.
2. **Reading format.** Count dialogue share, narration length, sprites per scene and CG budget from the script. Choose ADV, NVL, hybrid, feed, bubble or phone frame. Default to ADV.
3. **Systems.** List tier 1 features, then those the subgenre needs. Agree on what is out of scope.
4. **Gray box** with real script lines at real pixel size. Check column, size, box height and faces.
5. **Reading core in the engine**, before final art: reveal, advance, auto, skip, log, save, settings. Start from the matching asset below.
6. **Direction.** Write what the interface *is* in the story's world, pick one signature element, set tokens and states. Compare three looks when the direction is open.
7. **Screens, motion, sound, languages, input** on every target.
8. **Verify** by running it. Take screenshots, measure contrast and text fit, and run the behavior tests. Report what was not tested.

## Values to start from

For 1920×1080. References explain the basis and the exceptions.

| Item | Value |
|---|---|
| Text column | Centered, 60% width; 25–30 CJK or 50–75 Latin characters |
| Body text | 36–42 px, line height 1.5–1.6, 3 lines |
| Smallest text on screen | PC 18 px, TV 26 px, phone 18 px per 100 DPI (body height, not font-size field) |
| Contrast | 4.5:1 on the worst background; 7:1 in high contrast mode |
| Black scrim under white text, any background | Opacity 0.54 or more where the engine blends in sRGB, **0.82 in Unity linear** |
| Text speed | 25–35 CJK or 40–60 Latin characters per second; instant available |
| Auto | max(voice end, 1.2 s + characters ÷ 9 CJK or 18 Latin) |
| Choices | 2–4, ignore input for the first 300 ms |
| Touch target | 44 pt iOS, 48 dp Android |
| Motion | Press 80–150 ms, panels 200–300 ms, always interruptible |
| Text expansion | Labels up to 3× the English length in total, paragraphs 1.5× |

## Rules that are expensive to break

- Read history is global, keyed by stable line ID, never stored in a save slot. Skip stops at unread text by default.
- Advance resolves in order: show UI, stop auto or skip, complete the line, then next line. It never picks a choice.
- Lay out the full line before revealing it.
- Loading restores the exact line, picture, music and variables.
- Save, load, settings and log open at any reading moment, including during voice.
- Color is never the only cue for speaker, read state, focus or danger.
- Every function has a visible, labeled control. Hover, right click and shortcuts only duplicate it.
- Diegetic UI is for mood and props. Saves, settings and route-deciding prompts keep a plain, explicit signal.
- Text sounds have their own audio channel.
- No text in images or code.

## References

Read only what the task needs.

| Task | Read |
|---|---|
| Choose or lay out the dialogue format, names, choices, layers, diegetic elements | [layout-dialogue.md](references/layout-dialogue.md) |
| Sizes, fonts, colors, contrast, settings, accessibility | [typography-accessibility.md](references/typography-accessibility.md) |
| Advance, reveal, auto, skip, log, rollback, saves, menus | [core-systems.md](references/core-systems.md) |
| Flowchart, evidence, deduction, point-and-click, timed talk, chat fiction | [subgenre-systems.md](references/subgenre-systems.md) |
| Phone, TV, handheld, ultrawide, input map, focus | [platform-input.md](references/platform-input.md) |
| Art direction, tokens, states, nine-slice, motion, sound | [visual-motion-audio.md](references/visual-motion-audio.md) |
| Languages, line breaking, ruby, vertical text, fonts, right-to-left | [localization.md](references/localization.md) |
| Implementation | [engine-renpy.md](references/engine-renpy.md), [engine-unity.md](references/engine-unity.md), [engine-godot.md](references/engine-godot.md), [engine-web.md](references/engine-web.md) |
| Planning, handoff, playtest, audit report, release checklist | [process-qa.md](references/process-qa.md) |
| Citing research, defending a claim, judging evidence | [evidence.md](references/evidence.md) |

Common combinations: *new game* → layout, core systems, typography, engine. *Review* → process-qa, typography, core systems. *Port* → platform-input, typography, engine.

## Assets and scripts

Copy assets into the project and adapt them. Do not edit them in the skill.

- `assets/web-adv-starter/`: complete playable ADV in plain HTML, CSS and JS. Use it for web games, for clickable prototypes of any game, and as the reference behavior when building in another engine.
- `assets/renpy/adv_ui.rpy`: replacement screens for a stock Ren'Py 8 project.
- `assets/godot/adv_box.gd`: reading core for Godot 4.
- `assets/ui-spec-template.md`: specification to fill in for handoff.

```bash
# Worst contrast over real art; region is x,y,w,h of the text area. No images = any background.
python3 scripts/contrast_check.py bg/*.png --region 0.2,0.72,0.6,0.22 --alpha 0.72 [--blend linear]

# Overflow per language in a CSV string table; width in em, i.e. CJK characters per line
python3 scripts/text_fit.py strings.csv --width 28 --lines 3 [--pseudo en] [--font zh-TW=font.otf]
```

Reading images and `--font` need Pillow.

## Choosing an engine

Keep the project's engine. For a new project: **Ren'Py** for story-first games with light extra systems, since tier 1 is built in. **Unity with Naninovel** for commercial multi-platform games with Live2D, 3D or gameplay. **Godot with Dialogic** for open-source, small teams and mixed gameplay. **Web** for instant play, prototypes and unusual layouts. Compare the cost of building tier 1 features yourself before choosing a custom stack.

## Output

- **Design proposal**: format and reason, annotated layout with numbers, systems with tiers, direction, tokens, open questions. Use the spec template when others will build from it.
- **Implementation**: working code in the project, plus which behavior tests ran and which did not.
- **Review**: findings by severity with evidence, effect, fix and check, in the format in process-qa.md. From a screenshot alone, list timing, focus, saves and settings as untested.

Label the basis of any number that steers a decision: standard, study, practice or start value. Do not present start values as requirements. Check the live guideline before quoting platform or certification requirements.
