class_name AdvBox
extends Control
## Reading core for a Godot 4 ADV text box: typewriter, advance, auto, skip.
##
## Attach to the text box root and assign the exported nodes. Feed lines with
## show_line(); listen to line_finished to request the next one. Works alone or
## as the behavior reference for a custom Dialogic layer.
##
## Export settings: enable "Include Text Server Data" under Internationalization
## > Locale, or CJK and Thai line breaks work in the editor but not in builds.

signal line_revealed(id: StringName)    ## full text is visible; now it counts as read
signal line_finished(id: StringName)    ## the player or auto/skip asked for the next line
signal mode_changed(mode: Mode)

enum Mode { MANUAL, AUTO, SKIP }

@export var name_label: Label
@export var text_label: RichTextLabel
@export var ctc: CanvasItem                 ## click-to-continue mark
@export var voice_player: AudioStreamPlayer
@export var blip_player: AudioStreamPlayer  ## own player and bus, never shared with story SFX

@export_group("Player settings")
@export_range(0, 200) var chars_per_second := 30.0  ## 0 shows text instantly
@export var auto_base_delay := 1.2
@export var auto_chars_per_second := 9.0    ## about 9 for Chinese, 18 for Latin script
@export var skip_unread := false

const PAUSES := {
	"。": 6.0, "！": 6.0, "？": 6.0, "…": 6.0, ".": 6.0, "!": 6.0, "?": 6.0,
	"，": 3.0, "、": 3.0, "；": 3.0, "：": 3.0, ",": 3.0, ";": 3.0,
}

var mode := Mode.MANUAL
var seen := {}                              ## load from and save to a global file, not a slot
var _id: StringName
var _plain := ""
var _budget := 0.0
var _wait := 0.0
var _typing := false
var _waiting := false


func show_line(id: StringName, speaker: String, bbcode: String, voice: AudioStream = null) -> void:
	_id = id
	name_label.text = speaker
	# The default mode trims before shaping, which re-wraps the line as it types.
	text_label.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING
	text_label.text = bbcode
	_plain = text_label.get_parsed_text()
	text_label.visible_characters = 0
	ctc.hide()
	_budget = 0.0
	_typing = true
	_waiting = false
	if voice_player:
		voice_player.stop()
		voice_player.stream = voice
		if voice and mode != Mode.SKIP:
			voice_player.play()
	if mode == Mode.SKIP and not seen.has(id) and not skip_unread:
		set_mode(Mode.MANUAL)
	if mode == Mode.SKIP or chars_per_second <= 0.0:
		reveal()


## One input, one meaning: stop auto/skip, finish the line, then advance.
func advance() -> void:
	if mode != Mode.MANUAL:
		set_mode(Mode.MANUAL)
	elif _typing:
		reveal()
	elif _waiting:
		_finish()


func reveal() -> void:
	_typing = false
	_waiting = true
	text_label.visible_characters = -1
	ctc.show()
	seen[_id] = true
	_wait = _delay()
	line_revealed.emit(_id)


func set_mode(value: Mode) -> void:
	mode = value
	_wait = _delay()
	mode_changed.emit(mode)


## Call with false while a menu, choice or hidden UI is active.
func set_running(value: bool) -> void:
	set_process(value)


func _delay() -> float:
	if mode == Mode.SKIP:
		return 0.05
	return auto_base_delay + _plain.length() / auto_chars_per_second


func _finish() -> void:
	_waiting = false
	line_finished.emit(_id)


func _process(delta: float) -> void:
	if _typing:
		_type(delta)
	elif _waiting and mode != Mode.MANUAL:
		_wait -= delta
		# Auto waits for the reading time and for the voice, whichever is longer.
		var speaking := mode == Mode.AUTO and voice_player and voice_player.playing
		if _wait <= 0.0 and not speaking:
			_finish()


func _type(delta: float) -> void:
	_budget += delta * chars_per_second
	var shown := text_label.visible_characters
	var start := shown
	while shown < _plain.length() and _budget >= 1.0:
		_budget -= PAUSES.get(_plain[shown], 1.0)   # may go negative: that is the pause
		shown += 1
	if shown == start:
		return
	text_label.visible_characters = shown
	if blip_player and shown % 2 == 0:
		blip_player.play()
	if shown >= _plain.length():
		reveal()


func _unhandled_input(event: InputEvent) -> void:
	var click: bool = event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed
	if click or (event.is_action_pressed("ui_accept") and not event.is_echo()):
		get_viewport().set_input_as_handled()
		advance()
