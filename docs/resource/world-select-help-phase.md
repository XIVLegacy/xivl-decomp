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

These traces establish Show and Hide requests and the parent input guard.
The effective first draw, keyboard-to-Click delivery and behavior after a
failed retail load still depend on their separate paths.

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
