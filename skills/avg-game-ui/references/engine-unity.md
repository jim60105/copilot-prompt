# Unity

Read this when building in Unity with uGUI, UI Toolkit, Naninovel or Utage. The C# below follows documented TextMeshPro behavior, but test it in the project's version.

## Contents
- Choose the stack
- Naninovel
- Canvas structure
- Typewriter
- CJK fonts
- Color space
- Input and focus
- Save and strings
- Performance

## Choose the stack

| Stack | When |
|---|---|
| Naninovel | Story-first commercial game; want saves, rollback, log and localization done |
| Utage | Japanese-style spreadsheet workflow |
| Ink or Yarn Spinner plus own UI | Story inside another kind of game; tier 1 systems are yours to build |
| Fully custom | Unusual presentation and staff to maintain it |

Price the whole of [core-systems.md](core-systems.md) before choosing custom.

## Naninovel

- Text printers and choice handlers are actors, customized separately from UI screens (title, settings, save, backlog, gallery, tips, toast).
- Copy a built-in prefab and edit the copy. Register it in the UI configuration.
- Assign **Focus Object** and Focus Mode on each UI for keyboard and gamepad.
- Declare font-size lists per text through the Font Change Configuration, so the settings menu affects your UI as well.
- Read history lives in global state. Game state is per slot. Custom state joins both through `IStateManager`.
- Thumbnail resolution and saved rollback steps decide save size.

## Canvas structure

- Canvas Scaler: Scale With Screen Size, 1920×1080, Match by the axis that limits reading (height in landscape). Apply the player's text scale separately, on font sizes.
- Split canvases by update rate. Text box with typewriter on its own canvas, static frame on another, menus on others. One changing element rebuilds its whole canvas.
- One shell component owns visibility. Toggle `Canvas.enabled` or `CanvasGroup` (alpha, interactable and blocksRaycasts together) instead of `SetActive` for frequent screens.
- Turn off Raycast Target on everything that is not clickable.
- Fit safe areas from `Screen.safeArea` on a wrapper RectTransform, and update on orientation change.
- Sliced frames: set borders in the Sprite Editor, Image Type Sliced, matching Pixels Per Unit Multiplier. UI Toolkit: `-unity-slice-*`.

## Typewriter

```csharp
IEnumerator Reveal(TMP_Text label, string line, float charsPerSecond)
{
    label.text = line;                    // laid out once: no rewrap while typing
    label.maxVisibleCharacters = 0;
    label.ForceMeshUpdate();
    int total = label.textInfo.characterCount;   // excludes rich-text tags
    float budget = 0f;
    int shown = 0;
    while (shown < total && !completeRequested)
    {
        budget += Time.unscaledDeltaTime * charsPerSecond;
        while (shown < total && budget >= 1f)
        {
            char c = label.textInfo.characterInfo[shown++].character;
            budget -= PauseFor(c);        // 1 normally, about 3 after commas, 6 after stops
        }
        label.maxVisibleCharacters = shown;
        yield return null;
    }
    label.maxVisibleCharacters = int.MaxValue;
    MarkRead(currentLineId);
}
```

Do not use `label.text += c`. Do not use Auto Size on this label.

## CJK fonts

- A full traditional Chinese static atlas costs tens of MB per weight (one developer measured about 50 MB). Budget by language and weight.
- Recommended set: a **static** SDF asset from the characters used in the script and UI, then a small **dynamic** asset with Multi Atlas Textures as fallback for typed names. Clear dynamic data before committing, or play-mode glyphs end up in version control.
- Use Addressables to load only the current language's fonts.
- Per-language fallback lists on the font asset, not one global list, so Han variants stay correct.
- **Line breaking**: TMP Settings has Leading Characters and Following Characters files. Check that they contain your punctuation and that `……` and `——` hold together. Korean has its own option.
- Sampling size and padding: 1:10 padding ratio is a good start. Thin Ming strokes need a larger sampling size.
- Outline and shadow come from the material. One material preset per style keeps batching.

## Color space

In a **Linear** project, UI alpha blends in linear light. A 60% black panel looks lighter than in Photoshop or Figma. White text over a black panel on a white background needs 0.82 opacity for 4.5:1, not 0.54. Verify with `scripts/contrast_check.py --blend linear`, or sample a real screenshot. Fix by raising alpha in the engine, or have the UI rendered to a gamma-space target, and tell the artists which applies.

## Input and focus

- Input System with separate Reading, UI and Investigation action maps. Enable one at a time.
- `EventSystem.SetSelectedGameObject` when opening a panel, and restore the previous object on close. If selection becomes null after a mouse click, reselect on the next navigation event.
- Navigation: Automatic for simple lists, Explicit for grids and wraps.
- Drive glyphs from the last used device (`InputUser.onChange` or `PlayerInput.onControlsChanged`).
- A modal needs a full-screen raycast blocker **and** `interactable = false` on the groups behind it. The blocker alone does not stop pad navigation.
- Screen readers: `UnityEngine.Accessibility` offers a hierarchy API on supported platforms. Check coverage in the version used.

## Save and strings

- Write JSON or binary with a version field to a temporary file under `Application.persistentDataPath`, then replace. Do not keep saves in PlayerPrefs, except small settings.
- Use Unity Localization or Naninovel's tables. IDs come from the script, not the row number.

## Performance

- Profile `Canvas.SendWillRenderCanvases` and `TextMeshProUGUI.Rebuild` on the weakest phone.
- Avoid nested Layout Groups on screens that change each line. Bake or cache.
- Virtualize the log: 200 rich-text entries should reuse about 15 rows.
- Mask with RectMask2D instead of Mask where a rectangle is enough.
- Load the next scene's sprites and CGs during reading, not at the cut.
