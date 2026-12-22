# Web

Read this when building for the browser, a WebView or a desktop shell (Electron, Tauri), with TyranoScript, or with a framework plus Ink or PixiJS.

## Contents
- Start from the asset
- Structure
- Text
- Dialogs and focus
- Scaling and touch
- Motion and performance
- Saves, audio, lifecycle
- TyranoScript

## Start from the asset

`assets/web-adv-starter/` runs by opening `index.html`, with no build step or dependencies. It covers reveal, advance, auto, read-only skip, log with jump, saves with metadata and failure handling, settings, two languages, keyboard, gamepad, portrait layout and high contrast. Copy the folder, replace `story.js`, then restyle `adv.css`. Missing by design: images, voice, music, gallery. Porting to a framework: keep the state functions, rebuild the rendering.

## Structure

- Text and controls in the DOM. Canvas or WebGL (PixiJS) only for art. DOM text gives selection, translation, input methods, screen readers and sharp rendering.
- Four layers: art, reading, screens, top layer. Dialogs and popovers live in the browser's top layer, above every `z-index`.
- One state object decides what is visible. Components do not check each other.
- Ink gives story logic through `inkjs`. Save `story.state.ToJson()` with your own scene state. Add stable line tags for read history.

## Text

```css
.line {
  font-size: calc(max(18px, 3.7 * var(--u)) * var(--text-scale));
  line-height: 1.6;
  max-inline-size: 30em;      /* CJK; use about 65ch for Latin */
  line-break: strict;
  overflow-wrap: anywhere;
}
:lang(ko) .line { word-break: keep-all; }
```

- Set `lang` on `<html>` and on foreign passages. It selects regional glyphs, line breaking and the reading voice. Use `zh-Hant-TW`, not `zh`.
- Reveal by splitting into a visible and a hidden span of the same laid-out text. Split with `Intl.Segmenter`, not `split('')`.
- `<ruby>` with a reserved line height. `writing-mode: vertical-rl` with `text-orientation: mixed` and `text-combine-upright: all` for short numbers.
- Subset fonts to WOFF2 with `unicode-range`. Preload the story font, and wait for `document.fonts.ready` before the first line. Use `font-display: swap` for the interface.
- One visually hidden `aria-live="polite"` element receives each complete line. The typing element is not live.

## Dialogs and focus

Use `<dialog>` and `showModal()`. The browser makes the page behind inert, contains focus, handles Escape and returns focus on close. Do not add `role`, `aria-modal`, a focus-trap script or `inert` toggles to it. Hiding a panel with `pointer-events: none` still leaves it reachable by Tab; use `hidden`, or `inert` for a non-dialog overlay.

- Put `autofocus` on the safe button in destructive confirmation.
- Read `returnValue` on `close`, then reset it, since Escape can leave the old value.
- When a dialog's content scrolls, browsers may focus the scroller. Move focus to the first control.
- Arrow keys: move by geometry among visible controls, leaving sliders and selects their own arrows.
- `:focus-visible` with a two-tone outline that shows on any art.
- Toasts: `popover="manual"`, never while a modal is open.

## Scaling and touch

- Stage: `min(100vw, 100dvh * 16 / 9)`. Use `dvh`, since mobile toolbars change `vh`.
- `viewport-fit=cover` plus `env(safe-area-inset-*)` padding on the reading layer.
- `@media (pointer: coarse)` raises targets to 44–48 px. `@media (orientation: portrait)` switches layout.
- Never disable zoom. Add `touch-action: manipulation` to stop double-tap zoom on controls.
- Container queries for the box, choices and slots.

## Motion and performance

- Animate `transform` and `opacity` only. Animating `top`, `width` or `margin` forces layout each frame.
- `will-change` only just before an animation. Permanent use on many layers exhausts phone GPU memory.
- Decode CGs ahead with `img.decode()`. Keep two or three scenes in memory and drop the rest: a WebView is killed without warning.
- Wrap optional motion in `prefers-reduced-motion: no-preference` and honor the in-game setting too.
- Virtualize long logs or use `content-visibility: auto`.

## Saves, audio, lifecycle

- `localStorage` is enough for small text saves. Use IndexedDB for thumbnails. Both can throw or be cleared: catch errors, tell the player, offer export and import to a file, and call `navigator.storage.persist()`.
- Itch and portals run games in an iframe, where third-party storage may be partitioned or blocked. Test there.
- Audio starts only after a user gesture. The title screen's first press is the place to unlock it.
- Pause auto and audio on `visibilitychange`. Save on hidden, because `beforeunload` is unreliable on phones.
- Do not capture browser shortcuts. Ask before leaving only if progress is unsaved.

## TyranoScript

- HTML layers underneath, so the CSS advice applies. Customize the message window with `[position]`, and system screens through the theme HTML files.
- Check read-only skip, log voice replay and text scaling in the version used, and add plugins where missing.
- The visual builder gets hard to maintain in long scripts. Move to script files early.
