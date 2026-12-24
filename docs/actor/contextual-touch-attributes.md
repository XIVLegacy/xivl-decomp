# Contextual touch attributes

The ground under the local player sets a touch byte. Its edges reach the Lua
method `_onTouch`.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. GNU `objdump -d -M intel` disassembled the
cited ranges. `zword` supplied cross references and a byte scan of the image
found `rel32` calls and data pointers. Tiers are STATIC (instructions or
data), INFERRED and UNKNOWN. No client ran.

The
[touch attribute contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/work-binder-native-contract.md#touch-attributes)
gives `_setTouchAttribute`,
`_isTouching`, the bytes `+0x45C` (armed), `+0x45D` (touched), `+0x45E`
(reported) of the CharaElement, and the edge routine `0x005893F0` for bits 0
to 5. This page records what produces the byte and how an edge reaches Lua.

## Producer

STATIC. The CharaActor update `0x006679C0` (virtual slot 142), in its local
player branch, posts event code `0x60` with one byte to `0x007CE7B0`
(`0x00667D6D..0x00667E1F`, jump to the call at `0x00667EE0`) whenever virtual
slot `+0x130` returns a ground object `G`. The byte is stored to `+0x45D` by
`0x0058E622`. It is posted even when zero.

`G+0x94` holds three `0x30` byte surface records (constructor `0x007D49F0`).
Record `+8` is the triangle material
([footstep ground material](../resource/footstep-detector-and-ground-material.md)), so the materials of
records 0, 1 and 2 are at `G+0x9C`, `G+0xCC` and `G+0xFC`.

| Bit | Set when | Extra condition |
| --- | --- | --- |
| 1 | record 1 material == 1 | `0x007A40A0(actor+0x590)` false |
| 2 | record 2 material == 2 | same |
| 4 | record 0 material % 10 == 4 (`0x006691D0`) | none |
| 5 | record 0 material == 102 | stack byte `[esp+0x28]` is 0 |

The local player branch also needs actor bit `0x200` at `+0x2B70`, a nonzero
return of virtual slot `+0x2E4`, and `[[actor+0x118]+0xD0]` equal to the actor.
The post is not limited by the timer at `+0x1954`.

Bits 0 and 3 are never set here. `0x007A40A0` is true for state byte `+0x5A9`
of the object at `actor+0x590` equal to `0x0F` or `0x5B` (INFERRED: mounted).
`[esp+0x28]` is set to 1 at `0x00667AA4` when `u32([actor+0x118]+0x68)` is nonzero and `0x0060F5E0`
returns its byte `+0x180` nonzero. INFERRED: this is the CutManagerActor cut
begun byte of [chase gate](remote-actor-chase-gate.md), so a cut is playing.

## Records 1 and 2

STATIC. The ground update `0x007D8840` calls `0x007D6D40` (record 1, at
`0x007D8CF7`) and `0x007D6E90` (record 2, at `0x007D8CFE`) only when
`[[G+0x1494]+0xE0]` is not `0x7FFFFFFF` and `G` equals the object returned by
`0x00624430` (INFERRED: the local player's). `0x007D6E90` also has a second
route, the CharaActor method `0x0065B160` (called at `0x007BC6DA`), which
refreshes record 2 and returns whether its material is 2. Each fill first sets
the record's first 12 bytes to `0xFF`, so a miss leaves material `-1`.

`0x007D4CD0` takes a layer argument and two vectors. It adds one object
position to both vectors, so they are two endpoints relative to that position.
The vectors below are (x, y, z) before rotation.

| Record | Filler | Casts in order | Rotation |
| --- | --- | --- | --- |
| 1 (`G+0xC4`) | `0x007D5E90` | layer `0x1D` from (0,2,0) to (0,2,2). If it returns true, the filler returns false and record 1 stays empty. Otherwise layer `0x1E` from (0,2,2) to (0,-80,42); its hit fills the record. | actor yaw (`0x0065B640`, `0x0060D290`) |
| 2 (`G+0xF4`) | `0x007D6070` | layer `0x1E` from (0,0.25,0) to (0,0.25,1) | yaw read as component `+4` of the result of object slot `+0x94` (`0x0060D290`) |

`0x007D4290` writes the record from the hit.

INFERRED: record 1 first rejects a wall within 2 units ahead at height 2, then
probes down and forward from that point. Record 2 probes 1 unit forward near
the feet. INFERRED: positive z is forward. UNKNOWN: which position of the
object is the origin, the unit, and the meaning of layers `0x1D` and `0x1E`.

## Arming and the notification

STATIC. `0x005893F0` edges call `0x00574D50` / `0x00574D60`, which reach
LuaActorImpl slot 21 `0x00759820` / slot 22 `0x007598A0`. These build
AttributeTypeEventEnter / Leave receivers holding the bit index. The receivers
(`0x008A3DE0`, `0x008A3E20`) reach `0x006E11E0` / `0x006E1200` and the object at
MyPlayer `+0x10C`, then `0x00898D20` / `0x00898EB0`.

| Routine | Required set at `+0x10C` | Lua call |
| --- | --- | --- |
| `0x00898D20` | set at `+0x00` (registered with flag true) | `_onTouch(attribute, true)` |
| `0x00898EB0` | set at `+0x0C` (registered with another flag) | `_onTouch(attribute, false)` |

Each returns without a call when the attribute is not in its set, or when the
attribute is 1 and `0x00763030` returns true. The name strings are `0x01056C40`
and `0x01056C4C`. A script therefore needs `_setTouchAttribute(a, true)` for
the begin notice and `_setTouchAttribute(a, false)` for the end notice.

Combined with the handler table in [player base class](player-base-class.md#correction-_ontouch-is-contextual-command-activation): selector 1
(fishing command 22004) comes from record 1 material 1, selector 2 (sit) from
record 2 material 2, and selector 5 (instance raid) from record 0 material 102.
Selector 4 is produced but that handler has no branch for it.

## Open

- UNKNOWN: which shipped geometry carries materials 1, 2, 102 and the values
  whose remainder modulo 10 is 4.
