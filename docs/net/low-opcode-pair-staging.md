# Map low-opcode pair staging

Map clientbound game-message opcodes `0x0008..0x000B` append (u32 value,
u8 flag) pairs to one vector in `RaptureElementContainer`. Opcode `0x0006`
empties it. Opcode `0x0007` consumes it: the values are element keys to
keep. The `0x0007` arm deletes the other elements, apart from those its own
guards preserve, then empties the vector. For a listed element that has an
actor implementation holder, the flag, zero or nonzero, goes to the shadow
flag slot of that implementation. STATIC.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, image base `0x00400000`, size
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
REA 6.4.0 with Ghidra 12.1.3 supplied bounded byte reads and helper extents.
Python 3.12, pefile 2024.8.26 and Capstone 5.0.7 x86-32 checked original
file backing, byte equality and complete instruction decoding of the ranges
under [Reproduction](#reproduction-and-boundary). The owner binding, drain,
storage helper and `0x000F` sections use ghidra-cli queries, decoded
instruction windows of the same executable and byte scans of its sections.

The [receive table](receive-dispatch-ranges.md) owns the opcode-to-case
mapping. The packet base below is the game-message header, whose opcode
word is at `+2`. Application offsets subtract its 16-byte prefix. These
are game-message opcodes, distinct from an outer subpacket type with the
same integer.

## Consumed fields

With stable packet bytes and normal helper returns, the cases consume these
fields:

| Map clientbound opcode | Count | Application u32 value i | Application u8 flag i | Read extent |
| --- | --- | --- | --- | --- |
| `0x0006` | none | none | none | No packet byte. |
| `0x0007` | none | none | none | No packet byte. |
| `0x0008` | u8 at `+0`, reloaded after each append | `+4+4*i` | `+0x24+i` | For nonzero n, at least `max(4+4*n,0x24+n)` bytes. No array read for zero. |
| `0x0009` | Literal 16 | `+4*i` | `+0x40+i` | 80 application bytes. |
| `0x000A` | Literal 32 | `+4*i` | `+0x80+i` | 160 application bytes. |
| `0x000B` | Literal 64 | `+4*i` | `+0x100+i` | 320 application bytes. |

The case entries are `0x004DC7D6` (`0x0006`), `0x004DC8DC` (`0x0007`),
`0x004DC7E6` (`0x0008`), `0x004DC82D` (`0x0009`), `0x004DC869` (`0x000A`)
and `0x004DC89D` (`0x000B`). Each loop supplies a local pair whose u32 is at
`+0` and u8 flag at `+4` to `0x0081F090`. Neither the cases nor that helper
impose a packet-length bound. The fixed loops always attempt their literal
count under normal returns, so zero-filled slots are staged as value 0. No
byte swap occurs in the field loads.

The `0x0008` loop tests and reloads only the byte at application `+0`.
It has no local limit of 8 or 11. Its value and flag regions overlap for
counts above 8, which is not evidence of a supported larger wire capacity.
The three bytes after the count are not consumed by this case. The read
extents above are native requirements, not observed packet sizes or server
validation policy.

These cases do not use the sub-event source key. The dispatcher drops every
opcode except `0x0004` while container byte `+0x54B` is nonzero or
`0x00575740` on the object at `+0x510` returns true
([Gate in the step](rapture-walk-gate-state.md#gate-in-the-step)), so any
part of a sequence that arrives in that state has no effect.

## Vector owner

The dispatcher `0x004DC690` moves ECX to EDI at `0x004DC6D3`. The low switch
is reached through the index table `0x004DD414` and jump table `0x004DD3D0`
(`0x004DC734..0x004DC749`) with no intervening EDI write, and the calls
between preserve EDI under the ABI. Each of the cases above therefore forms
`Q = receiver+0x17810`.

The receiver is `RaptureElementContainer`, at `MainModule+0x10`:

- `0x004DC401..0x004DC414` in the `MainModule` constructor `0x004DC3A0`
  (it installs the vtable `0x00F9142C`, RTTI `MainModule`) calls
  the container constructor `0x004DBF40` with ECX `MainModule+0x10`.
- The only static call of the dispatcher, `0x004E221D`, passes
  `[ESI+8]+0x10`. The identification of `[ESI+8]` as `MainModule` is taken
  from `xivl-client-structs:manifests/symbols.json#BCS-Y-0279`.
- The container constructor zeroes `+0x17814`, `+0x17818` and `+0x1781C`
  (`0x004DC21A..0x004DC226`). Its destructor `0x004DBAF0` frees `+0x17814`
  and zeroes the three again (`0x004DBC53..0x004DBC74`).

So Q is `RaptureElementContainer+0x17810`, or `MainModule+0x17820`. Its begin,
end and capacity pointers are at container `+0x17814`, `+0x17818` and
`+0x1781C`. Each element is 8 bytes: u32 value at `+0`, u8 flag at `+4`,
three bytes of padding.

## Appending and clearing

`0x0081F090` uses Q `+4/+8/+0xC` as begin, end and capacity. With nonnull
begin and spare capacity it calls `0x00556880` with a count of one and
advances end by 8. That routine calls `0x00556670`, which copies the two
dwords of the supplied pair. Otherwise `0x0081F090` calls `0x0081EE20`, which
inserts through `0x0081EBD0`. When capacity is short, that routine
reallocates with a half-again growth, under a limit of `0x1FFFFFFF` elements. No case or helper removes
duplicates or sorts.

`0x0081EB90` calls the range erase `0x00440940` on `(Q,begin)` and
`(Q,end)`. The suffix after the range is empty, so the stored end becomes
begin. Allocation and capacity stay. Invalid iterator conditions call
`0x009D22B4`, whose effects were not inspected. No per-element visitor runs.

## Readers of the vector

A byte scan of the executable sections for the dwords `0x17810`, `0x17814`,
`0x17818` and `0x1781C` finds these uses:

| Site | Use |
| --- | --- |
| `0x004DC7D6` | `0x0006` passes Q to `0x0081EB90`. |
| `0x004DC7F1`, `0x004DC82F`, `0x004DC86B`, `0x004DC89F` | `0x0008..0x000B` append. |
| `0x004DC954`, `0x004DC9A8`, `0x004DC9C5` | `0x0007` iterates Q. |
| `0x004DCB22` | `0x0007` empties Q. |
| `0x004DBC53..0x004DBC74`, `0x004DC21A..0x004DC226` | Container destructor and constructor. |
| `0x00E5D9C5`, `0x00E5DBF4` | Exception unwind stubs that form `+0x17810`. |

The other callers of `0x0081F090` and `0x0081EB90` receive other vector
addresses at their sites, and `0x0081EE20` is called only from `0x0081F090`.
`0x0007` is the only located reader of the values and flags. A reference that
forms the address by other arithmetic would escape this scan.

## The 0x0007 sweep

The general element map is at container `+0x17804`, with its head pointer at
`+0x17808`. A node holds the u32 key at `+0x0C` and the element pointer at
`+0x10` ([Element resolution](combat-result-element.md#element-resolution)).
The arm at `0x004DC8DC` walks every node and applies the first rule that
matches:

| Order | Test | Effect | Addresses |
| --- | --- | --- | --- |
| 1 | `0x00575750` on `+0x510` accepts the key | Keep. The vector is not searched, so a flag for this key is ignored. | `0x004DC930..0x004DC94E` |
| 2 | Some pair in Q has a value equal to the key | Keep. Apply the flag of the first such pair, as below. | `0x004DC950..0x004DCA1B` |
| 3 | `key & 0xE0000000` equals `0xC0000000` | Keep. | `0x004DCA3A..0x004DCA51` |
| 4 | Otherwise | Queue the element for deletion. | `0x004DCA53..0x004DCA9C` |

The search is linear from begin, so the earliest staged pair wins for a
repeated value, across all packets appended since the last clear. A staged
value with no map node has no effect. It creates nothing.

The guard of rule 1 accepts `0x5FF80001`, `0x5FF80002`, the current id at
container `+0x1783C`, keys of listed area controls and one further control
key. See [ID acceptance guard](id-acceptance-guard.md) and
[Listed areas and the ID guard](../actor/current-area-master-list.md#listed-areas-and-the-id-guard).

Rule 4 compares the node's element pointer with the override pointer at
container `+0x17838`, with no null test (`0x004DCA5C..0x004DCA69`). On
equality the arm first calls `0x004D9980(0xC0000000)`
([State-ID transition](state-id-transition-helper.md#branches-at-0x004d9980))
and `0x004B7340` on container `+0x928`. For every queued node, equal or not,
it then passes the key to `0x005761D0` with the `+0x510` object and appends
the element pointer to a local vector.

After the walk the arm, in order:

1. Calls slot 0 with argument 1 on each queued nonnull element
   (`0x004DCAAF..0x004DCB0C`). Deletion therefore follows the whole walk. The
   base destructor `0x004DB6A0` calls `0x004DAC20` on the container, which
   erases the map node, or with container byte `+0x17820` set nulls its
   element pointer and records the key instead.
2. Empties Q (`0x004DCB22`).
3. Calls `0x00575F60` on the `+0x510` object (`0x004DCB2D`). The list trim on
   that route is owned by
   [Trim on 0x0007](../actor/current-area-master-list.md#trim-on-0x0007).
4. When the override pointer at `+0x17838` is nonnull, builds a Map
   serverbound `0x00CA` record through `0x004DD620` and, when container
   `+0x174EC` is nonnull, submits it through `0x004E0240`
   (`0x004DCB34..0x004DCBED`). The record takes the time from `0x009D5725`,
   then a zero u32, the override element's dwords at `+0x9C`, `+0xA0`,
   `+0xA4` and `+0xAC`, and a zero u16.

An empty vector does not stop the sweep. A `0x0007` with nothing staged
queues every element that rules 1 and 3 do not keep.

## Flag effect

For a listed element with a nonnull element pointer and a nonnull holder at
element `+0x80`, the arm passes the staged flag byte to `0x005752B0`
(`0x004DC9F0..0x004DCA1B`). That thunk replaces the argument's low byte with
0 or 1 (`cmp` against zero, `setne` at `0x005752BF`) and tail-jumps through slot 89,
offset `0x164`, of the installed actor implementation. A zero flag is also
delivered, as 0.

- `LuaActorImpl` slot 89 is `0x0075AAA0`, the
  `ChangeShadowActorFlagReceiver` route. Its target byte `+0x5D` store and
  changed-value callback are owned by
  [shadow flag state](shadow-flag-state.md).
- `NullActorImpl` slot 89 is `0x0076D540`. With its byte `+0x50` zero it
  stores the value at `+0xC9` of the object `0x0076A3F0` returns. Its other
  branch was not traced.

The same slot serves Map `0x017B`. The `0x0007` arm reaches it without the
entry gate of `0x004D8860`.

## Sequence and retail observations

The client requires no begin marker. Pairs persist from one dispatch to the
next until `0x0006`, `0x0007` or container destruction. A sender that intends
a specific keep set therefore sends `0x0006`, then every `0x0008..0x000B`
packet of the set, then `0x0007`. `0x0006` matters only when pairs are left
over, because `0x0007` empties the vector itself. A list packet that arrives
after `0x0007` waits for the next sweep. That order is what the client's state
requires for this use. Server policy for choosing the values is not
established.

`xivl-captures:derived/sequences.json` at revision
`49e41749e693c6ed06b29b4694b4ddc3baad42a2` preserves order within one
direction. Its s2c runs hold 12 sequences in 9 captures that begin with
`0x0006` and end with `0x0007`, with one or two `0x0008` packets between and,
in some, one `0x0009` or `0x000A` before them.

`xivl-opcodes:data/vendor/captures/payload_samples.json` at revision
`776f3189a578ae5dadc03dc9947ad34423edbd4d` supplies these selections:

| Opcode | Records | Application bytes | Observed content |
| --- | ---: | ---: | --- |
| `0x0006` | 12 | 8 | All zero. |
| `0x0007` | 12 | 8 | All zero. |
| `0x0008` | 19 | 48 | Counts 1 through 8. Flags zero. |
| `0x0009` | 2 | 80 | 16 values. Flags zero. |
| `0x000A` | 2 | 160 | 32 values. Flags zero. |
| `0x000B` | none | | |

`0x5FF80001` and `0x5FF80002` occur among the listed values in some records,
although rule 1 keeps those keys whether listed or not. No selected record
carries a nonzero flag. The 48-byte `0x0008` application holds eight u32
slots ahead of the flag offset `+0x24`. Because every flag is zero, the samples
do not separate flag slots from padding. No record shows a count above 8. No
original capture was decoded here.

## Map 0x000F consumers

Before its switch the dispatcher passes each packet that clears the gate to
`0x004CE190` (`0x004DC715`). That routine has cases only within
`0x01C3..0x01E1`, so it reads no `0x000F` application byte. The `0x000F` case
`0x004DCFFF` looks the sub-event source key up in the element map through
`0x004D9910` and calls slot 9 of a found element with the packet. A scan of
RTTI vtables of classes derived from `RaptureElement` finds three slot-9
routines: `0x004D8860`, `0x0058CCA0` (`CharaElement`) and `0x0059CED0`
(`MapLayoutElement`). Only the `CharaElement` routine has a `0x000F` case. It
reaches that case whether `0x004D8830` returns zero or nonzero. The
`MapLayoutElement` routine forwards `0x000F` to `0x004D8860`, which does not
read its application bytes.

That case calls `0x00585E80` with application `+0` (`0x0058CD77`), which
copies `[element+0x870]` bytes to the buffer at `[element+0x874]` through
`0x009D4600`. The constructor allocates `0x11` bytes and sets the length to
`0x11` (`0x0058B632..0x0058B65F`), and no other writer of the length was
located. Application `+0x00..+0x10` is stored and `+0x11..+0x17` is not read
on this path.

The getter `0x00585EA0` returns the buffer pointer. No direct call, jump or
stored address referring to it was found, and no other load of the field
outside the destructor was located in `CharaElement` code. No consumer of the
stored bytes is established. Indirect access was not excluded. The 13
selected `0x000F` sample records each carry 24 zero application bytes.

## Reproduction and boundary

The staging instructions were checked in these original, half-open ranges:

| Range | Bytes | Purpose |
| --- | ---: | --- |
| `[0x004DC690,0x004DC6D0)` | 64 | Dispatcher prologue before the receiver move. |
| `[0x004DC7D6,0x004DC7E6)` | 16 | `0x0006` receiver and call. |
| `[0x004DC7E6,0x004DC82D)` | 71 | `0x0008` count, array loads and loop. |
| `[0x004DC82D,0x004DC869)` | 60 | `0x0009` fixed array loop. |
| `[0x004DC89D,0x004DC8DC)` | 63 | `0x000B` fixed array loop. |
| `[0x0081EB90,0x0081EBC9)` | 57 | Range-clear wrapper. |
| `[0x0081F090,0x0081F112)` | 130 | Staging wrapper. |
| `[0x00440940,0x004409AA)` | 106 | Range erase. |

For the other sections, decode `0x004DC869..0x004DC89D` (`0x000A`),
`0x004DC8DC..0x004DCBF2` (`0x0007`), `0x004DCFFF..0x004DD01C` (`0x000F`)
and the helper addresses cited in place.

The meaning a server gives the listed keys, the effects of `0x005761D0`,
`0x004B7340` and `0x00575F60` beyond the cited pages, the visible result of
the shadow flag, and any retail session behavior remain outside this proof.
Catalog names containing `MassDelete` are labels. The native rule is that
listed keys survive.
