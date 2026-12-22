# Godot 4

Read this when building in Godot, with or without Dialogic 2. The asset was run on Godot 4.8.

## Contents
- Start from the asset
- Dialogic 2
- Scene structure
- Text
- Theme and frames
- Focus and input
- Localization
- Save

## Start from the asset

`assets/godot/adv_box.gd` is a tested reading core: typewriter with punctuation pauses, two-step advance, auto that waits for voice, read-only skip. Assign its exported nodes, call `show_line()`, listen to `line_finished`. Save its `seen` dictionary to a global file.

## Dialogic 2

- A **style** is one base layout plus layers (text box, choices, glossary, portraits). Swap layers in the style editor before writing code.
- To go further use Make Custom, which copies the scene. Then **make sub-resources unique**. Fonts, StyleBoxes and scripts that still point into `addons/dialogic` are overwritten on update.
- Exported variables of a custom layer appear as settings in the editor. Apply them in `_apply_export_overrides()`.
- A custom root extends `DialogicLayoutBase` or `DialogicLayoutLayer`.
- Switch style by event, by `Dialogic.Styles.load_style()`, or per character.
- Check each tier 1 behavior in [core-systems.md](core-systems.md#behavior-tests) against the installed version. Dialogic 2 changes between releases.

## Scene structure

```
Game (Node)
├─ World            backgrounds, sprites, CG
├─ Reading (CanvasLayer 10)
│  └─ SafeArea (MarginContainer)
│     ├─ AdvBox
│     └─ Choices
├─ Screens (CanvasLayer 20)     log, save, settings, evidence
├─ Modal (CanvasLayer 30)
└─ Toast (CanvasLayer 40)
```

- Project settings: stretch mode `canvas_items`, aspect `expand`, base 1920×1080. Pixel art: `viewport` with integer scale.
- Safe area: convert `DisplayServer.get_display_safe_area()` to canvas units and set margins on resize.
- Set `mouse_filter` to Ignore on decoration, or it swallows clicks meant for the advance area.
- Pause reading with `set_running(false)` or a process mode, not by hiding nodes.

## Text

- `RichTextLabel` with `bbcode_enabled`. Set the full text and animate `visible_characters`. `get_parsed_text()` gives the text without tags.
- With `fit_content` and autowrap, set a width limit, or height is computed wrongly.
- Set `visible_characters_behavior` to `VC_CHARS_AFTER_SHAPING`. The default trims before shaping, so the text re-wraps while typing and words jump to the next line.
- Custom `RichTextEffect` for shake or wave. Skip it when reduced motion is on.

**Export trap.** CJK, Thai and similar line breaking uses ICU data that is present in the editor but **not exported by default**. Enable *Project Settings > Internationalization > Locale > Include Text Server Data* (about 4 MB), then test an exported build.

## Theme and frames

- One Theme resource. Type variations for `NameLabel`, `ChoiceButton`, `QuickButton`. Avoid per-node overrides.
- `StyleBoxTexture` for sliced frames with texture margins, content margins and tile or stretch per axis. `StyleBoxFlat` for plain panels.
- Buttons have a separate `focus` StyleBox, drawn over the others. Make it a visible outline.
- Pixel art: texture filter Nearest, whole-number scale and margins, or edges blur.
- Text scaling: change font sizes in the Theme at runtime. Do not scale the root, which also enlarges the art.
- High contrast: swap to a second Theme.

## Focus and input

- `grab_focus()` on open. Store and restore the owner on close (`get_viewport().gui_get_focus_owner()`).
- Set `focus_neighbor_*` only where automatic direction search fails.
- For a modal, disable focus behind it with `focus_behavior_recursive`, and block the pointer with a full-rect Control.
- Read advance in `_unhandled_input`, so buttons get events first.
- Set `accessibility_name` and `accessibility_description` on icon buttons and sliders, and `accessibility_live` on the node holding the finished line. Test with a real screen reader on each target.

## Localization

- CSV or PO with keys. `tr("key")`, `tr_n()` for plurals, and `NOTIFICATION_TRANSLATION_CHANGED` to rebuild formatted text.
- Built-in pseudolocalization in Project Settings.
- Layout mirrors automatically for right-to-left locales. Sprites do not.
- Per-language fonts through font fallbacks and resource remaps.

## Save

Write JSON, or `store_var` without objects, to `user://`. Write to a temporary file, then rename. Do not load saves as `.tres` resources: a resource file can carry scripts, so a shared save could run code.
