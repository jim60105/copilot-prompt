# Subgenre systems

Read the section that matches the game: branching, mystery, point-and-click, real-time dialogue, or chat fiction.

## Contents
- Flowchart
- Evidence and court records
- Deduction boards
- Investigation scenes and point-and-click
- Real-time dialogue
- Kinetic text and debate
- Phone, chat and desktop fiction
- Maps, schedules, relationships and minigames

## Flowchart

Add one when players must revisit branches to finish the story, or when there are more than about five endings. Below that, next-choice skip and chosen marks are enough.

- Nodes are scenes or decisions, not lines. Group by chapter. Aim for 5–15 visible nodes per view.
- States, each with shape or icon plus color: current, visited, reachable but unvisited, locked, ending. Draw the path taken with a heavier line.
- Hide titles of unvisited nodes and show only that something exists. Decide whether even the count is a spoiler.
- For locks, show the lock and, once the player has the clue, where the key is.
- Selecting a visited node previews the scene, then offers to start there. State which variables will apply: those of the last visit, or a chosen route.
- Jumping starts a new timeline. Keep the old one in an autosave.
- Navigation: center on the current node, pan and zoom by pointer, move node to node along edges with a D-pad, provide "go to current" and a list view.
- Show completion per chapter for collectors.

## Evidence and court records

- Open with one button from dialogue, testimony and questioning, and keep the line that prompted it visible or recallable.
- Show a grid of up to about 8 thumbnails with the selected item's name, picture and description on the same screen. Paging one item at a time is the known mistake.
- Separate people from objects. Order by acquisition, with new and updated marks.
- When the game asks for evidence, the confirm button reads "Present", and browsing cannot present by accident.
- Update descriptions when facts change. Mark what changed.
- Zoom and rotate for objects that hold a clue. Offer any text found on them as plain text.
- On a wrong answer, explain in fiction what does not fit. If there is a penalty, show it before the player commits.

The Ace Attorney line shows the direction of travel: from paging on GBA, to eight items plus detail on the DS second screen, to destination previews and a check mark on examined points.

## Deduction boards

- Build statements from slots filled with words the player has collected (Golden Idol) or from cross-linked records (Obra Dinn). Collection must be lossless: found words stay available.
- Give coarse feedback that blocks brute force. Obra Dinn confirms fates in groups of three; Golden Idol reports when only a few slots are wrong.
- Link every clue to its source scene for replay.
- Keep the board state exactly as left. Allow undo and clear per section.
- Support drag, and also select-then-place, which serves pads, keyboards and players who cannot drag.
- Offer a hint ladder: where to look, what to compare, the answer. Record hints without shaming.

## Investigation scenes and point-and-click

Interaction model, simplest first:

| Model | Use |
|---|---|
| One action: select examines or uses by context | Story-first games, touch |
| Two actions: interact and examine, plus inventory drag | Classic adventure |
| Verb coin on the object | When the choice of verb is part of the puzzle |
| Verb panel | Period homage only |

The history runs from 15 SCUMM verbs in Maniac Mansion to 9 and then to coins and context actions. Add a verb only if it produces different results often.

- Hotspot highlight: one button outlines every active hotspot for about 2 s. This removes pixel hunting. On touch give it a visible button.
- Cursor or prompt states: nothing, examine, talk, exit, **already examined**. Persist the examined check mark, and clear it when something new appears there.
- Hit areas exceed the art: at least 48 dp on touch, and never overlapping.
- Pads: move between hotspots in spatial order, or a free cursor that slows and snaps near targets. Provide a list of points for screen readers and pad players.
- Exits show the destination, with a thumbnail if the map is confusing.
- Say when an area is finished, and block progress with a hint, not with silence.
- Inventory: always reachable, combining explained, no dead items kept without reason. "That doesn't work" lines need variety or should be fast to skip.
- Fast travel for repeated trips.

## Real-time dialogue

Interruptible talk (Oxenfree) turns timing into expression. It also punishes slow readers, players reading a second language, and anyone using a screen reader.

- Prefer full voice when lines vanish on their own. Without it, leave lines until the next one or an input.
- Hold unvoiced lines at least as long as the auto formula in [core-systems.md](core-systems.md#auto). Keep two or three lines on screen (Heaven's Vault) and fade them gently.
- Choice timers: at least the time to read every option plus 3 s. Show time as a shrinking bar and not only by color. Make silence a real answer.
- Settings: more time (×2, ×5), no limit, pause while options are open. State it at first use.
- Pause timers for menus, screen-reader speech, controller disconnect and lost window focus.
- Stop important lines from overlapping movement prompts. Everything goes to the log, including interrupted text.

## Kinetic text and debate

When text itself is the arena (Danganronpa's Nonstop Debate):

- The script must be cut for it. Each loop needs a contradiction a player can see at that speed. The interface cannot rescue a slow argument.
- Mark weak points by shape and motion as well as color.
- Provide slower speed, aim assist and a transcript view. Let the loop repeat with no penalty for listening.
- Keep one readable static line at the bottom.

## Phone, chat and desktop fiction

- Reuse familiar messaging layout: self on the right, others left, sender names in groups, time stamps, read marks.
- Show typing dots for 0.4–1.2 s at most, and let a tap complete the message. Keep the whole conversation scrollable.
- Unread badges are a promise: every badge leads to new content and then clears.
- Replies the player can pick are visible as replies. If silence is an option, show how to be silent.
- Give the missable a signal outside the device: sound, badge on the normal HUD, log entry.
- System menus (save, settings) stay separate from the fictional operating system, or are at least reachable by the normal button.
- Bubbles hold 12–18 CJK characters per line on a phone-shaped frame. The frame may be small, but the text still follows platform minimums.

## Maps, schedules, relationships and minigames

- Map: names on places, who or what is there if known, a mark for new events, time cost before commitment.
- Calendar or stats: show the effect of an action before confirming. Show change (+2) as text beside the bar.
- Relationship meters: choose between open numbers, vague states, or none, and be consistent. If hidden, reflect them in dialogue.
- Skill checks: show chance and modifiers before the roll and the result in the feed. Say whether a failed check can be retried.
- Minigames: explain on one screen, allow practice, retry, easier mode, and skip after a failure or two. The story must not be locked behind reflexes in a reading game.
