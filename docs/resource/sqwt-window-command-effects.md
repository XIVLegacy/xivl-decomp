# Sqwt Window command effects

The `Sqwt::Window` Executed handler `0x00926320` acts on nine
`ApplicationCommands`. The [Anime property](sqwt-anime-property.md#window-handler)
page lists them and records `Show`, `ShowInactive`, `Hide`, `DestroyWindow` and
`InvisibleWindow`. This page records the effects of `Close`, `MoveWindow`,
`ResizeWindow` and `ShowWindow`, the Desktop pre-handler, and the consumers of
three `RaptureCommands` names that look like window commands and are not.

The facts were read with `ghidra` CLI disassembly and decompilation of the
pinned `ffxivgame.exe`. Labels follow the
[evidence rules](../ai_agents/evidence-and-claims.md).

## Close

STATIC. The handler arm at `0x0092641C` sets the handled byte `+0x19` of the
event and calls `0x00921B00` on the Window. That routine runs in this order:

1. `0x0092ABC0` with the Window. It acts only when the global `0x013587C8` is
   set and, for a nonzero Window argument, the object's virtual `+0xB0` returns
   that Window. It then executes the command object `0x013582C8`
   (`ApplicationCommands.CloseHelp`) on the Desktop at `0x01356E10 + 0xB4` and
   clears the global.
2. It builds a `CancelEventArgs` object with the cancel byte at event `+0x1C`
   cleared (`0x00921B6B`) and raises `Closing` through slot `+0x12C`
   (`0x00921B82`).
3. When the byte at event `+0x1C` is not 1 (`0x00921B84`), it clears the byte
   behind Window `+0x430` when that pointer is set, calls `0x0093CC70` with the
   Window, and raises `Closed` through slot `+0x128`.

The `DestroyWindow` arm at `0x00926700` runs the three steps of item 3 with no
`Closing` raise and no `0x0092ABC0` call. `Close` is therefore `Closing`, then
the `DestroyWindow` body unless a handler cancelled. The
[Cancel byte](sqwt-anime-property.md#cancel-byte) section records how a
`BeginStoryboard` action in a `Closing` trigger sets the byte. INFERRED: a
Window whose admitted `Closing` trigger runs a `BeginStoryboard` action stays,
and the storyboard's completion command acts afterward.

STATIC. The body of `0x0093CC70` runs only when the per-thread context pointer
at `+0x1C` is nonzero (`0x0093CC86..0x0093CC91`). It writes Visibility Hidden
through `0x009BCB50`. When Window `+0x240` is set, it then calls the visual
removal `0x00940800` and the logical removal `0x0092FBE0` on that parent. Last,
it searches the vector at `+0x2024` of that pointer for the Window and, when it is
absent, passes both to `0x0096C140` (`0x0093CD83`). INFERRED: this appends the
Window to a destruction queue. When the queue destroys it was not traced. The
logical removal is where
[keyboard focus moves](../input/sqwt-window-raise-links.md#focus-after-a-hide-close-or-detach).

## MoveWindow and ResizeWindow

STATIC. Both arms set the handled byte and switch on the record integer at
event `+0x7C`, with 0 to 3 handled by the jump tables `0x009267D0` and
`0x009267E0`. Any other integer falls out with nothing written. The constant at
`0x00F598A0` is the binary64 1.0. Each case loads one float cell of the Window,
adds or subtracts 1.0, and passes it to a descriptor setter with source flag 0
and notification 1 (the setter contract is on the
[log widget placement](log-widget-window-placement.md) page, "Window arrange").

| Integer | MoveWindow cell | Result | ResizeWindow cell | Result |
|---|---|---|---|---|
| 0 | `+0x37C` Left, setter `0x00923F70` | minus 1.0 | `+0x1C4` Width, setter `0x0092ED80` | minus 1.0 |
| 1 | `+0x384` Top, setter `0x00923FE0` | minus 1.0 | `+0x1BC` Height, setter `0x0092ED10` | minus 1.0 |
| 2 | Left | plus 1.0 | Width | plus 1.0 |
| 3 | Top | plus 1.0 | Height | plus 1.0 |

The descriptors are `0x013570A0` Left, `0x013570C4` Top, `0x01358A54` Width and
`0x01358934` Height. The float writer `0x009B9320` refuses a cell with flag
bit 1 set when its source flag is 0, and an admitted changed value stores as
binary32 and notifies the change callback. The Left and Top callback
`0x009238A0` and the Width and Height callback `0x0092DAB0` are the
[Window arrange](log-widget-window-placement.md#window-arrange) inputs. The
name of flag bit 1 and the default value of a Width or Height cell that no
markup set are UNKNOWN.

The Anime record carries integer 0 and empty text, so an Anime `MoveWindow`
subtracts 1.0 from Left and an Anime `ResizeWindow` subtracts 1.0 from Width.
No retail script or form that executes either command was found in the tracked
corpora.

## Desktop pre-handler

STATIC. The Desktop window's input cell selects `0x0091A170`. It sets the
handled byte `+0x19` for `Close`, `MoveWindow` and `ResizeWindow` when the stop
byte behind event `+0x10` is clear, then jumps to `0x00926320`. The Window
handler's own test reads the stop byte, not `+0x19`, so the Window arms still
run for the Desktop. What a set `+0x19` changes for later routing is not traced.

## ShowWindow

STATIC. The arm at `0x009267A1` calls `0x00926250` with the record text and
then sets the handled byte. That routine resolves the text through `0x0096B8C0`
into a reference holder, reads the pointer at holder `+0x2C`, and when it is set
runs the show routine `0x00925AA0` with arguments 1, 0 and 1 on that Window and
sets bit `0x80` of its byte `+0x444`. The resolver `0x0096B8C0` is not decoded,
so the lookup the text selects is UNKNOWN. An empty Anime record text reaches
the same call.

## RaptureCommands position and size names

STATIC. Three `RaptureCommands` names have consumers outside the Window
handler.

- `RaptureCommands.ResetWidgetPosition` is registered by the initializer
  `0x00F0F050` as the command object `0x0133B518`. The Desktop handler
  `0x004D9D70` compares the event command with that object and calls `0x005351B0`
  on the Desktop. It calls `0x0066EB70`, which calls
  `0x004D73D0` and the saved-position registration `0x004B6C60`, then walks the
  list at `0x013369D0`. For each entry whose fields `+4`, `+8` and `+0xC` are
  nonzero and `+0x10` is not negative it sets bit 4 of the Window byte `+0x444`
  (`0x00921BE0`) and applies `0x0066EA50`, which writes Top to -1.0, the
  startup alignments, Width, Height, Top and Left from the entry's cached
  default values. The saved-position slots are described under
  [Saved position](log-widget-window-placement.md#saved-position). STATIC: the
  registrar `0x00443CF0` stores the default argument into the value field
  `+0x60` (`0x00443D32`), and `0x004B6C60` passes -1, so the saved slots return
  to -1. A later load then uses the cached defaults, see
  [window position persistence](window-position-persistence.md#reset).
- `RaptureCommands.SizeUp` and `RaptureCommands.SizeNormal` are the literals
  at `0x00FCF71C` and `0x00FCF6E4`. Their only reference is the update routine
  `0x006A3560`, a virtual slot of `Application::Main::Element::Chara::NamePlate`
  (vftable `0x00FCF98C`). When its target-state test changes it looks the
  command up by name through `0x006A2D50` and `0x00928280` and executes it on
  the plate form held at `+0x194`. The test combines `0x004B5380` with a compare
  of `0x012BD77C` against `0x004D6750`, whose meanings are UNKNOWN.

Neither name reaches `MoveWindow`, `ResizeWindow` or a Window arm. A form that
answers `SizeUp` or `SizeNormal` does so through a trigger on the plate form,
which this page does not decode.

## Reproduction bounds

| Purpose | Instruction or data reads |
|---|---|
| Window arms | `0x00926320..0x009267CF`, `0x009267D0..0x009267EF` |
| Close | `0x00921B00..0x00921BCF`, `0x0092ABC0..0x0092ACA4`, `0x0093CC70..0x0093CD88` |
| Move and resize setters | `0x00923F70..0x00923FEF`, `0x0092ED10..0x0092ED9F`, `0x009B9320` |
| Desktop handler | `0x0091A170..0x0091A19F` |
| ShowWindow | `0x00926250..0x0092630F` |
| Rapture names | `0x00F0F050..0x00F0F0B4`, `0x004D9D70`, `0x005351B0`, `0x0066EA50..0x0066EB9F`, `0x006A3560..0x006A3A60` |

Keep executable bytes, decoded instruction listings, decompiled bodies,
projects, and working output local.
