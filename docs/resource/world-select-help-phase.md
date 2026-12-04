# World select help phase

The character creation World Selection phase opens its embedded help window
after filling the first world list. Dismissing the help leaves World
Selection active. The world select row fill is in
[character creation camera elements](character-creation-camera-elements.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly,
cross references and memory reads through the `ghidra` CLI supplied the
instructions and data. STATIC means read from instructions or data. INFERRED
means concluded from a STATIC read without tracing the use.

## World Selection owner and help object

STATIC. The phase factory arm at `0x006AFDFD..0x006AFE68` tests the dword at
manager `+0x1C7C`. With it null the arm allocates `0x558` bytes
(`0x006AFE07`), calls the constructor `0x00863500` with the manager
(`0x006AFE27`) and stores the object at `+0x1C7C`. It then calls `0x006AE530`
with 0x18, a block holding the object and the arm's argument, and 0xC
(`0x006AFE3E..0x006AFE63`). This factory arm belongs to
[World Selection selector `0x14`](../input/sqwt-creation-menu-pointer.md#standard-creation-phase-destinations).
The constructor `0x00863500` passes Previous selector `0x13` and Next
selector `0x15` to the base at `0x00863530..0x00863535`.

At `0x0086355C..0x00863567` it constructs the separate help object
at WorldSelection `+0x388` using `0x00863390`. The help constructor
installs table `0x0104C42C` and retains the enclosing WorldSelection
at help `+0x1C0` (`0x008633CC..0x008633D2`). The help is a child
of the WorldSelection owner. The factory dispatch for selector `0x15`
constructs NamePhase.

STATIC. Help slot 9 at `0x0104C450` selects the form opener
`0x00863480`. It builds a string from `0x0104BC8C`, the path
`\system\bootup\charactercreation\HelpWorldSelect.form`, and calls
`0x006A52D0` with it (`0x008634AB..0x008634C9`).

## First World Selection Show

STATIC. WorldSelection after-Show `0x0086D1B0` requires the main
form to be loaded. It fills the rows at `0x0086D1F6` before testing
the executable byte `0x0134EC78` at `0x0086D1FB`. If zero, it
sets the byte to 1 and writes 1 to the main phase answer guard
`+0x218` at `0x0086D20A..0x0086D215`. Direct references to
`0x0134EC78` consist of this read and write. The main row Click
checks the answer guard at `0x0086770C..0x00867713`. The main
selection routine also checks it at `0x00867505` and `0x00867554`.

The branch calls Show `0x006A4D60(1, 1, 0)` at `0x0086D225`
on the already-loaded help object. Otherwise `0x0086D232`
dispatches help slot 9. On form completion, the shared loader
calls slot 4 cell `0x0104C43C`, which selects `0x0086C900`.
This path requests Show on the help at `0x0086C9F9`. A main
after-Show with a nonzero `0x0134EC78` skips both help branches.

## Help modal and dismissal

STATIC. On help form completion:

1. `0x0086C92B..0x0086C941` requests the float at `0x00FEB19C`
   (f32 1.1) as Window SqwtDrawOrder through `0x00940500`.
2. `0x0086C946..0x0086C956` requests IsModal true through Window
   slot `+0x11C`. Window table cell `0x0106A1D8` selects
   `0x00926A20`, which sets the admitted local modal bit and
   notifies through descriptor `0x0135722C`.
3. `0x0086C95E..0x0086C983` binds the Button named at `0x0104BCC4`
   (`Button_1`) to help `+0x1C4`. It subscribes callback
   `0x008674A0` through Click descriptor `0x0135E624` at
   `0x0086C9B3..0x0086C9E3` and writes Button tag 0 at
   `0x0086C9EB`.

Help slot 6 cell `0x0104C444` selects after-Show `0x008634F0`,
which clears the help guard `+0x1C8`. On a delivered Click,
`0x008674A0` tests this guard, sets it to 1, calls Hide
`0x006A4DB0` and clears the enclosing WorldSelection
`+0x218` (`0x008674A3..0x008674BE`). No phase transition is
requested by this callback.

## Conditional focus and Operate

STATIC. The installed help uses `0x006A4D60(1, 1, 0)` on its
loaded form. At `0x006A4D6F` the first argument is stored at
phase `+0x35`. The other two reach `0x0096DE30` at
`0x006A4D84`. Through `0x00925BB0` they reach the
[Window Show](sqwt-anime-property.md#show-and-hide-routines)
`0x00925AA0(1, 0, 1)`, which forwards the first argument to
`0x009237D0`. That bookkeeping path can request Window focus
at `0x00923889` when the modal selector returns this Window,
current focus is outside it and it remains Focusable.

The constructed Window sets IsTabStop false at
`0x00924B5A..0x00924B60`. The authenticated form and selected
template declare no focus override or initial focus target on the
Window. Both body TextBlocks declare IsTabStop=false. The form
contains one Button, `Button_1`. The selected template adds a
Grid and ContentPresenter with no additional Button or focus override.

INFERRED. The admitted
[Window focus candidate search](sqwt-command-parameter-consumer.md#window-focus-candidate-search)
can select the sole eligible Button under its constructed values and
the attached input tree. If the request commits focus there, an
unhandled Operate visiting that Button can reach the existing Click
subscription through `0x0097EDF0..0x0097EE90`. The first draw,
focus actually committed during Show, earlier handled state and
behavior after a failed retail load remain open.
[Enter and its installed binding candidates](../input/sqwt-pointer-route.md#enter-and-a-default-button).

## Default Enter binding order

MEASURED. In the retained `key_config` definition `0x01030169`, data
`0x0103016A`, enable `0x0103016B` and offsets `0x0103016C`, rows 10, 11
and 12 each begin a separate group and type-0 binding entry. Their
selected binding cells are not `**`. All three have zero columns 5,
6 and 7. Their command order is `RaptureCommands.LogControlPressKey`,
`ApplicationCommands.Operate` and `ApplicationCommands.MoveFocus` with
kind-1 parameter 9. The first two have parameter kind 0. The
[default binding definitions](../script/main-menu-command-route.md#decide-and-chat-input)
pin the Enter substitution and language columns.

STATIC. Group insertion passes the list sentinel and its old tail at
`0x005534BB..0x005534C7`. Node construction stores those two links at
`0x0055C16E..0x0055C17D`. The caller installs the new tail and the old
tail's next link at `0x005534D9..0x005534DF`. The generator starts at
sentinel.next at `0x0054F3AC..0x0054F3AF`, follows entry.next at
`0x00551E82` and group.next at `0x00551E98`. Combined with the
[parsed InputBindings append](../input/player-movement-command-origin.md#parsed-targets-and-installed-groups),
these instructions preserve the three rows' order in the reconstructed
default desktop collection. They do not identify a live selected profile
or observe successful parser construction.

STATIC. The keyboard binding walker indexes its collection in increasing
order at `0x0092117A` and `0x00921273`. An already handled event skips
bindings without HandledEventsToo at `0x0092119F..0x009211AD`.
The walker passes a null source event at `0x0092122A`. The command
tail reads the routed handled byte at `0x00928173` and returns it in
AL at `0x0092818C`. Its source-event store is bypassed when that
argument is null (`0x00928133..0x0092813C`). For this keyboard
route, Execute result 1 with unchanged collection serial reaches
[KeyGesture completion](../script/main-menu-command-route.md#decide-and-chat-input)
at `0x0092126D`, which marks the keyboard event handled through
`0x005584F0`. A changed serial exits the walker at
`0x00921259 -> 0x00921284`.

INFERRED. For that admitted current default collection, an earlier
successful LogControlPressKey can prevent Operate from running. A
[registered LogControl consumer](logcontrol-key-wait.md#container-fan-out)
can set the command handled. If the input is still unhandled, the serial
is unchanged and Operate reaches the current help
Button, the existing Click callback can hide help and clear the enclosing
WorldSelection guard. The later MoveFocus row is not an initial-focus
prerequisite for that successful Operate. This is a conditional static
route, not an observation that physical Enter dismisses the first help.
Current modal selection, focus commit, registered LogControl consumers,
preview handlers and any replacement binding collection remain conditions.

## Form declaration

The form is declared in `xivl-client-data:docs/boot-background-and-map-marker-templates.md`,
"HelpWorldSelect form".

## Reproduction

```text
ghidra disasm 0x006AFDFD -n 30
ghidra disasm 0x00863480 -n 25
ghidra disasm 0x00863500 -n 22
ghidra x-ref to 0x00863500
ghidra x-ref to 0x00863480
ghidra x-ref to 0x0134ec78
ghidra x-ref to 0x008674a0
```

Read the PE cells `0x0104C43C`, `0x0104C444`, `0x0104C450` and
`0x0106A1D8`, the f32 at `0x00FEB19C`, and the strings at
`0x0104BC8C` and `0x0104BCC4`. Disassemble
`0x0086D1B0..0x0086D233`, `0x0086C900..0x0086CA12`,
`0x008674A0..0x008674C9`, and `0x00926A20..0x00926A87`
with LLVM objdump 21.0.0.
For the focus request, inspect `0x006A4D60..0x006A4DA0`,
`0x0096DE30`, `0x00925BB0`, `0x009237D0..0x0092388B`,
`0x00924B5A..0x00924B65` and `0x0097EDB0..0x0097EE90`.
Decode `HelpWorldSelect.form` and `HelpWorldSelect.tpl` using the
ASCII basename key method. The template is 3701 bytes, SHA-256
`d858e654eb4558928a4d23f523973fd06a36faddc9dad141cd9bc695389a9231`.
