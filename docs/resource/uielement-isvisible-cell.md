# UIElement IsVisible cell at +0x135

Byte `+0x135` of a UIElement holds the IsVisible property cell. Bit 0 of it is
the effective value that the container step of
[PartyRootWidget edit-state entry](../net/party-root-edit-state-entry.md#per-frame-step)
tests on the root of a form, and the value the hide routine of
[Sqwt Anime property](sqwt-anime-property.md#show-and-hide-routines) tests before
it raises Hiding. This page records the bits of the cell, every store to it, and
the state of a Window across Show and Hide.

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI disassembly and cross references, plus one linear
disassembly of the whole `.text` section searched for displacement `0x135` and for
calls of the cell routines. The markup of `widget/IgnoreListWidget.form` was read
with `xivl extract-resource --as sqwt`. No client ran. Tiers are STATIC
(instructions or data), MEASURED (retail capture), INFERRED and UNKNOWN. E is the
UIElement.

## Cell layout

STATIC. The IsVisible descriptor is `0x013593D8` (ordinal 7, metadata flags `0x30`
stored at `0x013593F0` by the initializer `0x00F22A00`). The UIElement constructor
`0x0093C750` builds the cell at E `+0x135` through `0x0093DBD0`
(`0x0093C80E`), passing the default `false`. The constructor writes:

| Bit | Value built by `0x0093DBD0` | Role as read from `0x0093E120` |
| --- | --- | --- |
| 0 | default (0) | Effective value. It is bit 5 AND bit 6 (`0x0093E19D..0x0093E1CD`) |
| 1 | descriptor flag bit 5, so 1 | Set by every admitted write. Gates a mode 1 write |
| 2 | descriptor flag bit 7, so 0 | When set, a mode 0 write is refused |
| 3 | 0 | Set when a write changes the effective value |
| 5 | 1 | The mode 0 value (the local value) |
| 6 | default (0) | The mode 1 value (the inherited value) |
| 7 | 0 | Deferred write marker, set by `0x0093E350` when the resolver answers the sentinel `0x01356DA8` |

So a new element holds `0x22`: local true, inherited false, effective false.

STATIC, the setter `0x0093E120` takes the value pointer, the owner, the callback
`0x0093B700`, the descriptor, a mode and a notify flag. With bit 2 clear a mode 0
write always passes and a mode 1 write passes only while bit 1 is set. A passing
mode 0 write stores the value into bit 5 and a mode 1 write into bit 6
(`0x0093E174..0x0093E19B`). When the effective bit changes the setter sets bit 3,
stores the new bit 0 and, with the notify flag, calls `0x0093DF70`
(`0x0093E1C0..0x0093E1EB`). The getter cell `0x0093A36C` selects `0x0093A285` and
`0x0093E100`, which return bit 0.

## Stores

STATIC. Every store to byte `+0x135` goes through the cell routines. A scan of
`.text` for the displacement finds the two address computations that start the
routines, `0x0093C80E` (construction) and `0x0093D1BE` and `0x0093A3CF`
(writes). The rest are reads.

| Writer | Mode | Value |
| --- | --- | --- |
| Visibility change callback arm `0x0093B7E0` through `0x0093A3B0` (`0x0093B7F8`) | 0 | `Visibility` byte at E `+0x158` equals 2 (`CMP` at `0x0093B7E0`, `SETZ` at `0x0093B7E8`, with EBX 2 from `0x0093B734`) |
| DesktopWindow constructor `0x0091B020` (`0x0091B273`) | 1 | true |
| Property engine setter cell `0x0093D33C` through `0x0093D1A3` and `0x0093E350` | the engine flag | the engine value. The walk `0x00912AC0` submits the parent value with flag 1 to each child it enumerates when the changed descriptor has metadata mask `0x10` (`0x00912B6E..0x00912BC8`) |
| `0x0088C494` in `0x0088C240`, `0x008D6294` in `0x008D6170` | both seen | other elements, not traced |

The Visibility descriptor is `0x013596BC`. Its cell is built at `0x0093C8AE` with
a default operand that points at the byte `0x0093C8AA` fills with 2, so a new
element is Visible (`MOV BL,2` at `0x0093C853`). The markup root of
`Window_IgnoreListWidget` declares no `Visibility`, so its Visibility stays 2 until
a hide.

## State of a Window

STATIC. For a Window root E, bit 0 is true exactly when its local bit 5 and its
inherited bit 6 are both true.

- Hide. The hide routine `0x00921F30` raises Hiding only while bit 0 is set. Its
  Hidden write changes Visibility, the callback arm stores local false, bit 0
  falls and bit 3 is set. The per frame step then sees bit 0 clear and re-arms the
  entry.
- Show again. The Visible write stores local true. Bit 0 rises again when bit 6
  is still true, which nothing in the Hide path clears.
- Bit 6 changes only through a mode 1 write. For a parent whose own value changes
  the walk submits it to the children it enumerates. INFERRED: a Window is among
  the children of the Desktop, so a Desktop whose value falls clears bit 6 of its
  Windows and the value rising sets it again.

MEASURED. The retail captures `friendlist_search.pcapng` and
`invite_join_party.pcapng` of `xivl-captures` hold the serverbound Map `0x01CF`,
which only the window step of the Friend List entry sends first
([rapture walk gate state](../net/rapture-walk-gate-state.md#what-a-retail-session-shows)).
In those sessions the root of `Window_AddressListWidget` therefore had bit 0 set
after the window was shown.

## Not established

- Which call writes the first mode 1 value into bit 6 of a Window that has just
  been attached to the Desktop (the Show routine inserts it at `0x00925AFD` before
  it writes Visibility). The DesktopWindow constructor writes its own bit 6, and
  the walk covers later changes of a parent, but the push of an existing parent
  value to a new child was not found. The capture above shows the rise happens.
- The Visibility default is read from a stack byte, not from stored data.
- Writers `0x0088C494` and `0x008D6294` were not read.

## Reproduction

1. Check the executable digest.
2. Disassemble `0x0093DBD0`, `0x0093E120`, `0x0093E350`, `0x0093E100`,
   `0x0093A3B0`, `0x0093B700..0x0093B7FD`, `0x0093C750` from `0x0093C80E` to
   `0x0093C8BF`, `0x0091B020` around `0x0091B25E..0x0091B273` and `0x00F22A00`.
3. Disassemble the whole `.text` section and search for displacement `0x135`.
4. List cross references to `0x013593D8` and `0x0093A3B0`.
5. Read `widget/IgnoreListWidget.form` with `xivl extract-resource --as sqwt`.
