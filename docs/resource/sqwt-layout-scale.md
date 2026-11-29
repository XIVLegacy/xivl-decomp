# Sqwt layout scale for the character creation windows

Sqwt scales a skin's layout minimum by the value that element virtual `+0xC8`
returns. For the character creation windows that value is 1. The conclusion is
INFERRED and has one unproved link, stated under
[Conclusion and its one link](#conclusion-and-its-one-link).

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Capstone 5.0.7 over file-backed PE sections
supplied the instructions, dword scans and `E8` and `E9` target scans. The
`ghidra` CLI on Ghidra 12.1.4 supplied the decompilation used to read
`0x00988D50`, `0x0098A8B0` and `0x006A61E0`. Class tables come from
`config/ffxivgame.vtable_slots.jsonl` (RVA plus base). The executable was not
run and no running value was read.

Tiers are STATIC (read from instructions or data), MEASURED (a scan of the
executable or of installed client files, with the stated reach) and INFERRED
(a stated join).

## Virtual dispatch

MEASURED. In the table catalog, 101 tables hold MeasureCore `0x0092B880` at
`+0x6C` or the size accessor `0x008E92C0` at `+0x9C`. At `+0xC8`, 96 of them
hold `0x0092B600` and five hold `0x009222A0`. No table in that set holds
anything else there. The `Button`, `Label`, `Canvas`, `StackPanel`, `Grid` and
`ContentPresenter` tables are among the 96. The five are:

| Table | Class |
| --- | --- |
| `0x0106A0BC` | `Sqwt::Window` |
| `0x0106934C` | `Sqwt::DesktopWindow` |
| `0x00F912E4` | `Application::Main::RaptureElementContainer` |
| `0x00FA5734` | `Application::Main::Menu::Common::FadeWindow` |
| `0x00FA6514` | `Application::Main::Menu::ErrorDialog::DummyModalWindow` |

STATIC. `0x0092B600` reads the logical parent at `+0x240`. With a parent it
jumps to the parent's `+0xC8`. Without one it returns the binary32 at
`0x012E035C`. `0x009222A0` returns the receiver's binary32 at `+0x3E4`, the
`SqwtLayoutScale` factor, times `0x012E035C`. It does not follow a parent. An
element therefore gets the global alone, or the global times the factor of the
first element on its parent chain that has one of the five tables. The result
for factors of 1 does not depend on the shape of that chain.

The neighbouring virtuals have the same split. `+0xC4` is `0x0092B5E0` or
`0x00922280` over the global at `0x012E0360`. `+0xCC` is `0x0092B620` or
`0x009222C0` over the global at `0x012E0364`.

## Global value

STATIC. Setter `0x00927C70` stores its first argument to `0x012E0360` at
`0x00927C74`, its second to `0x012E035C` at `0x00927C7E` and its third to
`0x012E0364` at `0x00927C88`. The file value of `0x012E035C` is
0.800000011920929.

MEASURED. A dword scan of the file finds five instruction operands that name
`0x012E035C`. They belong to the reads at `0x009222A7`, `0x0092B614`,
`0x0092FAD7` and `0x00927CA8` and to the one store at `0x00927C7E`. No dword in
the file equals an address from `0x012E0355` through `0x012E035B`. The `E8` and
`E9` scan finds two direct calls of `0x00927C70`, at `0x004D7BAE` and
`0x0091A0AA`. No dword in the file equals `0x00927C70`.

### Application initialization

STATIC. `0x004D7B98..0x004D7BAE` loads 1.0 with `fld1`, stores it to all three
argument slots and calls the setter. This code is in `0x004D7A60`. Every branch
from that entry to the call goes forward, none passes the call and no return
precedes it.

MEASURED. The only direct call of `0x004D7A60` is at `0x004D9277`, in
`0x004D9260`, which reaches it without a branch. The only direct call of
`0x004D9260` is at `0x004B3720`, in `0x004B2DF0`. The conditions inside
`0x004B2DF0` and its order against creation window construction were not
traced.

### Second setter caller

STATIC. `0x0091A070` is at `+0x50` of the `Sqwt::DesktopWindow` table
`0x0106934C` and the `RaptureElementContainer` table `0x00F912E4`. When its
first stack argument is nonzero, `0x0091A084..0x0091A0AA` calls the receiver's
own `+0xCC`, `+0xC8` and `+0xC4` and passes the three results to
`0x00927C70`. In both tables those are the receiver's `+0x3E4` factor times the
matching current global, and each result returns to the global it came from.
With a receiver factor of 1.0 the call therefore stores all three globals
unchanged.

MEASURED. The two table cells, `0x0106939C` and `0x00F91334`, are the only
dwords in the file that equal `0x0091A070`. The scan finds no direct call.

## Window factor

STATIC. Initializer `0x00F20D50` sets up info object `0x01357350` through
`0x0098B250` with the 19-entry descriptor array at `0x012E0310`, setter
`0x00925700` and getter `0x00922300`. Entry 17, at `0x012E0354`, is descriptor
`0x01357304`. Initializer `0x00F20D00` gives that descriptor the name literal
`0x01069DD0`, `SqwtLayoutScale`.

STATIC. All five classes under [Virtual dispatch](#virtual-dispatch) are built
through `Window` constructor `0x009246F0`. It installs table `0x0106A0BC`
itself. The `FadeWindow` constructor `0x0056A280` calls it at `0x0056A2AC`, the
`DummyModalWindow` constructor `0x0056EEC0` at `0x0056EEE8` and the
`DesktopWindow` constructor `0x0091B020` at `0x0091B050`. The
`RaptureElementContainer` constructor `0x004DBF40` calls `0x0091B020` at
`0x004DBF6D`. Each then installs its own table. No branch in `0x009246F0`
passes the factor initialization below.

STATIC. The traced uses of the holder at Window `+0x3E4` are:

| Site | Effect |
| --- | --- |
| Constructor `0x009246F0` | Initializes the holder with 1.0: `fld1` at `0x00924A24`, holder address at `0x00924A51`, value store at `0x00924A58`, descriptor push at `0x00924A5B`, call of `0x009C1FD0` at `0x00924A70`. |
| Typed setter `0x00924620` | Passes its float argument and the holder to scalar writer `0x009B9320`. |
| Second typed entry `0x00924660` | Passes the holder to `0x0097D900`. |
| Setter `0x00925700`, ordinal 17, arm `0x009259F9..0x00925A1A` | Passes text and the holder to `0x0098A8B0`. That helper resolves the text through `0x00916310`, converts it through `0x00988CD0` and calls `0x009B9320`. A pending resolution result returns without the scalar write. |
| Getter `0x00922300`, ordinal 17, arm at `0x009224A8` | Read only. `0x00988D50` formats the float as text. |

MEASURED. The dword operands that name descriptor `0x01357304` belong to the two
typed entries (`0x00924630`, `0x0092466C`), the constructor (`0x00924A5C`),
the ordinal 17 setter arm (`0x00925A01`) and the name initializer
(`0x00F20D06`). The one other dword equal to it is the array entry
`0x012E0354`. The only operand that names literal `0x01069DD0` is at
`0x00F20D01`. In `.text` from `0x00910000` up to `0x00940000`, a scan for an
immediate or displacement of `0x3E4` finds the three scale getter reads
(`0x00922281`, `0x009222A1`, `0x009222C1`) and five address computations
(`0x009224AD`, `0x0092463F`, `0x0092467F`, `0x00924A51`, `0x00925A14`). All
belong to the getters or to the rows above. That scan does not cover other
code ranges or an address formed another way.

MEASURED. The `E8` and `E9` scan finds one direct call of `0x00924620`, at
`0x006A630C`, and none of `0x00924660`. No dword in the file equals either
address. The one dword that equals setter `0x00925700` is the operand at
`0x00F20D61` in the registration above.

### Staffroll write

STATIC. `0x006A61E0` is at `+0x08` of
`Application::Main::Element::System::Phase::PhaseCredit` table `0x00FD0E54`.
Its form load arm runs with a nonzero dword at `+0x08` and a zero byte at
`+0x20`. It loads the path literal `0x00FD0CC8`,
`\system\common\Staffroll.form`, through `0x0096B8C0`. At `0x006A62B6` it
moves the result into the `XamlControlContainer` pointer holder at `+0x0C`,
whose pointer is at `+0x10`. At `0x006A62E0..0x006A62E3` it takes the dword at
`+0x2C` of that container. That is the receiver of the typed setter call at
`0x006A630C`. The value is the float at `+0x1AC` of the object at routine
object `+0x04`, times the binary64 0.0013888889225199819 at `0x00FD0E90`.

The receiver comes from the container that the same arm loaded. Which object
container `+0x2C` holds was not traced. That this write reaches neither a
creation window nor a receiver of `0x0091A070` is part of the link below.

### Installed markup

MEASURED. Under `client/sqwt` of an installed client whose `game.ver` reads
`2012.09.19.0001`, all 1142 `.form`, `.tpl`, `.skin` and `.style` files (620,
482, 20 and 20) were SQEX files. Each was decrypted with `tools/blowfish.py`
from `xivl-tools` and searched for `SqwtLayoutScale` as ASCII and UTF-16LE.
One contains it, `system/common/Staffroll.form`, whose root `Window` sets it to
`1`. That file is 972 bytes, SHA-256
`c8526b43b08595f9eed3e98c69c3d784b634eb871109c01695f64e170039fc78`. The decoded
document is 964 bytes, SHA-256
`47cd8fdfcfb02517dd06d02d0a95208d98c0f399a8f790e4e101b515465238bb`.

## Conclusion and its one link

INFERRED: the running layout scale that `+0xC8` returns to the elements of the
character creation windows is 1.

Unproved link: whenever those elements take their scale, the inputs of that
scale, namely the global at `0x012E035C` and the `+0x3E4` factor of any Window
that `+0xC8` or `0x0091A070` reads on the way to it, still hold the 1.0 that
the traced application initialization call and Window constructor put there.

The link is a statement about values that persist. The traced paths above give
those values. The scans do not show that nothing else replaces them, or that
initialization has run by then. These routes stay open inside the link:

- A store to the global or to a factor through a computed or secondary base
  address, or by a block copy. This includes a write through the holder address
  that the constructor passes to `0x009C1FD0`.
- A call of `0x00927C70`, `0x00924620` or `0x00924660` through a computed
  pointer.
- A by-name write that reaches the ordinal 17 setter arm from anything other
  than the four scanned file types. Script data, text composed at run time and
  other file types were not searched.
- The staffroll write. The receiver at container `+0x2C` was not identified.
- The startup conditions and order under
  [Application initialization](#application-initialization).

No Window instance on a creation element's parent chain was identified. The
link covers whichever Windows the two routines reach. No live client behaviour
was observed.

The result is about the creation windows. It does not establish the scale of
another window or at another time. Where a skin minimum uses this scale, see
[layout minimum](sqwt-number-input-button-frames.md#layout-minimum).

## Reproduction

1. Check the executable digest.
2. In the table catalog, select the tables with `0x0092B880` at slot 27 or
   `0x008E92C0` at slot 39 and group them by slot 50.
3. Disassemble `0x0092B5E0..0x0092B63B`, `0x00922280..0x009222D5`,
   `0x00927C70..0x00927CC0`, `0x004D7A60..0x004D7BB3`,
   `0x004D9260..0x004D927C`, `0x0091A070..0x0091A0B2`,
   `0x00922300..0x0092252C`, `0x00924620..0x0092468D`,
   `0x009246F0..0x00924A75`, `0x0091B020..0x0091B05D`,
   `0x004DBF40..0x004DBFB3`, `0x0056A280..0x0056A2E4`,
   `0x0056EEC0..0x0056EEFD`, `0x00925700..0x00925A23`,
   `0x006A6261..0x006A6311`, `0x00F20D00..0x00F20D23` and
   `0x00F20D50..0x00F20D88`. Read the 19 dwords at `0x012E0310`, the setter
   jump table at `0x00925A54` and the getter jump table at `0x009224E0`.
4. Repeat the dword scans, the `E8` and `E9` target scans and the `0x3E4` scan
   with the reach stated above.
5. Decompile `0x00988D50`, `0x0098A8B0` and `0x006A61E0`.
6. Repeat the installed markup search.
