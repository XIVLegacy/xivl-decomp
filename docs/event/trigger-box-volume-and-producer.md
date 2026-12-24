# Trigger box volume, contact producer and condition tag

The client creates a box rigid body from the layout for each trigger box. A
contact on that body posts the map object command that writes the push
condition gate byte. This page records the volume, the contact callback, the
listener that posts the command and the source of the condition tag. It joins
[trigger-box reactions](trigger-box-reactions.md) and
[push condition containment](push-condition-containment.md). Which actor
bodies contact a box is not established.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions are from GNU `objdump -d -M intel`.
Vtable cells and constants were read from the PE file bytes. RTTI names are from
`config/ffxivgame.rtti.json`. Layout counts come from the `parse_lyb` parser of the
[`bhc-formats` crate](https://github.com/BahamutXIV/bahamut-client/blob/b05e0017aa89aba69d60e02297395297fc8daead/crates/bhc-formats/src/layout/lyb.rs), run over every `SEDBlyb` container under the
retail install `data` directory (287 containers, no parse failures). No client
ran.

Tiers are STATIC (instructions or data), RETAIL (install or capture data),
INFERRED and UNKNOWN.

## Verdict

| Claim | Tier |
|---|---|
| The client decides inside and outside, from physics contacts on a box rigid body built from the layout | STATIC, INFERRED that the other body is the actor's collision body |
| `MapObjectManager` is a `TriggerBoxEventListener` and posts command `0x27` with kind, box name and actor key. The listener switch sends `0x27` to `0x0059D543` | STATIC, INFERRED that the posted command crosses the queue unchanged |
| The box name is the layout instance name, for example `door`, `exit`, `jump` | STATIC call, INFERRED join to the unit tree child name |
| The push condition tag is payload `+0x38` of s2c `0x0175` | STATIC |
| All scanned retail trigger box nodes are boxes and none enables the plane crossing mode | RETAIL |

## Volume

STATIC. `RaptureTriggerBoxBaseObject` slot 41 `0x00AB4320` creates the body.

| Item | Source |
|---|---|
| Shape kind: byte node `+0x0D` (slot 39 `0x00AB3FF0`), jump table `0x00AB4948`, values above 4 make no shape | `0x00AB453E` |
| Flag bits 0 to 2 of byte node `+0x0E` go to the descriptor shape word | `0x00AB4516..0x00AB452D` |
| Bit 3 of byte node `+0x0E` enables the crossing mode (slot 40 `0x00AB4000`) | `0x00AB4007` |
| Body slot `+0x68` is passed 5 (read as the collision group, INFERRED) | `0x00AB48C3` |
| The body is handed to the instance property (slot 31 `0x00AA2D20`), which adds its collision listener | `0x00AB4919` |

Extents for each kind. S is the instance vector from slot `+0x70`, multiplied
per axis by the row lengths of the matrix argument.

| Kind | Descriptor type | Extents |
|---:|---:|---|
| 0 | 0 | half extents `0.5*S` |
| 1 | 1 | radius `0.5*Sx` |
| 2 | 3 | radius `0.5*Sx`, length `Sy` |
| 3 | 0 | half extents `(0.5*Sx, 0.5*Sy, 0.005*Sz)` (`0x010A64B0`) |
| 4 | 6 | `(0.5*Sx, Sy, 0.5*Sz)` |

The shape gets a vertical offset of half the raw vertical term, without the
matrix row length (`0.5*Sy`, or `0.5*Sx` for kind 1),
`0x00AB4705..0x00AB471A`. INFERRED: with positive scale and unit matrix rows the
box base sits at the instance origin. The body transform is built from the
instance rotation (slot `+0x64`), translation (slot `+0x58`) and the matrix
argument, with the matrix row lengths divided out
(`0x00AB477C..0x00AB48B1`). The three instance slots are the
transform channel getters of `RaptureLayoutInstanceObject` (vtable
`0x00FF279C`, `0x00A9AC30`, `0x00A9ADA0`, `0x00A9AF20`), so `+0x70` is read as
scale (INFERRED from the channel order and the use).

The property is `Stella::Layout::TriggerBoxInstanceObjectProperty` (vtables
`0x010A5174`, `0x010A5228`). It embeds `_RigidBodyCollisionListener` (vtable
`0x010A5098`).

## Contact callback

STATIC. Listener slot 2 `0x00AA37C0` receives a contact record: kind at `+0`,
the other body at `+8`.

1. When the other body's slot `+0x44` returns true, every registered
   `ITriggerBoxEventListener` gets slot 1 `(kind, record)`. The record holds the
   other body and the instance object.
2. When slot 40 of the base object is true (node `+0x0E` bit 3), the property
   keeps a current and previous position per other body (`0x00AA36B0`). Kind 2
   removes the entry. Otherwise, when the other body's `+0x44` is true and the
   side test of the two positions differs (`0x00AA3440`), every listener gets
   slot 2 with one record (other body, instance object, side byte).

The side test is slot 37 `0x00AA2D80` calling `0x00AB6770`. It transforms the
point by the inverse body matrix and returns 1 when local z is not below 0. It
is a plane side test, not a containment test.

INFERRED: kinds 0, 1 and 2 are contact begin, persist and end.

## The listener that posts the map command

STATIC. `ITriggerBoxEventListener` has two constructed derivatives through the
`TriggerBoxEventListener` constructor `0x008C81C0`. Its only callers are:

| Caller | Class | Slot 1 | Slot 2 |
|---|---|---|---|
| `0x00805B0A` | `Instance::MapObjectManager` (vtable `0x00FF3B7C`) | `0x00802CD0` | `0x00802D50` |
| `0x007D4A45` | `RaptureCharacterController` (subobject `+0x54`, vtable `0x00FEE144`) | `0x007D43F0`, only calls the getter `0x008D5570` and discards the result | `0x007D4420`, empty |

`0x0062BD40` registers the listener with each property present at that time
through property slot 38 (call at vtable `+0x98`) and keeps it in a list. How
later properties receive it was not traced.

`0x00802CD0` finds the `MapObject` whose trigger box member list contains the
instance object (`0x008027F0`, `0x00801FA0`, vector `+0x80`, member `+0x28`).
A box that belongs to no `MapObject` does nothing. It then calls `0x00802990`
with a command kind.

| Contact kind | Command kind |
|---:|---|
| 0 | 1 |
| 1 | 3, skipped when `MapObject+0x6C` equals 3 |
| 2 | 2 |
| crossing (slot 2, `0x00802D50`) | 4 |

`0x00802990` builds a `0x34` byte payload and sends it with id `0x27`
(`0x00802A14..0x00802A24`, `0x007CE7B0`).

| Payload | Content |
|---:|---|
| `+0x00` | key: bit 0 set, bits 1 to 15 from `MapObject+0x04` |
| `+0x04` | command kind |
| `+0x0C` | instance name, instance slot `+0x28`, at most `0x1F` characters |
| `+0x2C` | actor key: listener slot 4 `0x008C8130` applied to the pointer at other body `+0x04` (`0x00A735E0`). It reads that object's `+0x1C`, calls its slot `+0x70` and returns field `+0xDC` |

`+0x08` and `+0x30` are zero. These offsets are exactly the ones the command
arm `0x0059D543` passes to
`MapObjectForChara` slot 5 `0x007949D0` (`+0x04`, `+0x2C`, `+0x0C`). The
dispatcher `0x0059E300` matches the key bits against listener `+0x08` and calls
`0x0059D4D0`. That switch indexes table `0x0059D56C` with id minus `0x23`, so
`0x27` reaches `0x0059D543`. The queue between `0x007CE7B0` and `0x0059E300`
was not walked (INFERRED link).

In `0x007949D0` kinds 1 and 3 insert the actor key and enter only when it was
absent. Kind 2 removes the key and leaves only when it was present.

The full gate writer chain for a trigger box is therefore: contact,
`0x00AA37C0`, `0x00802CD0`, `0x00802990`, `0x0059D543`, `0x007949D0`,
implementation slot 19 (`0x00759720`) or 20 (`0x007597A0`), receiver apply
`0x008A4270` or `0x008A4340`, and for the self actor `0x006ED200` and
`0x00718450`, which writes condition `+0x62`.

## Condition tag and flag

STATIC. `0x0089DE20` passes 13 arguments to `0x006F2D00`. Both leaf branches
pass the address of receiver `+0x70` (`mov ecx,[esp+0x58]`, `0x006F2D51` and
`0x006F2DB4`) as the tag argument and receiver `+0x67` as the flag argument.
`0x00892880` stores the dword at the first to condition `+0x5C` and the second
to `+0x60`.

| Condition field | Source |
|---|---|
| `+0x5C` tag | receiver `+0x70`, payload `+0x38`, four bytes |
| `+0x60` | receiver `+0x67`, bit 4 of payload `+0x14` (outwards) |

`0x007621A0` places bit 4 in receiver `+0x67`, bit 3 in `+0x66` and bit 2 in
`+0x65`. The handler reads none of receiver `+0x5C` (payload `+0x08`), `+0x60`,
`+0x64`, `+0x65` and `+0x66`. Receiver `+0x59` (payload `+0x16`) equal to
`byte[0x0134C3FE]` picks the Block leaf. The matcher `0x00892930` compares the
tag dwords for equality with the tag of the enter and leave receivers, which is
the first dword of the box name. So payload `+0x38` carries the first four
characters of the box name (INFERRED, one link: no non-zero retail sample).

## Retail layout census

RETAIL. 115 `TriggerBoxBaseObject` nodes of `0x14` bytes. Node `+0x0D` is 0 on
all of them. Node `+0x0E` is `0x04` on 85, `0x07` on 21 and `0x00` on 9. Bit 3
is set on none, so no scanned box can produce command kind 4 (INFERRED that the
file node is the node the slots read).

The base node carries no size. Size and position come from the placement. Unit
tree children that place a trigger box, by child name: `door` 47,
`bzr0` to `bzr6` 9 each, `jump` 8, `exit` 4, `dtwo` 3, `utwi` 3, `utwo` 3,
`dtwi` 2, `dwti` 1, `rct0` 1. The base node names (`tgbx_...`) differ from the
child names. A typical door child has scale `(3.75, 3, 3.75)` and yaw
`pi/4`. 16 direct `InstanceObject` placements (4 distinct transforms, each in 4
containers) have an empty name and large scales (for example `(8, 8, 48)`). No
child named `tb01` was found.

## Unknowns

- What the other body's slot `+0x44` tests, and which collision groups pair with
  group 5. So which actors' bodies contact a box is not established.
- The meaning of `MapObject+0x6C` value 3.
- The meaning of shape word bits 0 to 2.
- The tracked retail `0x0175` sample carries an empty box name (bg object 3322,
  layout 321). A tag of 0 matches no four character name. Whether that object's
  box is unnamed was not established.
- The composition order of the placement matrix and the upward offset was read
  from call order only.
- No live retail session was observed.
