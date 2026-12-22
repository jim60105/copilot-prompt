## Replacement ADV screens for a project made with the standard Ren'Py 8 GUI.
##
## 1. Copy this file into game/.
## 2. In screens.rpy delete the screens defined here (say, choice, quick_menu,
##    history), keeping their style statements. Ren'Py rejects duplicate screens.
## 3. In the preferences screen add:  use reading_preferences
## 4. Edit these values where they already exist. Do not repeat them here:
##    styles in screens.rpy read gui.* before this file runs, so a second
##    definition is ignored without an error. Numbers are for 1920x1080.
##
##    gui.rpy      gui.text_size = 38            26 px is the 1080p TV floor
##                 gui.name_text_size = 38
##                 gui.dialogue_width = 1140     30 full-width characters
##                 gui.dialogue_xpos = 390       (1920 - 1140) / 2
##                 gui.name_xpos = 390
##                 gui.textbox_height = 320
##    options.rpy  preferences.text_cps = 40
##                 preferences.afm_time = 28     seconds per 250 characters;
##                                               15 suits Latin, CJK needs more

init offset = -1

## Players own these. "default persistent" survives new games and all slots.
default persistent.box_alpha = 0.72     # white text stays above 7:1 on any art

default preferences.skip_unseen = False
default preferences.wait_voice = True

## Dialogue ####################################################################

screen say(who, what):

    window:
        id "window"
        ## Swap Solid for a gradient image that is fully opaque behind the text.
        background Transform(Solid("#000"), alpha=persistent.box_alpha)

        if who is not None:

            window:
                id "namebox"
                style "namebox"
                text who id "who"

        text what id "what"

    if not renpy.variant("small"):
        add SideImage() xalign 0.0 yalign 1.0

## Choices #####################################################################

screen choice(items):
    style_prefix "choice"

    vbox:
        for i in items:
            button:
                action i.action
                alt (i.caption + (", " + _("chosen before") if i.chosen else ""))
                hbox:
                    xalign 0.5
                    spacing 24
                    text i.caption style "choice_button_text"
                    ## A mark and a word, so the state never depends on color.
                    if i.chosen:
                        text "✓" style "choice_seen_text" font "DejaVuSans.ttf"
                        text _("chosen") style "choice_seen_text"

style choice_seen_text is choice_button_text:
    size 26
    yalign 0.5

## Quick menu ##################################################################

screen quick_menu():
    zorder 100

    if quick_menu:

        hbox:
            style_prefix "quick"
            style "quick_menu"

            textbutton _("Log") action ShowMenu("history")
            textbutton _("Auto") action Preference("auto-forward", "toggle")
            textbutton _("Skip") action Skip() alternate Skip(fast=True, confirm=True)
            textbutton _("Save") action ShowMenu("save")
            textbutton _("Load") action ShowMenu("load")
            textbutton _("Hide") action HideInterface()
            textbutton _("Settings") action ShowMenu("preferences")

## Log with voice replay and jump ##############################################

screen history():
    tag menu
    predict False                       # can be very large

    use game_menu(_("History"), scroll="viewport", yinitial=1.0, spacing=24):

        style_prefix "log"

        for h in _history_list:

            hbox:
                spacing 24

                text (h.who or ""):
                    min_width 200           # xsize alone does not hold a column open
                    xmaximum 200
                    substitute False
                    if "color" in h.who_args:
                        color h.who_args["color"]

                $ what = renpy.filter_text_tags(h.what, allow=gui.history_allow_tags)
                text what:
                    min_width 640
                    xmaximum 640
                    substitute False

                if h.voice.filename:
                    textbutton _("Voice") action Play("voice", h.voice.filename)

                ## Insensitive once the line has left the rollback log.
                textbutton _("Return here"):
                    action RollbackToIdentifier(h.rollback_identifier)

        if not _history_list:
            label _("The dialogue history is empty.")

style log_text is gui_text
style log_button is gui_button
style log_button_text is gui_button_text:
    size 26
    layout "nobreak"

## Settings: put these beside text speed, not behind a hidden shortcut #########

screen reading_preferences():

    hbox:
        box_wrap True
        spacing 60

        vbox:
            style_prefix "slider"
            label _("Text size")
            bar value Preference("font size") alt _("Text size")
            label _("Line spacing")
            bar value Preference("font line spacing") alt _("Line spacing")
            label _("Text box opacity")
            bar value FieldValue(persistent, "box_alpha", range=1.0, style="slider") alt _("Text box opacity")

        vbox:
            style_prefix "radio"
            label _("Font")
            textbutton _("Story font") action Preference("font transform", None)
            textbutton _("Plain font") action Preference("font transform", "dejavusans")
            textbutton _("OpenDyslexic") action Preference("font transform", "opendyslexic")

        vbox:
            style_prefix "check"
            label _("Accessibility")
            textbutton _("High contrast text") action Preference("high contrast text", "toggle")
            textbutton _("Self-voicing") action Preference("self voicing", "toggle")
            textbutton _("Wait for voice") action Preference("wait for voice", "toggle")
            textbutton _("All options") action Preference("accessibility menu")

## Save metadata ###############################################################

## Set at every scene start:  $ save_name = _("Chapter 1: Station")
## The stock file_slots screen shows it through FileSaveName(slot).
default save_name = ""
