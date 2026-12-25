# Sqwt desktop relative source

`{Binding RelativeSource={RelativeSource Desktop}}` writes the dword at
`0x01356E10` into the binding source slot. The constructor of the
`Sqwt::DesktopWindow` object stores `this` in that dword and its destructor
clears it, and the cross-reference query lists no other write, so the dword
reads as that one object or zero (INFERRED, see "What follows").

This page records the writers of that dword, what they establish and how a
binding with that source attaches. It does not establish what an
`ExecuteCommandAction` does with the desktop as its command target, or which of
the dword's readers matter to a form.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | `ghidra-cli 0.2.2` cross-reference query of the dword, disassembly and decompilation as a lead |

All addresses are VA. Subtract `0x00400000` for RVA. Executable size and
SHA-256 were checked before the observations. Every instruction-level claim
was read from the disassembly. This was static analysis, without client
execution.

Evidence labels used below:

- STATIC: read directly from instructions or data at the cited address.
- INFERRED: a reading that joins static facts with a convention. The join is
  stated.
- UNKNOWN: not established.

## The arm

The `RelativeSource` arm of the `{Binding` pre-parser `0x00911890` takes the
token `Desktop` (`0x0106837C`) and writes the dword at `0x01356E10` into the
source slot, at `0x00911C5A` then `0x00911C60..0x00911C64`
([Sqwt binding source arms](sqwt-binding-source-arms.md#pre-parser-arms)).
STATIC.

## Writers of the dword

A cross-reference query of `0x01356E10` returns 114 references. Two are writes.

| Function | Write | Role |
|---|---|---|
| `0x0091B020` | `MOV dword ptr [0x01356E10],ESI` at `0x0091B2F3` | Constructor. `ESI` is the incoming `ECX` (`MOV ESI,ECX` at `0x0091B04A`), the object under construction. The function stores the `Sqwt::DesktopWindow` vtable at object `+0`, `+0xB4` and `+0x194` before the write. The dword at `0x013597F8` receives the same value at `0x0091B2F9`. |
| `0x0091AE80` | `MOV dword ptr [0x01356E10],EBX` at `0x0091AEFD` | Destructor. `EBX` is zero from `XOR EBX,EBX` at `0x0091AEFB`. The function stores the `Sqwt::DesktopWindow` vtable at the same three offsets on entry and clears `0x013597F8` at `0x0091AF03`. |

The constructor has one caller, `0x004DBF40` (`0x004DBF6D`). STATIC for all rows.

The three vtables the constructor stores are the `Sqwt::DesktopWindow` ones:

| Object offset | Store | Vtable | RTTI locator |
|---|---|---|---|
| `+0` | `0x0091B055` | `0x0106934C` | `0x01178D68` |
| `+0xB4` | `0x0091B061` | `0x01069224` | `0x01178D7C` |
| `+0x194` | `0x0091B068` | `0x01069210` | `0x01178D90` |

Each locator, read at the dword before its vtable, carries the matching
offset field (`0`, `0xB4`, `0x194`) and names the type descriptor
`0x01269DFC`, whose name at `0x01269E04` is `.?AVDesktopWindow@Sqwt@@`. STATIC.

The other 112 references read the dword. They are not traced here, so UNKNOWN
is the state of what each reader does with the pointer.

## What follows

INFERRED. A `Desktop` source names the one live `DesktopWindow` object, and
names nothing while the window does not exist. The join is the two writers
above and the absence of a third listed write, which makes the dword either the
object or zero. An indirect write through a computed pointer is not excluded by
the query. A binding that names it is not an element of the form that holds it, so it
cannot resolve by an element name or a template part.

STATIC. While the dword is nonzero, a `Desktop` binding with no `Path` resolves
at construction, at `0x009127EC`. A binding with neither `Path` nor `XPath` has
no source property. When it is activated in any mode but `OneWayToSource`, it
writes the handle text of the desktop object to its target, at
`0x00999A23..0x00999A67`. The general rules are in
[attachment](sqwt-binding-core.md#attachment-and-first-transfer) and
[missing path](sqwt-binding-core.md#missing-source-and-missing-path).

## Surviving gaps

- The route of a concrete `ExecuteCommandAction` target attribute into the
  generic setter `0x00912850` (the same gap as the binding source arms page).
- What a command raised on the desktop reaches: the `common/Desktop.tpl`
  `DesktopWindow` template holds sound triggers only, and among the installed
  forms and templates read, the `RaptureCommands.ShowHelp` and
  `RaptureCommands.CloseHelp` commands are named by `widget/PopupHelpWidget.tpl`
  alone. The executable also holds both names as strings used by native code, a lead for this gap. The
  string `RaptureCommands.ShowHelp` at `0x00FA871C` is referenced as data from
  `FUN_00F0F550` at `0x00F0F579`, and `RaptureCommands.CloseHelp` at `0x00FA8738`
  from `FUN_00F0F5D0` at `0x00F0F5F9`. STATIC for the references. What either
  function does with the name is UNKNOWN.
