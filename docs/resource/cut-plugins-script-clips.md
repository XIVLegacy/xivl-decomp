# Cut Plugins script-facing clips

This page records how the retail 1.23b client reads and runs eight engine
clip classes of the `SQEX::CDev::Engine::Cut::Plugins` namespace and the
`ScheduleActor` actor record that one of them drives: SendMessageClip,
GetNumberClip, GetStringClip, SelectSkipClip, FadeScreenClip, PushPopClip,
LoadClip and StartSubScheduleClip. EndSubScheduleClip and ScheduleActorClip
are included because they finish what StartSubScheduleClip starts. The class
names suggest a path to script or control flow. The instructions show that
none of them calls a Lua callback, and that the two message handlers of
SendMessageClip are empty.

D is the serialized clip record of the
[clip layout](cut-scheduler-clip-layout.md#clip-records), S is the scheduler
object and "ctx" is the context argument of slots 1 to 4. Offsets are relative
to D unless a row says otherwise. Values are little-endian. Begin, update, end
and phase rules are those of the
[clip timing page](cut-scheduler-clip-timing.md).

## Evidence

Addresses are VAs in retail 1.23b `ffxivgame.exe`, PE32 x86, image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
`llvm-objdump -d` in Intel syntax over that image supplied every instruction
cited. Python standard-library reads of the file-backed PE sections supplied
vtable cells, RTTI locator words, strings and constants, and two scans: a
scan of `.rdata` for dwords equal to a function address, and a scan of `.text`
for `E8` and `E9` branches to a function address. Class names come from the
[RTTI catalog](../../config/ffxivgame.rtti.json) and the
[vtable slot catalog](../../config/ffxivgame.vtable_slots.jsonl). These are
static observations without target execution. No byte checks for this page are
in a manifest.

STATIC means the cited instructions or tables show it. INFERRED means a name
or role fits the static facts but no instruction names it. UNPROVED means the
path was not followed or the scan cannot settle it.

## Verdict

| Claim | Tier |
| --- | --- |
| Each clip class has a one-slot table at object +8 and a primary table 12 bytes above it at object +0 | STATIC |
| SendMessageClip, GetNumberClip and GetStringClip share one record with an integer form and a string form selected by bit 0 of `u8(D+0x10)` | STATIC |
| SendMessageClip dispatches on every update to slot 42 or slot 43, and both are a bare return | STATIC |
| No other vtable in `.rdata` holds the SendMessageClip update, so no class replaces the empty handlers | STATIC for the scan, UNPROVED for a table built at run time |
| GetNumberClip stores its own first argument, or the length of its first string, as the clip value | STATIC |
| GetStringClip formats its first argument with `%d`, or copies its first string, or copies the actor record name when the string is `Name` | STATIC |
| SelectSkipClip stores `u8(D+0x10)` at S+`0xC4` | STATIC |
| CutSceneObject slot 49 (`0x00A03AC0`) reads S+`0xC4` and requests skip mode 2 when it is 2 and mode 1 otherwise | STATIC, the reader of the [skip state section](cut-scheduler-clip-timing.md#skip-state) |
| The input that calls CutSceneObject slot 49 | UNPROVED |
| FadeScreenClip evaluates four curve channels and passes them to slot 0 of the listener in holder slot 6 | STATIC |
| In a cut that listener is RaptureCutPostEffectListener and the call reaches the object at global `0x01365560` | STATIC for the manager wiring, INFERRED that no other holder is used |
| PushPopClip saves four actor values at begin through character listener slots 12, 14, 16 and 7 and writes them back in slot 3 through slots 13, 15, 17 and 8 | STATIC |
| LoadClip asks the listener in holder slot 10 to load a pack and holds phase 2 until the listener reports completion | STATIC |
| That listener is a CutPackListener | INFERRED from slot count and argument counts |
| StartSubScheduleClip builds a second scheduler inside a ScheduleActor record from resource index `s32(AD+0x20)` | STATIC |
| ScheduleActorClip steps that scheduler on each update while the record state words are both 2, and EndSubScheduleClip tears it down in slot 4 | STATIC |
| None of the classes on this page calls into Lua | STATIC for the slots read here, UNPROVED for the listener bodies not walked |
| None of these class names is in the [clip class census](cut-scheduler-clip-class-census.csv) of the `client/cut` tree | STATIC for the tracked table |

## Tables and registration

Each constructor stores two tables, as the
[payloads page](cut-scheduler-clip-payloads.md#objects-and-entry-points)
records for other classes. The RTTI locator word below the one-slot table
carries offset 8 and the one below the long table carries offset 0 (for
SendMessageClip the locators at `0x011A4364` and `0x011A4300`). The one-slot
table holds a destructor thunk that subtracts 8 from the receiver. Slot numbers
on this page index the primary table.

| Class | Table at +8 | Primary table | Slots | Object bytes | Constructor | Factory | Key literal |
| --- | --- | --- | ---: | ---: | --- | --- | --- |
| SendMessageClip | `0x01135900` | `0x0113590C` | 44 | `0x38` | `0x00DEC900` | `0x00A4E280` | `0x0109B6C4` |
| GetNumberClip | `0x01134C68` | `0x01134C74` | 44 | `0x38` | `0x00DE9E90` | `0x00A4DE20` | `0x0109B758` |
| GetStringClip | `0x01134D28` | `0x01134D34` | 44 | `0x58` | `0x00DE9FC0` | `0x00A4DE90` | `0x0109B748` |
| SelectSkipClip | `0x01137CA0` | `0x01137CAC` | 42 | `0x38` | `0x00DF25E0` | `0x00A4EE50` | `0x0109B500` |
| FadeScreenClip | `0x01135C30` | `0x01135C3C` | 42 | `0x58` | `0x00DED4E0` | `0x00A4E3D0` | `0x0109B694` |
| StartSubScheduleClip | `0x01135CF0` | `0x01135CFC` | 42 | `0x38` | `0x00DED8B0` | `0x00A4E440` | `0x0109B67C` |
| PushPopClip | `0x011362F0` | `0x011362FC` | 42 | `0x40` | `0x00DEEE70` | `0x00A4E670` | `0x0109B628` |
| LoadClip | `0x01134600` | `0x0113460C` | 42 | `0x58` | `0x00DE8560` | `0x00A4DC60` | `0x0109B784` |

The base registrar `0x00A4C2A0` inserts every key above with its factory
through `0x0063F710` (for example `0x00A4C655` to `0x00A4C665` for
SendMessageClip and `0x00A4C9D0` to `0x00A4C9E0` for SelectSkipClip). The
second routine that the
[CameraClip section](cut-scheduler-clip-layout.md#cameraclip) names inserts
GetNumberClip, GetStringClip, SendMessageClip and PushPopClip again into the
registry of the singleton returned by `0x00A65600` (`0x00A4CFA3`, `0x00A4CFCA`,
`0x00A4D0B4`, `0x00A4D150`). PushPopClip is inserted there a second time with
the same key and factory at `0x00A4D177`. A `.text` scan for the eight key
literal addresses finds no other reference, so no other registration that
uses these literals exists in the image.

`ScheduleActor` is an actor record class, not a clip. The registrar inserts
its key `0x01094254` with factory `0x00A4D850` through the actor registry call
`0x00A1FAC0` at `0x00A4C32D` to `0x00A4C339`, next to `LayoutActor`
(`0x0109B814`, `0x00A4D8D0`).

Slot 12 sets the phase word and slot 18 sets the abort bit, as the
[timing page](cut-scheduler-clip-timing.md#clip-start-and-end) records. "Owner"
is the listener holder at clip +`0x24`.

## Listener holder slots

The holder interface table is `ClipListenerHolder` `0x00FBDED8`
(`RaptureClipListenerHolder` `0x00FBEAAC`). Slot n returns the dword at
interface +`4 + 4n`, except that slot 10 returns +`0x30` and slot 11 returns
+`0x2C` (`0x008D5570` and the twelve getters after it in the table).

CDevSchedulerManager slot 3 fills the Rapture holder from the listener
instance object at manager +`0x10` (`0x006357E7` to `0x0063585B`). The three
slots used on this page receive these members:

| Holder slot | Vtable offset | Source member | Class created there |
| ---: | --- | --- | --- |
| 6 | `+0x18` | instances +`0x50` | RaptureCutPostEffectListener, vtable `0x00FBE974` stored by `0x0063DDC0` (`0x0063DDF5`), called at `0x0063E4EC` |
| 9 | `+0x24` | instances +`0x4C` | the character listener of the [utility clips page](cut-actor-utility-clips.md#classes) |
| 12 | `+0x30` | instances +`0x3C` | RaptureCutResourceListener, vtable `0x00FBEA34` stored by `0x0063E070` (`0x0063E0B3`), called at `0x0063E39C` |

Slot 10 (`+0x28`) receives instances +`0x30`. The instance destructor
`0x0063D9D0` releases that member through vtable +`0x18`, the last slot of a
seven-slot class (`0x0063DAE0` to `0x0063DAEE`). CutBGListener and
CutPackListener both have seven slots. LoadClip calls slots 0 and 2 with six
arguments and slots 1 and 3 with five, which matches the `ret 0x18` and
`ret 0x14` of CutPackListener (`0x00A07610`, `0x00A075B0`) and not
CutBGListener. INFERRED: holder slot 10 is the pack listener.

## Message record

SendMessageClip, GetNumberClip and GetStringClip read one layout. Slot 29 and
slot 8 are the same instructions in all three (`0x00DEC970` and `0x00DEC9E0`,
`0x00DE9F00` and `0x00DE9F70`).

| Offset | Width | Field |
| ---: | ---: | --- |
| `+0x10` | 1 | Flags. Bit 0 selects the string form. Bit 1 makes slot 8 return `0x7FFFFFFF` |
| `+0x14` | 4 | Integer form: first argument A |
| `+0x18` | 4 | Integer form: second argument B |
| `+0x1C` | 4 | Integer form: end tick returned by slot 8 |
| `+0x14` | `0x20` INFERRED | String form: first string, passed by address |
| `+0x34` | `0x20` INFERRED | String form: second string, passed by address |
| `+0x54` | 4 | String form: end tick returned by slot 8 |

Slot 29 returns D+`0x20` for the integer form and D+`0x58` for the string
form. The string width `0x20` is INFERRED from the gap between the two
addresses and from the 32 byte copy bound in GetStringClip. No instruction
read here tests a terminator inside the field.

## SendMessageClip

Slot 1 is the base begin `0x00A20F30`. Slot 2 (`0x00DEC990`) runs the base
update `0x00A20F90` and then, on every update call:

- with bit 0 set, calls its own slot 43 (vtable +`0xAC`) with the addresses
  D+`0x14` and D+`0x34`
- otherwise calls its own slot 42 (vtable +`0xA8`) with `u32(D+0x14)` and
  `u32(D+0x18)`

Slot 42 (`0x00DEC8E0`) and slot 43 (`0x00DEC8F0`) are each the single
instruction `ret 8`. The `.rdata` scan finds the update `0x00DEC990` and both
handlers only in the SendMessageClip table, so no class derived from it in
the image replaces them. The clip therefore sends nothing: it reaches no
listener, no Lua state and no network routine. Slots 3 and 4 are the base
methods. The clip sets no phase, so it ends by the slot 8 tick.

## GetNumberClip

Slot 1 (`0x00DE9F20`) runs the base begin and then dispatches once, with ctx as
a third argument, to slot 43 or slot 42 by the same bit 0 test. Slot 2 is the
base update.

- Slot 42 (`0x00DE9E60`) passes A to the base value setter `0x00A21110`, the
  slot 14 of the
  [clip value accessors](cut-track-gate-random-and-register-clips.md#clip-value-accessors).
  B and ctx are not read.
- Slot 43 (`0x00DE9E70`) counts the bytes of the first string up to its
  terminator and passes the count to the same setter. The second string and
  ctx are not read.

The value an `IfClip` condition would read from this class is therefore the
authored argument, truncated to 16 bits by the setter, or a string length. No
listener or script is asked. `LayGetNumberClip` (table `0x010A18C4`) holds the
same slot 1, 8, 29, 42 and 43 entries.

## GetStringClip

GetStringClip shares slot 1, 8 and 29 with GetNumberClip. Its constructor
calls the GetNumberClip constructor first. It keeps a 32 byte buffer at clip
+`0x38`.

- Slot 42 (`0x00DEA050`) calls `0x009D4F08` with the buffer, the literal `%d`
  at `0x00F6A2F0` and A. INFERRED: the callee is the C runtime `sprintf`.
- Slot 43 (`0x00DEA070`) compares five bytes of the first string with the
  literal `Name` at `0x00F690B0`, which includes the terminator. On a match it
  looks up the actor record of ordinal `u8(D+3)` through `0x00A1FFA0`, calls
  record slot 3 and copies at most `0x20` bytes of the result into the buffer
  through `0x009D5540`. Record slot 3 of the base actor classes
  (`0x00A20A20`) returns the address of the record data plus 4. Otherwise it
  copies at most `0x20` bytes of the first string itself. INFERRED: the copy
  routine is the C runtime `strncpy`, so a 32 byte source leaves the buffer
  unterminated.
- Slot 16 (`0x00DEA010`) returns the buffer address and slot 17
  (`0x00DEA020`) copies 32 bytes from its argument into the buffer.

The lookup result is not tested for null before the slot 3 call.

## SelectSkipClip

| Offset | Width | Field |
| ---: | ---: | --- |
| `+0x10` | 1 | Value stored at S+`0xC4`, zero-extended |

Slot 1 (`0x00DF2630`) runs the base begin and stores the value
(`0x00DF2641` to `0x00DF264D`). S is the result of `0x00A20070`, which
returns the dword at ctx +`0x0C`. Slot 0 is the class destructor, slot 29
returns D+`0x14` and every other slot is a base method. The scheduler
constructor stores 2 at S+`0xC4` (`0x00A1ED20`).

The reader is slot 49 of CutSceneObject (`0x00A03AC0`, table `0x010942E4`),
which the [skip state section](cut-scheduler-clip-timing.md#skip-state)
records. After its own slot 14 returns true it compares the dword at +`0xC4`
of the scheduler at its +8 with 2 (`0x00A03AD1`). On equality it jumps to the
mode 2 setter `0x00A1C620`, otherwise to the mode 1 setter `0x00A1C5E0`. So
the SelectSkipClip value selects which skip mode a slot 49 request stores at
S+`0xC8`: 2 gives mode 2 and any other value gives mode 1. A linear
disassembly of the scheduler code from `0x00A1B000` to `0x00A22000` shows the
constructor store as the only instruction with a displacement of `0xC4`, so
the scheduler's own methods do not read the value. S+`0xC8` is the skip mode
that
[StopSkipClip](cut-actor-utility-clips.md#stopskipclip) clears.

## FadeScreenClip

| Offset | Width | Field |
| ---: | ---: | --- |
| `+0x03` | 1 | Actor ordinal of the shared header, used for the listener call |
| `+0x10` | 4 | End tick, returned by slot 8 (`0x00DED470`) |
| `+0x14` | 2 | `u16` argument of the scheduler lookup `0x00A20090`, which returns an entry address |

Slot 29 returns D+`0x18`.

Slot 1 (`0x00DED670`) runs the base begin and clears clip +`0x38`, +`0x3C`,
+`0x40` and +`0x54`. It looks the entry up and, when the dword at +4 of the
object at S+`0x50` is nonzero, calls slot 9 of that +4 object and keeps the
result at clip +`0x54`. It then opens a curve resource through `0x00A2D1B0` with the
type literal `fcr` at `0x01135368` and keeps it at clip +`0x38`. Through the
object at +`0x54` of that resource it looks up the group names `Color`
(`0x01095A88`) and `Alpha` (`0x01135CE4`) and keeps the two groups at clip
+`0x3C` and +`0x40`. Routine `0x00810FE0` then takes channels `tx`, `ty` and
`tz` of the `Color` group and channel `tx` of the `Alpha` group (name pointers
at `0x01097E24`, `0x01097E28`, `0x01097E2C`) into clip +`0x44` to +`0x50`.
The curve resource, the two groups and the four channels are not tested for
null on this path.

Slot 2 (`0x00DED7D0`) runs the base update, divides the elapsed ticks of slot
9 by the result of `0x00A1FFC0` as doubles and passes the quotient as a float
to `0x00DED5B0`. The same division feeds the curve of
[RaptureMovePosClip](cut-actor-utility-clips.md#rapturemoveposclip), where the
divisor is the ticks per frame. That routine asks owner slot 6 for a listener
and returns when it is null. Otherwise it evaluates the four channels through
their virtual +`0x0C` and calls listener slot 0 with the clip, the actor
record of ordinal `u8(D+3)` and the address of the four floats in the order
`Color` tx, ty, tz, `Alpha` tx.

Slot 3 (`0x00DED540`) runs the base method and, when owner slot 6 returns a
listener, calls the same listener slot with four zero floats. Slot 4
(`0x00DED480`) runs the base method, deletes the curve resource and passes the
value at clip +`0x54` to slot 10 of the same +4 object.

With the Rapture holder, listener slot 0 is `0x00A097E0` in both
`CutPostEffectListener` and `RaptureCutPostEffectListener`. It ignores the
clip and the actor record and calls `0x00A59F70` on the object at the global
`0x01365560` with the float address. That routine calls `0x00A59960` on the
same object with the address of a copy of the object's first 16 bytes, the
float address and a zero. `0x00A59960` returns without a write when object
byte +`0x3A` is zero. With the zero argument it otherwise copies the four
floats to object +0, +`0x10` and +`0x20`, stores zero floats at +`0x30` and
+`0x34`, clears bytes +`0x38` and +`0x39` and sets byte +`0x3B`. The same
global object receives the fade of the
[plane fade scene record](plane-fade-scene-record.md#fade-object), which owns the
fields, the enable byte +`0x3A` and the draw. The four floats are the colour of
a full target quad, applied without a transition time, and the fourth is its
alpha. INFERRED: the first three are red, green and blue in that order. The
actor ordinal has no effect on this route.

## PushPopClip

| Offset | Width | Field |
| ---: | ---: | --- |
| `+0x03` | 1 | Actor ordinal |
| `+0x10` | 4 | End tick, returned by slot 8 (`0x00DEEFB0`) |
| `+0x14` | 1 | Nonzero sets phase 2 at begin |

Slot 29 returns D+`0x18`. The constructor allocates a `PushPopActorInfo`
of `0x50` bytes (vtable `0x011362E8`) at clip +`0x38` and clears the saved
flag at clip +`0x3C`.

Slot 1 (`0x00DEEFC0`), in order:

1. Runs the base begin and clears the saved flag.
2. Takes the character listener from owner slot 9. A null listener logs the
   literal at `0x011363A8` (ASCII part `[WARNING]PushPopClip:` and
   `ICutCharacterListener`) and calls slot 18 with 1.
3. Looks up the actor record of ordinal `u8(D+3)`. When record slot 7 is
   false it logs the literal at `0x0113608C` with the record slot 3 name and
   calls slot 18 with 1.
4. With `u8(D+0x14)` nonzero it calls slot 12 with 2.
5. `0x00DEF1B0` stores the 16 byte results of listener slots 12, 14 and 16 at
   info +`0x10`, +`0x20` and +`0x30` and the byte result of listener slot 7 at
   info +`0x40`. Each call receives the clip and the record.
6. Sets the saved flag.

Slot 3 (`0x00DEF100`) runs the base method. When the saved flag is set, the
listener is nonnull and record slot 7 is true, `0x00DEF2A0` calls listener
slot 13 with info +`0x10` and a trailing 1, slot 15 with info +`0x20`, slot 17
with info +`0x30` and slot 8 with the saved byte. Slot 4 (`0x00DEEE60`) is a
jump to the base method.

The [utility clips page](cut-actor-utility-clips.md#rapturemoveposclip)
identifies listener slots 12, 14 and 16 as the actor's position, rotation and
scale getters and slots 13, 15 and 17 as their setters. Listener slot 7
(`0x00A07CA0`) returns the result of virtual +`0xAC` of the record's bound
actor and slot 8 (`0x00A07CE0`) passes its argument to virtual +`0xA8` of that
actor. What that actor byte is was not traced.

With `u8(D+0x14)` nonzero the clip does not end by its duration, since phase 2
blocks that test. None of its slots writes the phase again, so the slot 3
restore then waits for a path that ends a phase 2 clip. The
[timing page](cut-scheduler-clip-timing.md#end) records two: the abort bit and
the mode 1 skip.

## LoadClip

| Offset | Width | Field |
| ---: | ---: | --- |
| `+0x03` | 1 | Actor ordinal, passed to the listener as a record |
| `+0x10` | 2 | `u16` pack id, used when bit 0 of `+0x12` is clear |
| `+0x12` | 1 | Bit 0 selects the name form |
| `+0x14` | `0x10` INFERRED | Name form: passed to the listener by address. The clip reads it only as a `%s` argument of the failure log. The width is the gap to `+0x24` |
| `+0x24` | | Name form: terminated string, copied into the `std::string` at clip +`0x38` |

Slot 29 returns D+`0x34`. Slot 8 is the base method, so the duration is 0.
R is the scheduler resource reference returned by `0x00A20040`
(`ResourceReference`, table `0x01098604`).

Slot 1 (`0x00DE8650`) runs the base begin, clears the done byte at clip
+`0x54` and takes the listener from owner slot 10. A null listener returns
with no phase write.

- Name form: it calls listener slot 0 with the clip, the actor record, R,
  D+`0x14`, the string and the result of R slot 8 (`0x00DE875D` to
  `0x00DE8783`).
- Id form: `0x00A27800` on R turns the pack id into a name in the same
  `std::string`. A failure logs the literal at `0x0113451C` (ASCII part
  `[ERROR][LoadClip]` and `PackID`, then `(=%d)`) and returns. Otherwise it
  calls listener slot 1 with the clip, the record, R, the name and the result
  of R slot 8 (`0x00DE8889` to `0x00DE88AB`).

A true result calls slot 12 with 2. A false result logs the literal at
`0x011346EC` (name form, with D+`0x14` and the string as two `%s` arguments)
or `0x011346B4` (id form, with the name), whose ASCII part is
`[ERROR][LoadClip]` and `LoadPack`, and writes no phase.

Slot 2 (`0x00DE8430`) runs the base update and returns when the done byte is
1. A null listener calls slot 12 with 0. Otherwise it calls listener slot 2
(name form) or slot 3 (id form) with the same arguments as the begin call.
A result of 1 calls slot 12 with 0 and sets the done byte. Slot 3
(`0x00DE8420`) is a jump to the base method, so the clip unloads nothing.

`CutPackListener` slots 0 and 1 (`0x00A07610`, `0x00A075B0`) forward the name
and the last argument to slot 0 of the object at +`0x0C` of the object at
R+4. Its slots 2 and 3 (`0x00A07630`, `0x00A075D0`) forward the same two
arguments to slot 2 of that object. That loader is untraced. Whether holder
slot 10 holds this class is INFERRED, as the
[holder section](#listener-holder-slots) states.

## ScheduleActor

`ScheduleActor` (table `0x01133C14`, 24 slots, `0xA0` bytes, constructor
`0x00DE7410`) derives from `BaseActorImpl<SCHEDULE_ACTOR_DATA>` (table
`0x01133BAC`) and `ActorBase` (`0x01097DC4`). Its table differs from those
two only in slot 0, the destructor entry `0x00DE7A80`. AD is the record
data pointer at object +4.

| Slot | Method | Result |
| ---: | --- | --- |
| 3 | `0x00A20A20` | AD+4, the name |
| 4 | `0x00A20A30` | `u8(AD+2)` |
| 5, 6 | `0x00A20BD0`, `0x00A20B00` | add to and remove from the pointer vector at object +`0x0C` |
| 7 | `0x00622EC0` | slot 23 result is nonnull |
| 8 | `0x00A20A40` | bit 0 of `u8(AD+0x14)` is clear |
| 9 | `0x00A20A50` | bit 1 of `u8(AD+0x14)` |
| 10 | `0x00A20A60` | `u8(AD+0x15)` |
| 11 | `0x00A20A70` | `u16(AD+0x16)` |
| 12 | `0x00A20A80` | `u8(AD+3)` |
| 13 | `0x00A20A90` | `u32(AD+0x18)` |
| 16, 18 | `0x00622ED0` | writes four zero floats |
| 20 | `0x00622F10` | writes four floats of 1.0 (`0x00F54F70`) |
| 23 | `0x00AB7340` | null |

Slots 14, 15, 17, 19 and 21 are a bare `ret 4` and slots 1, 2 and 22 return
1. Slot 23 is the bound actor getter of the
[actor binding section](cut-scheduler-clip-layout.md#actor-binding), so a
ScheduleActor never has a bound actor and its slot 7 is always false.

Fields the class adds:

| Location | Field |
| --- | --- |
| `s32(AD+0x20)` | resource index of the sub scheduler |
| `u8(AD+0x24)` | nonzero enables the actor map |
| `u8(AD+0x25 + i)` | outer actor ordinal for the i-th `ProxyActor` of the sub scheduler, `0xFF` for none |
| object +`0x60` | state: 0 from the constructor and the stop routine, 2 from the start routine, 3 from the step routine |
| object +`0x64` | 0 from the constructor, set to 2 with the state by the start routine |
| object +`0x68` | the sub scheduler |
| object +`0x6C` | the outer scheduler S |
| object +`0x70` | embedded object with vtable `0x010942E4` (CutSceneObject in the catalog), built by `0x00A05000` |

### Start

`0x00DE7630` starts the sub scheduler. Its assertion strings name it
`SQEX::CDev::Engine::Cut::Plugins::ScheduleActor::OnEnter` (`0x01133C98`,
file `.\ScheduleActor.cpp` at `0x01133C84`). Its arguments are the clip, the
owner and ctx. STATIC, in order:

1. It clears object +`0x60`, +`0x64` and +`0x6C` and deletes a sub scheduler
   that is still present, after calling its slot 11.
2. A negative `s32(AD+0x20)` logs the literal at `0x01133CD4` (ASCII part
   `[WARNING][ScheduleActor]`, `Resource` and `index=%d`) and returns.
3. It takes the listener from owner slot 12 and the resource reference R from
   S+`0x74`. R slot 4 and R slot 3 turn the index into a data word and a
   16 byte name, as in the
   [resource index and name table](cut-scheduler-clip-layout.md#resource-index-and-name-table).
4. It calls listener slot 2 with the clip, this record, R, the name and the
   data word. A null result raises the assertion `pDagNode != 0` at line
   `0x58`. With the Rapture holder the slot is `0x00832F30` of
   RaptureCutResourceListener, whose body was not walked.
5. It builds a scheduler from that node through `0x00A25E80` and
   `0x00A26640` and stores it at object +`0x68`. It sets bit 6 of the byte at
   +`0x90` of the new scheduler and stores 2 at its +`0x88`.
6. With `u8(AD+0x24)` above 0 it walks the new scheduler's actor records of
   class `ProxyActor` (key at `0x010949AC`). For the i-th one with
   `u8(AD+0x25 + i)` not `0xFF` it calls virtual +`0x68` of that record with
   the outer actor record of that ordinal (`0x00DE7880` to `0x00DE78A7`).
   INFERRED: this binds a proxy of the sub scheduler to an actor of the outer
   one. The byte at `AD+0x24` gates the walk and does not bound it.
7. It stores the new scheduler at +8 of the embedded object at +`0x70`
   (`0x00A03C00`) and that object at +`0xB8` of the new scheduler. It stores S
   at object +`0x6C`. It then walks the collection at +`0x10` of the object at
   S+`0xB8` (iterator built by `0x00A1E0A0`) and passes each element to
   `0x00A1BC60` on the new scheduler, which forwards it to virtual +`0xEC` of
   the object at +`0xB8` of that scheduler. What the elements are was not
   traced.
8. It stores 2 at object +`0x60` and +`0x64`, passes the embedded object and
   a `ScheduleDataTransfer` (vtable `0x01096E30`) that carries S+`0xF0` and
   `u32(S+0x1B4)` to `0x00A1BF60` on the new scheduler, and copies the 16
   bytes at S+`0x20` and at S+`0x10`, the origin vectors of the
   [RaptureMovePosClip section](cut-actor-utility-clips.md#rapturemoveposclip),
   into the new scheduler through `0x00A1CE70` and `0x00A1CE20`. S+`0xF0` is the object
   the
   [register clips](cut-track-gate-random-and-register-clips.md#register-clips)
   read, so the sub scheduler is handed the outer registers.

### Step and stop

`0x00DE75C0` calls `0x00A1F3C0`, the update routine of the
[timing page](cut-scheduler-clip-timing.md#mode-1), on the sub scheduler and
then stores 3 at object +`0x60` when the dword at +`0x8C` of the sub scheduler
is 4.
`0x00A1F3C0` logs the literal at `0x01097AB0` (`[WARNING][Scheduler]
resourceData == NULL -> Cann't run Execute()`) when S+`0x50` is null.
Otherwise it calls scheduler slot 20 at `0x00A1F421` and continues with calls
that were not read here.

`0x00DE75F0` calls `0x00A1BCB0` on the sub scheduler without a null test.
When the sub scheduler is nonnull it then calls its slot 11, deletes it and
clears object +`0x68`. It stores 0 at +`0x60` on both paths and leaves +`0x64`
unchanged.

## Sub schedule clips

All three clips have no class fields and slot 29 returns D+`0x10`. Each names
its ScheduleActor by `u8(D+3)` through `0x00A1FFA0`. None tests the lookup
result for null or checks that the record is a ScheduleActor before reading
object +`0x60`.

| Class | Primary table | Constructor | Overrides |
| --- | --- | --- | --- |
| StartSubScheduleClip | `0x01135CFC` | `0x00DED8B0` | slot 1 `0x00DED870` |
| EndSubScheduleClip | `0x01135DB4` | `0x00DED970` | slot 4 `0x00DED930` |
| ScheduleActorClip | `0x01135E6C` | `0x00DEDA80` | slot 1 `0x00DED9C0`, slot 2 `0x00DED9E0`, slot 4 `0x00DEDA40` |

- StartSubScheduleClip slot 1 runs the base begin and calls the start routine
  `0x00DE7630` with the clip, the owner and ctx when the record state is 0. A
  record that is already running is left alone. The clip has a base slot 8, so
  its duration is 0, and it does not step or stop the sub scheduler.
- ScheduleActorClip slot 1 runs the base begin and calls slot 12 with 2.
  Slot 2 runs the base update, calls the step routine when object +`0x60` and
  +`0x64` are both 2, and calls the stop routine when the state is then 3.
  Slot 4 runs the base method and calls the stop routine when the state is
  not 0. None of its slots sets the phase back to 0.
- EndSubScheduleClip keeps the base begin and update. Its slot 4 runs the base
  method and calls the stop routine when the state is not 0. The stop
  therefore happens when the clip ends, not when it begins.

The `.text` branch scan finds the start routine called only from
StartSubScheduleClip slot 1 (`0x00DED8A3`), the step routine only from
ScheduleActorClip slot 2 (`0x00DEDA1A`) and the stop routine only from the
three sites above (`0x00DED95D`, `0x00DEDA2E`, `0x00DEDA6D`). The `.rdata` and
`.data` scan finds no cell that holds any of the three addresses. The sub
scheduler is therefore stepped only while a ScheduleActorClip for the same
actor ordinal is updating.

## Open

- The input that calls CutSceneObject slot 49, which is the only reader of
  the SelectSkipClip value found.
- Whether any object replaces SendMessageClip slots 42 and 43 through a table
  that is not a static `.rdata` vtable.
- The callers of GetStringClip slots 16 and 17. `GetStringRegisterClip` is a
  candidate and is untraced.
- The body of RaptureCutResourceListener slot 2 (`0x00832F30`), which supplies
  the sub scheduler node, and the scheduler builder calls `0x00A25E80` and
  `0x00A26640`.
- The pack loader behind `CutPackListener`, the completion test behind its
  slots 2 and 3, the code that stores the listener instance member +`0x30`,
  and the meaning of the bytes at LoadClip D+`0x14`, which the failure log
  formats as a string.
- The actor virtuals +`0xAC` and +`0xA8` that PushPopClip saves and restores
  through character listener slots 7 and 8.
- The order of red, green and blue in the first three floats that
  `0x00A59960` stores, and the format of the `fcr` curve resource.
- The role of the embedded object at ScheduleActor +`0x70` and of
  `0x00A1BF60`, and the identity of the elements that the start routine
  passes to `0x00A1BC60`.
- The registration of `EndSubScheduleClip` (key `0x0109B668`) and
  `ScheduleActorClip` (key `0x0109B654`), which was not read.
- Whether any scheduler outside `client/cut`, such as the character banks
  under `client/chara`, holds a record of one of these classes. The tracked
  census covers `client/cut` only.
- `UnloadClip` (key `0x0109B790`) was not read.
