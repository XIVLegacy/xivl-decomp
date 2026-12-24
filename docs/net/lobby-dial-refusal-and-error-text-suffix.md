# Lobby dial refusal, error 15001 details and the error text suffix

`0x004E1EB0` is the NetworkModule call that queues a lobby dial. A zero
return raises error row 15001 with a detail number that names the call site.
This page records the queue routine, the 15001 call sites, the suffix the
message dialog appends to a row text, and the object the `s2c 0x0187` route
builds. The call at `0x006B3B34` and the 15001 post of phase 11 are in
[zone link loss error rows](zone-link-loss-error.md#state-left-in-place-by-the-opener).
The message dialog type of a row is in the
[airship scene sequence](../event/airship-scene-sequence.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly,
cross references, string search and memory reads through the `ghidra` CLI
supplied the instructions and data. STATIC means read from instructions or
data. INFERRED means concluded from a STATIC read without tracing the use.
LLVM objdump 21.0.0 also disassembled the ErrorDialogManager route below.
Direct mapped-PE reads checked its instruction bytes and pointer cells.

## Queue routine

STATIC. `0x004E1EB0(a, b, c)` on the NetworkModule (`[BootupManager+0x50]`)
is called at `0x006B3B34` with the three arguments built from `0x004D73B0`,
`0x004BAF70` and the manager dword `+0x1BDC` (`0x006B3B1F..0x006B3B33`).

- It returns 0 when the byte at the pointer `[this+0x24]` is 0 or the dword
  `this+0x20` is 0 or less (`0x004E1EB3..0x004E1EC3`, `0x004E1F62`).
- Otherwise it runs the teardown `0x004E14B0` and `0x004DF4F0`. When the
  object at `+0x240` exists it calls virtual slot 0 with 1 on the object at
  its `+0x390` and then on itself, and clears `+0x240` and `+0x300`
  (`0x004E1ECA..0x004E1F18`).
- It then returns 0 when the byte at `+0x2D0` is already set
  (`0x004E1F22..0x004E1F2A`). Otherwise it stores the three arguments at
  `+0x2F0`, `+0x2F4` and `+0x2F8`, sets `+0x2D0` to 1, calls `0x004D0760` on
  `+0x2D8` and returns 1 (`0x004E1F2C..0x004E1F5F`).

STATIC. The pointer at `+0x24` is the lobby host text and the dword at `+0x20`
is the port. The [logout return](lobby-logout-return.md#stored-address) records
their constructor writes.

## Error 15001 call sites

STATIC. `0x006A43A0(code, detail)` calls vtable slot 2 of the receiver with
the code and then `0x004D9560(code, receiver+8, detail)`. The code `0x3A99`
(15001) is pushed with a detail number at these sites:

| Detail | Site | Preceding call |
| ---: | --- | --- |
| 1010 (`0x3F2`) | `0x006B3B3D` | `0x004E1EB0` |
| 1001 (`0x3E9`) | `0x006AE8E5` | `0x004E1EB0` at `0x006AE8DC` |
| 1002 (`0x3EA`) | `0x006B1309` | `0x004E0690` at `0x006B1300` |
| 1003 (`0x3EB`) | `0x006A967F` in `0x006A9660` | not read |
| 1004 (`0x3EC`) | `0x006A96CF` in `0x006A96B0` | not read |
| 1005 (`0x3ED`) | `0x006AC6E2` in `0x006AC670` | `0x009D22B4` |
| 1006 (`0x3EE`) | `0x006B16FE` | `0x004E1EB0` at `0x006B16EA` |
| 1007 (`0x3EF`) | `0x006B17BC` | `0x004E0690` at `0x006B17AC` |

`0x004E1EB0` is also called at `0x006B138C`. The error `0xC351` (50001) is raised through
`0x006A4340` at `0x006B1448`.

INFERRED. Row 15001 is a request refusal row with one detail per call site.
A close of an idle lobby connection raises no row by
itself, see [lobby connection loss](lobby-connection-loss.md). No call site
pushes a 13000 row (`0x32C8` through `0x32D2`) as an immediate.

## ErrorDialogManager form and Button result

STATIC. The wrappers `0x004D9440` and `0x004D9560` reach the
ErrorDialogManager through owner `+0x175A0`, calling `0x00570180` or
`0x00570460`. The latter adds the detail argument to the queued parameters.
The queue record preserves the row and receiver in its first two dwords
(`0x00572CE0..0x00572CF3`, `0x00572DE2..0x00572DF9`). The drain at
`0x0056FCE1..0x0056FD18` passes them to `0x0056FAB0`, which stores the
original row at manager `M+0xF0`, the lookup row at `M+0xF4`, the receiver
at `M+0xEC`, and clears the text pointer and mode.

STATIC. `0x0056FB00` obtains the `_text_error_type` reader at `M+0x68`.
For an admitted pending row, its virtual `+0x18` supplies the row object at
`0x0056FB77`. Column 0 is read through row virtual `+8`, narrowed to an
unsigned byte and stored as the dword mode at `M+0xF8`
(`0x0056FB88..0x0056FB94`). Column 1 is likewise stored at `M+0xFC`
(`0x0056FBA3..0x0056FBAF`). This reader uses column 0 directly. The
[message dialog reader](#error-text-suffix) below subtracts one and is a
separate route. When the row is unavailable, a nonzero lookup-row remainder
modulo 1000 is removed for a later lookup. An unavailable multiple of 1000
uses the Ok child directly (`0x0056FC03..0x0056FC40`).

The manager constructor `0x005705B0` stores the successfully constructed Ok
child at `M+0xE4` and YesNo child at `M+0xE8`
(`0x00570773..0x005707C1`). Their constructors and subtype tables are:

| Raw mode | Constructor / vtable | Form | Named Buttons / result commands |
| ---: | --- | --- | --- |
| 1 | `0x0056FDE0` / `0x00FA6718` | `system/errordialog/ErrorDialogOk.form` | `Button_Ok` / `ErrorDialogResults.Ok` |
| 2 | `0x0056FEB0` / `0x00FA6750` | `system/errordialog/ErrorDialogYesNo.form` | `Button_Yes`, `Button_No` / `ErrorDialogResults.Yes`, `ErrorDialogResults.No` |

STATIC. The form strings are at `0x00FA61AC` and `0x00FA6260`. The
constructors append the named Button records through `0x0056FD30`, binding
the command objects at `0x01338680`, `0x01338720` and `0x013387C0`.
Their initializers `0x00F0CCC0`, `0x00F0CD40` and `0x00F0CDC0` supply the
three result names. With nonnull text, nonzero mode, a pending request and
child byte `+0x34` set, `0x0056FC56..0x0056FC96` selects
`[M+0xE0+4*mode]` and calls child virtual `+0x30` with the original row,
receiver, text and parameters. It then clears the pending request byte at
`M+0x100`. Other mode values and failed child construction are outside this
qualified branch. The stored values in
`xivl-client-data:docs/boot-select-and-error-rows.md`, "Stored values",
give mode 1 for row 15001. That row therefore selects Ok when this reader
and its display prerequisites succeed.

STATIC. The shared load callback `0x0056F8F0` resolves the named Buttons and
registers the Click handler through Button virtual `+0x28` at
`0x0056FA4A..0x0056FA5F`. Its thunk `0x00570840`
dispatches dialog virtual `+0x2C`, which is `0x0056F190` in both subtype
tables. Show clears dialog `D+0x1DC` and retains the original row at
`D+0x1D8` and receiver at `D+0x1D4` (`0x0056F32C..0x0056F34D`). The
click callback rejects an already-set `D+0x1DC` and sets it before matching
Button records (`0x0056F1BC..0x0056F1CF`). A match executes that record's
result command at `0x0056F279`. The payload built by `0x0052D3A0` has type
2 and two dwords: the original row and dialog virtual `+0x24` result.
The latter is 0 for Ok (`0x00AB7340`) and 1 for YesNo (`0x007254A0`).
The command identity distinguishes Yes from No. After its record scan
the callback invokes
dialog virtual `+0x28` at `0x0056F2B1`. That cleanup removes the retained
receiver bindings, clears `D+0x1D4`, calls `0x006A4DB0`, clears the message
TextBox and clears manager byte `+0x84` (`0x0056F060..0x0056F152`).

### Qualified BootupManager receiver

STATIC. `0x006A51C0` constructs an ErrorBase receiver `R` whose embedded
handler `R+8` retains `R` and callback `0x006A4320`
(`0x006A51EC..0x006A5200`, `0x006A57F5..0x006A5806`). Show attaches the
retained receiver to each Button CommandBinding
(`0x0056F388..0x0056F3A1`). The command-match handler `0x005713F0` and
receiver dispatch `0x006A66A0` lead to `0x006A4320`, which passes the row,
dialog kind and command identity to `R` virtual `+4`
(`0x006A432A..0x006A4339`). This requires the retained binding and normal
command delivery. Physical focus, hit admission and reentrant mutation still require a
runtime trace.

For the BootupManager constructed at `0x006B3210`, its table
`0x00FD25FC` supplies virtual `+4 = 0x006B2710` and
`+8 = 0x006B2850`. The error helpers `0x006A4340` and `0x006A43A0`
call virtual `+8` before submitting the dialog request. On this exact
receiver, `0x006B2850` unconditionally calls `0x006AF200(0x19, 0)`.
The selector-minus-one table cell `0x006B00F8` selects `0x006B0065`.
That arm calls `0x004D70B0(0)` and `0x004D6F00(0)` on manager `+4`, then
stores selector `0x19` at `+0x1C98` (`0x006B0065..0x006B0079`). The arm
finishes after the selector write. This request precedes text availability,
form readiness and any Button result.

STATIC. For a delivered result on this BootupManager, `0x006B2710` reads
the row argument. Rows 15000 through 15002 take
`0x006B27F7..0x006B2803 -> 0x006B2830`, returning directly. The row alone
determines this branch. The external continuation after a 15001 result
remains open, including the title and process lifetime.
[Logout and title return](logout-and-title-return.md#error-15001) narrows it for
details 1006 and 1010. Other ErrorBase
implementations have different virtual recipients. The classification of a
lobby `s2c 0x0002` failure is in
[lobby reply errors](lobby-reply-error-classification.md).

### Selector, command and busy-flag consumers

STATIC. Let B be the complete BootupManager and S = B `+0x34` its update
receiver. The constructor installs table `0x00FD25E0` at S
(`0x006B324D..0x006B3266`). Its update cell `0x00FD25E8` is
`0x006B0220`. That update reads phase selector B `+0x1C98` as
`[S+0x1C64]` at `0x006B03CC`. The range dispatch at
`0x006B03D2..0x006B03E9` admits selectors 12 through 18 to its roster idle
branches. Selector `0x19` takes the out-of-range target `0x006B0496`.

The same update separately reads command B `+0x78` as `[S+0x44]`, subtracts
one and dispatches through `0x006B25EC` (`0x006B0683..0x006B0692`). Cell
`0x006B264C` selects `0x006B1224` for command `0x19`. This arm reads the
first dword of the current command data at `[S+0x48]`, calls
`0x006A4DB0` on that menu when nonnull, and reaches the command/counter
clears at `0x006B2593..0x006B259F`. Command `0x19` and phase selector
`0x19` therefore have distinct storage and dispatch. The error notification
in the preceding section writes the phase selector through `0x006AF200`.

STATIC. The constructor stores its mode at B `+0x4180`
(`0x006B3657..0x006B3661`). Mode 1 queues commands `0x15` and 1 before its
lobby dial (`0x006B3AE7..0x006B3AFD`). The command-1 initialization arm has
readiness, elapsed-time and activation guards. Once those pass,
`0x006B0952..0x006B0959` compares `[S+0x414C]`, the same mode, with 1.
Equality skips to the command clears at `0x006B2593`. The other branch
requests `0x006AF200(1, 0)` at `0x006B0965`. Its selector-1 table cell
`0x006B0098 -> 0x006AF34C` reaches the retained menu at B `+0x1C30`.
When absent, the allocation-success path calls `0x00885DC0` at
`0x006AF45A`, whose table write at `0x00885DFB` identifies the
[TitlePhase](../resource/bootup-phase-owners.md#title-screen). The arm
queues command `0x18` for it at `0x006AF492`. Mode 1 skips this initialization request on the dial-refusal path that
raises 15001 detail 1010.

STATIC. Let W be the owner of the ErrorDialogManager M. Its successful
construction calls `0x005705B0` and stores M at W `+0x175A0`
(`0x004D7B0D..0x004D7B22`). `0x004D8F70` reads that exact pointer and tests
M `+0x84` (`0x004D8F73..0x004D8F80`). A set byte selects the zero return
at `0x004D8FEB`. A clear byte proceeds to the remaining predicates before it can return 1.

The checked caller `0x005614B0` belongs to `ScreenshotManagerElement`, whose
table `0x00FA4C08` has update cell `0x00FA4C20 = 0x005614B0` and RTTI
`.?AVScreenshotManagerElement@System@Element@Main@Application@@`. In its
countdown path, `0x00561A95..0x00561AAA` decrements its own `+0x1A4` and
resets its interval to 1000. A nonzero remaining count calls `0x004D8F70`
through its owner `+0x7C` at `0x00561AB5`. A result other than 1 returns
through `0x00561AFF`. A zero count or result 1 reaches the bookkeeping
clears and `0x0055E600` at `0x00561ABE..0x00561ADF`. This is a screenshot
consumer of M `+0x84`, distinct from a BootupManager phase continuation.

UNKNOWN. The request or retained-menu lifecycle that connects dismissal of
the 15001 dialog to a subsequent title presentation or process end remains
unjoined at run time, see
[error 15001](logout-and-title-return.md#error-15001). A separate trace is needed for the resulting retained-menu lifetime.

## Error text suffix

STATIC. The type 3 message handler `0x0059B000` (see the airship page)
formats the `xtx/_text_error` row into the message text at `msg+4` through
virtual `+0x0C` of the object at manager `+0x68`. It then reads the
`_text_error_type` cells, stores cell 0 minus 1 at `msg+1` and cells 1 and 2
into the word at `msg+2` (`0x0059B098..0x0059B0F3`). It appends the format
string ` (%d)` (`0x00FA9E98`) with the dword `msg+0x60` to the text
(`0x0059B0FE..0x0059B121`) and passes the text to `0x0059C1E0`
(`0x0059B137..0x0059B140`). The sheet name strings are `_text_error_type` at
`0x00FA9E74` and `xtx/_text_error` at `0x00FA9E88`.

The suffix is the row key at `msg+0x60` before the rounding at
`0x0059B053..0x0059B065`, as the dword is read again at `0x0059B100`. The
shown text is the row text followed by a space and the key in parentheses.

STATIC. Column 0 of `_text_error_type` is 1 at 30000 through 30002
(`xivl-client-data:docs/boot-select-and-error-rows.md`, "Stored values"). By
the message dialog types in
[zone link loss error rows](zone-link-loss-error.md#message-dialog-form), a
kind 3 message for 30002 takes the Ok form and its text is
`An error has occurred on the game server.` followed by ` (30002)`.

## The 0x0187 route object

STATIC. The route `0x004DC690 -> 0x00576390 -> 0x006C8340 -> 0x006C6B20`
builds its object through the constructor `0x006C5460`. The constructor
stores the vtable `0x00FD41E4`, whose RTTI name is
`.?AVPropertyUpdater@Group@Client@Script@Lua@Application@@`, and copies two
dwords of its fifth argument to `+0x88` and `+0x8C`. `0x006C6B20` takes the
name from record `+0x1C` and tests record `+0x18`.

STATIC. The `_getOccupancyGroup` string is at `0x00FD8574`, referenced from
`0x00756C59` in `0x00756B70`. The handler `0x00709C80` calls `0x00700680`
with 0, and the sibling `0x00709C90` with 1. `0x00700680` reads a pair of
dwords through `0x006BFD30` on the receiver data at `+0x68`, loads the
registry dword at `+0xE4` of the object reached through `0x00CC7510` and two
pointer loads, and looks the pair up through `0x006C2090` and `0x006C1510`
(`0x00700680..0x007006D7`).

The apply of this updater into the held group record, the pair it writes and
the registry the getter walks are in the
[group occupancy apply page](group-occupancy-apply.md).

## Open

- The classification of an asynchronous lobby loss other than the
  [idle close](lobby-connection-loss.md).
- Writers of `[this+0x24]` and `this+0x20` of the NetworkModule other than the
  constructor.
- The current text provider, receiver lifetime and physical Button admission
  for a presented ErrorDialogManager request.
- The external continuation after a BootupManager 15001 Button result. The
  checked
  [selector, command and busy-flag consumers](#selector-command-and-busy-flag-consumers)
  preserve this boundary.

## Reproduction

```text
ghidra disasm 0x006B3B1F -n 16
ghidra disasm 0x006A43A0 -n 24
ghidra disasm 0x004E1EB0 -n 48
ghidra disasm 0x006AE8DC -n 8
ghidra disasm 0x006B16EA -n 4
ghidra disasm 0x006A9660 -n 36
ghidra disasm 0x006A96B0 -n 30
ghidra disasm 0x0059B000 -n 110
ghidra disasm 0x0056FB00 -n 170
ghidra disasm 0x005705B0 -n 180
ghidra disasm 0x0056FDE0 -n 130
ghidra disasm 0x0056F190 -n 100
ghidra disasm 0x0056F2D0 -n 170
ghidra disasm 0x006A51C0 -n 25
ghidra disasm 0x006A4320 -n 18
ghidra disasm 0x006B2710 -n 100
ghidra disasm 0x006B2850 -n 4
ghidra disasm 0x006B0065 -n 8
ghidra disasm 0x006B03CC -n 10
ghidra disasm 0x006B0683 -n 5
ghidra disasm 0x006B1224 -n 7
ghidra disasm 0x006B0952 -n 8
ghidra disasm 0x004D8F70 -n 42
ghidra x-ref to 0x004D8F70
ghidra disasm 0x00561A8B -n 25
ghidra disasm 0x006C5460 -n 40
ghidra disasm 0x00700680 -n 50
ghidra x-ref to 0x006A43A0
ghidra find string "_getOccupancyGroup"
ghidra x-ref to 0x00FD8574
```

Read the strings at `0x00FA9E74`, `0x00FA9E88` and `0x00FA9E98`, and the RTTI
locator one dword before the vtable `0x00FD41E4`.
For the ErrorDialogManager route, also read the two form strings, result
names at `0x00FA61E0`, `0x00FA61F8` and `0x00FA6210`, the subtype tables
at `0x00FA6718` and `0x00FA6750`, BootupManager table `0x00FD25FC` and
selector cell `0x006B00F8`. Compare the Ghidra instruction bytes with the
mapped file ranges for the stated VAs before interpreting the dispatch.
For the continuation frontier, also read command cell `0x006B264C` and the
RTTI locator at `[0x00FA4C08-4]`, then its type descriptor name. Verify the
constructor's mode store and the shifted update offsets on the same B.
