# Platforms and input

Read this when adapting layouts to phone, handheld, TV or ultrawide, or when mapping mouse, touch, keyboard and gamepad.

## Contents
- Adaptation strategy
- Phone and tablet
- TV and console
- Handheld
- Desktop and ultrawide
- Input map
- Focus navigation
- Prompts and device switching

## Adaptation strategy

Do not shrink the desktop screen as one picture. Scale the art, and re-lay out the interface per component, because a text box, a choice list and a flowchart fail at different widths.

- Separate three spaces: **art** (scales to cover, crops), **reading layer** (scales with text settings), **system controls** (physical size per platform).
- Compose backgrounds and CGs with a central safe region, so 4:3 to 21:9 can crop without losing faces.
- Give each component its own breakpoints. A web AVG that did this used 720 px for the main switch, 920 and 640 px for maps and minigames, and 480 px for system panels. Take the method, not the numbers.
- Test at the smallest size combined with the largest text and the longest language.

## Phone and tablet

- **Orientation.** Portrait suits one-handed reading and chat fiction, with one sprite at a time. Landscape suits staging and CGs, held in two hands. Supporting both means two layouts. Pick one unless the budget covers both.
- **Touch targets.** At least 44×44 pt on iOS and 48×48 dp on Android with 8 dp between; WCAG's 24 px is a legal-style minimum, not a target. Physical guide: 7 mm in the center, 9 mm at edges, 12 mm in corners. Extend the hit area beyond the picture.
- **Reach.** Portrait: frequent actions in the lower half, reachable by either thumb. Landscape: near the left and right lower edges, not bottom center. Offer a mirrored layout when controls sit on one side.
- **Safe areas.** Query the system for notch, rounded corners and the gesture bar. Keep text and controls inside while art runs to the edge. Do not start swipes from the bottom or side edges.
- **No hover, no right click.** Whatever those do on desktop needs a visible button. Long press may only duplicate something visible.
- **Gestures.** Tap advances anywhere outside controls. Swipe up or a button opens the log. Two-finger tap hides UI as an extra. Show the gestures once and list them in help.
- **Interruptions.** Save on background. Calls, lock screen and memory kills are normal. Return to the same line, paused.
- **Text field.** The keyboard covers half of the screen, so move name entry up.
- Allow the device to dim and sleep during manual reading; keep it awake during auto.

The first Ace Attorney phone port stacked two DS screens in portrait: the top half ignored touch and edge buttons floated mid-screen. Port the tasks, not the picture.

## TV and console

- Body text at 26 px minimum at 1080p, and larger for a reading game. View from 3 m away, on a real TV.
- Keep text and controls inside a 5% margin on every side, and follow the platform's own safe-area setting.
- One focus at a time, always visible. No pointer assumptions. Use a virtual cursor only for free investigation.
- Confirm and cancel follow the platform and region convention. Read them from the system or let players swap them.
- Handle controller disconnect, user switching, suspend and resume, and save-in-progress icons. Platform certification checks these, so take the current requirements from the platform holder.
- TV sharpening and overscan destroy one-pixel lines. Use 2 px or more at 1080p.

## Handheld

- Set text size from physical size (see [typography-accessibility.md](typography-accessibility.md#text-size-by-platform)). Offer a separate handheld size, applied automatically on undocking.
- Render UI at native resolution even if the 3D scene scales down.
- Support touch and buttons at once. Raise contrast for outdoor use.

## Desktop and ultrawide

- Window sizes from 1280×720 up, fullscreen, borderless and arbitrary resizing. Remember position.
- On 21:9 keep the text column at the same width, centered on the action. Do not stretch it.
- Mouse wheel, keyboard and pad all work without a setting.
- Steam Deck class devices count as handhelds: check 1280×800 and glyphs.

## Input map

| Action | Mouse | Keyboard | Gamepad | Touch |
|---|---|---|---|---|
| Advance | Left click | Space, Enter | South | Tap |
| Log | Wheel up, button | PageUp or L | North or left shoulder | Swipe up, button |
| Hide UI | Middle click, button | H | Right stick press | Button |
| Menu | Right click, button | Escape | Start | Button |
| Back | Right click | Escape | East | Back gesture |
| Skip, hold | | Ctrl | Right trigger | |
| Auto | Button | A | West | Button |
| Hotspots | Button | Tab outside menus, or a letter | Left trigger | Button |

- These are defaults. Allow remapping, warn about conflicts, and always keep a way to confirm and go back.
- Let players turn single-letter shortcuts off. They collide with speech input and screen readers.
- Holding is optional: every hold has a toggle.
- Everything works with digital input alone: no required analog, drag, double click or simultaneous press.
- System keys (Alt+Enter, Cmd+Q, screenshots, screen-reader keys) stay untouched.

## Focus navigation

- Every screen defines: first focus, movement in four directions, what confirm and back do, and where focus goes on close.
- First focus: the most likely safe action. In destructive confirmation, the safe option.
- Move by geometry: nearest item in the pressed direction, preferring items that overlap on the other axis. Hand-link only where geometry feels wrong.
- Lists wrap at the ends. Grids do not. Shoulder buttons switch tabs or pages.
- Scroll keeps the focused item fully visible with some context around it.
- Restore the last focused item when returning to a screen.
- A modal contains focus, and nothing behind it can be reached.
- Focus and mouse hover share one highlight. The last device used decides which is active, so two items never look selected.
- During reading, nothing is focused. The first direction press moves into choices if open, otherwise into the quick menu; back returns to reading.
- While dragging a slider or rebinding, show how to leave.

## Prompts and device switching

- Switch glyphs on the last device used, with a short delay so a bumped mouse does not flicker them.
- Show PlayStation, Xbox, Nintendo or generic glyphs as detected, with a manual override. Never write "Press A" as baked text; insert a token.
- After remapping, every prompt, tutorial and help page shows the new key.
- Place prompts consistently at the bottom in the same order. Each glyph is also clickable or tappable where a pointer exists.
