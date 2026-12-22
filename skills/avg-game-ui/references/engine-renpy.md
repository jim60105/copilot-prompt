# Ren'Py

Read this when building the interface in Ren'Py. Facts checked against Ren'Py 8.6.2. Look up the current docs at https://www.renpy.org/doc/html/ when the project uses another version.

## Contents
- What you already have
- Start from the asset
- Where to customize
- Text and CJK
- Save data
- Screens: rules that prevent bugs
- Touch and small screens
- Performance
- Testing

## What you already have

Rollback, read-only skip with global history, auto, history, saves with thumbnails, preferences, self-voicing, translation, keyboard and gamepad focus. Do not rewrite these. Restyle them and fill the gaps:

| Gap in the stock GUI | Fill |
|---|---|
| History has no voice replay or jump | `h.voice.filename`, `RollbackToIdentifier(h.rollback_identifier)` |
| Chosen options are not marked | `i.chosen` in `screen choice` |
| Accessibility menu hides behind Shift+A | `Preference("accessibility menu")` button in settings |
| No box opacity control | `persistent` value and `FieldValue` |
| Quick menu labels are small | Raise `gui.quick_button_text_size` and padding |
| Saves show only date | Set `save_name` at each scene start |

## Start from the asset

`assets/renpy/adv_ui.rpy` contains replacement `say`, `choice`, `quick_menu` and `history` screens and a `reading_preferences` block. Follow the installation notes in its header.

**Init order trap.** `gui.rpy` runs at init offset -2 and styles in `screens.rpy` read `gui.*` at -1. Redefining a `gui` value in another file at init 0 has no effect on those styles and gives no error. Edit values where they are defined.

## Where to customize

1. `gui.rpy`: sizes, colors, positions, fonts, borders.
2. Images in `game/gui/`: `textbox.png`, `namebox.png`, `button/`, `overlay/`, `phone/`. Frames stretch with `Frame("x.png", Borders(l, t, r, b), tile=False)`.
3. `screens.rpy`: structure.

Projects created at 1920×1080 or 4K keep large assets sharp. Changing resolution later means redoing `gui.rpy`.

Different characters can use other formats: `Character(kind=nvl)`, `Character(kind=bubble, image="eileen")`, `Character(screen="phone_say")`. A custom say screen needs a text with `id "what"`.

## Text and CJK

```renpy
define gui.text_font = "fonts/NotoSerifTC-Medium.otf"
define gui.language = "japanese-strict"    # Japanese only; Chinese keeps "unicode"

translate english python:
    gui.text_font = "fonts/Lora-Medium.ttf"

style say_dialogue:
    line_leading 6
    line_spacing 10

style ruby_style is default:
    size 16
    yoffset -34

style say_dialogue:
    ruby_line_leading 14
    ruby_style style.ruby_style
```

- Ruby: `【東|とう】` or `{rb}東{/rb}{rt}とう{/rt}`.
- `FontGroup()` mixes fonts by Unicode range.
- The default font has no CJK glyphs. `DejaVuSans.ttf` has symbols such as ✓ but no CJK, so set fonts separately for a mark and its translated word.
- `min_width` holds a text column open. `xsize` on `text` does not pad short text.
- `{w}` and `{nw}` control waits. `{fast}` completes text up to that point.
- `preferences.afm_time` is seconds per 250 characters; the stock 15 is about 17 characters per second, too fast for CJK. The slider's maximum is 30 unless a range is passed.

Accessibility keys: `V` self-voicing, `Shift+V` screen reader mode, `Shift+C` clipboard, `Shift+Alt+V` debug overlay, `Shift+A` menu. Give every image button `alt`. Use the `alt` character for descriptions of silent action and `{alt}...{/alt}` or `{noalt}...{/noalt}` inside lines.

## Save data

- `default x = 0` for game variables, `default persistent.x = 0` for global ones, `define` for constants. A variable made in `init python` and never changed is not saved.
- `config.save_json_callbacks` adds chapter, route or note fields, read back with `FileJson(slot, "chapter")`.
- `renpy.retain_after_load()` for screens that change data while waiting.
- Autosave on choice is on by default (`config.autosave_on_choice`).
- Saves survive script edits better when labels stay. Never rename a label in a patch without an alias. Use `label after_load` to migrate.
- Skip and old saves find a line by its internal statement name. Ren'Py keeps names stable across edits by comparing with the existing `.rpyc` files. **Keep the `.rpyc` files from the last public build** in the project. Deleting them and recompiling renames statements, which resets read history and can break saves. Test every update with an old save and old persistent data.

## Screens: rules that prevent bugs

- **No side effects while a screen runs.** Ren'Py predicts screens ahead of time and re-runs them often. Change data only in actions, or in `on "show"`.
- `Show()` for overlays, `call screen` for one that returns a value, `tag menu` for mutually exclusive menus.
- `modal True` on confirmations, plus a `key "game_menu"` action for back.
- `zorder` for order inside a layer. Keep a list in one file.
- `use` for shared headers and tabs. Pass data as parameters.
- `default` inside a screen for local state, with `SetScreenVariable`.
- Set `default_focus` on the first control for keyboard and pad.
- Use `viewport` or `vpgrid` with `mousewheel True`, `draggable True` and `pagekeys True`.

## Touch and small screens

`renpy.variant("small")` is a phone, `"medium"` a tablet, `"touch"` any touch device. Define `screen quick_menu(): variant "touch"` with fewer, larger buttons, and use `@gui.variant` functions for sizes. Emulate with the `RENPY_VARIANT="small touch android mobile"` environment variable. Move the row off the bottom edge to clear the gesture bar.

## Performance

- `config.image_cache_size_mb` (default 300) and `config.predict_statements` (32) trade memory for smoothness. Raise with care on phones.
- Leave `config.optimize_texture_bounds` on. Use sprites trimmed to their content through `layeredimage`.
- Since 8.6.0, prediction runs asynchronously and texture uploads are spread over frames. Upgrade before tuning by hand, and read the changelog.
- `renpy.start_predict()` before a heavy scene, `renpy.stop_predict()` after.
- Mark very large screens `predict False`.

## Testing

- `renpy.sh PROJECT lint` finds missing images, labels and translation errors. It does not run screens. A screen can lint clean and crash on open.
- `renpy.sh PROJECT test NAME` runs `testcase` scripts that click by label, advance until a screen appears, and take screenshots with `renpy.screenshot(path)`. On a headless Linux machine set `SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy`.
- Developer menu Shift+D, style inspector Shift+I, reload Shift+R.
- Cover each screen in one testcase per language.
