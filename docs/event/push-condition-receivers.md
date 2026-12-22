# `SetPushEventCondition*Receiver` geometry

This page maps the three two-slot `SetPushEventCondition*` geometry receivers:
Circle, Fan, and TriggerBox. They are Pattern A2.1 pack-and-forward receivers
with distinct field layouts and code shapes.

## Summary

The three functions share a "pack stack args then call downstream handler"
shape but differ in:
- Field offsets read (different geometry per variant)
- Arg count (11 for Circle, 13 for Fan and TriggerBox)
- FPU usage pattern (the FLD count of the receive method)

Their distinct field offsets, argument counts, and FPU instruction sequences
make them separate implementations; PUSH-order register allocation also
differs between variants.

## The 3 receivers - at a glance

| Receiver | RVA | Size | Handler | Arg count | FLD count |
|---|---|---:|---|---:|---:|
| `SetPushEventConditionWithCircleReceiver` | `0x49db00` | 80 B | `FUN_006f2b70` | 11 | 2 |
| `SetPushEventConditionWithFanReceiver` | `0x49dc90` | 96 B | `FUN_006f2c30` | 13 | 4 |
| `SetPushEventConditionWithTriggerBoxReceiver` | `0x49de20` | 80 B | `FUN_006f2d00` | 13 | 1 |

The arg counts are stack arguments, read from each handler's return
(`ret 0x2C` for `0x006F2B70`, `ret 0x34` for `0x006F2C30` and
`0x006F2D00`).

## Circle receiver field layout

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses below are VAs. The layout is a static read of the
factory `0x00761F30`, the constructor `0x0089D9E0` and the receive method
`0x0089DB00`.

The factory builds the receiver from a condition payload.

| Payload offset | Read | Receiver field |
| ---: | --- | --- |
| `+0x00` | float | `+0x68` |
| `+0x04` | dword | `+0x5C` |
| `+0x08` | float | `+0x60` |
| `+0x10` | bits 0 and 1 | `+0x64` |
| `+0x10` | bit 2, bit 3, bit 4 | `+0x65` to `+0x67`, one bit each |
| `+0x11` | block type byte, passed through `0x0075AEE0` | `+0x58` |
| `+0x12` | class selector byte, copied by `0x0078DDE0` | `+0x59` |
| `+0x13` | condition name | name string at `+0x04` |

`+0x58` and `+0x59` are single bytes. The receive method passes their
addresses, the values at `+0x5C` to `+0x68` and the name to `0x006F2B70`.
`+0x68` is the [radius and `+0x60` the height](push-condition-containment.md#shape-slots).

## Circle condition block type

`0x006F2B70` calls `0x006F2310`, which compares the class selector byte with
the byte at `0x0134C3FE`. That byte lies in the zero-filled part of `.data`.

- When they are equal it constructs a `PushBlock` object through
  `0x00892980`. The constructor stores the block type byte at object `+0x64`.
- Otherwise it constructs a `PushNonBlock` object through `0x00892B40`, which
  takes no block type byte.

The virtual slot at index 8 of each condition returns the block type.

| Condition | Getter | Value returned |
| --- | --- | --- |
| PushBlock | `0x00899900` | object `+0x64` |
| TalkBlock, NoticeBlock, CommandBlock | `0x008999D0` | object `+0x5C` |
| EmoteBlock | `0x00899350` | object `+0x60` |
| NonBlock variants | `0x008993C0` | the byte at `0x01355296`, zero-filled `.data` |

A circle condition whose selector differs from zero therefore reports block
type 0 whatever the payload byte says, unless code writes either zero-filled
byte at run time. Writers of those two bytes and the consumers of the returned
block type were not traced.

## Selector cell references

The cell `0x0134C3FE` is the byte the Talk, Emote, Push and UI command
receivers compare their selector with. Ghidra 12.1.4 cross-references to the
address list ten sites and every one is a read: the functions at
`0x006EB6A0`, `0x006EB870`, `0x006F1380`, `0x006F1C20`, `0x006F2310`,
`0x006F29B0`, `0x006F2A90`, `0x006F2D00`, `0x006F2E80` and `0x006F5640`
(read sites `0x006EB7F4`, `0x006EBA04`, `0x006F13B5`, `0x006F1C55`,
`0x006F2342`, `0x006F29E5`, `0x006F2AC5`, `0x006F2D2D`, `0x006F2EB5` and
`0x006F569D`). The only other reference in the 4-byte neighbourhood to the
cell's dword is a push of the address `0x0134C3FC`, two bytes below the cell
(`0x00894B53`), which is not an access to the cell. OBSERVED: no instruction
references the cell as a store target.

INFERRED, the one link: the cell keeps its zero-fill load value at run time,
so selector 0 equals it. An indirect store through a computed pointer is not
excluded by cross-references and was not searched for. The same reading
applies to the other readers listed above.

The address `0x0134C3FC` that `0x00894AB0` pushes reaches the packet builder
`0x0075E670` as a `char *` argument. That function reads one byte at
`0x0134C3FC` into a field of a `0x12E` record and stores nothing through the
pointer, so it does not write the cell at `+2`.

## Fan factory payload layout

The fan receiver reads its fields from the factory `0x00762060`, which builds
the condition through the constructor `0x0089DB50`. The factory has the circle
factory's shape with three floats in front (`0x007620E7..0x00762106`). The
constructor stores them at receiver `+0x68`, `+0x6C` and `+0x70`.

| Payload offset | Read | Use |
| ---: | --- | --- |
| `+0x00` | float | receiver `+0x68`, radius |
| `+0x04` | float | receiver `+0x6C`, heading offset |
| `+0x08` | float | receiver `+0x70`, half angle |
| `+0x0C` | dword | receiver `+0x5C`, as `+0x04` of the circle |
| `+0x10` | float | receiver `+0x60`, height |
| `+0x18` | bits 0 and 1, then bits 2 to 4 | flag bits, as `+0x10` of the circle |
| `+0x19` | block type byte, passed through `0x0075AEE0` | block type |
| `+0x1A` | class selector byte, copied by `0x0078DDE0` | selector |
| `+0x1B` | condition name | name string |

The fan handler `0x006F2C30` calls `0x006F2310` with the converted selector, the same
routine the circle handler `0x006F2B70` calls. The Block or NonBlock choice
under "Circle condition block type" therefore applies to a fan with its
selector at payload byte `+0x1A`.

## Fan receiver - adds 2 extra floats (heading offset and half angle)

`SetPushEventConditionWithFan` (96 B) reads the Circle offsets and also:
- `+0x6c` float, the heading offset in radians
- `+0x70` float, the half angle in radians

Their use is the [fan test](push-condition-containment.md#fan-test). `+0x68` is the radius and `+0x60`
the height, as for a circle.

The asm starts with `FLD [ECX+0x70]` and pushes `+0x68`, `+0x6C` and `+0x70`
through stack manipulation (`SUB ESP, 0x0C`, then `FSTP` to `[ESP+0x08]`,
`[ESP+0x04]` and `[ESP]`).

## TriggerBox receiver - uses a word + a pointer

`SetPushEventConditionWithTriggerBox` (80 B) has DIFFERENT field types
at the equivalent offsets:
- `+0x6c` is a **u16 (word, 2 bytes)** - `MOVZX EDX, word [ECX+0x6c]`
- `+0x68` is a **4-byte pointer** - `MOV EAX, [ECX+0x68]`

So the trigger-box variant stores a bounding-box reference at +0x68
and a size/count word at +0x6c, rather than the two floats that
Circle and Fan read.

The handler's forwarding of both values to the attachment helper is recorded in
[Trigger-box reactions](trigger-box-reactions.md), which does not adopt the
bounding-box reading.

## Recovered handler function pointers (downstream)

| Variant | Handler RVA | Size |
|---|---|---|
| Circle | `FUN_006f2b70` | size not established, 11-arg signature |
| Fan | `FUN_006f2c30` | size not established, 13-arg signature |
| TriggerBox | `FUN_006f2d00` | size not established, 13-arg signature |

These 3 handlers are at consecutive addresses (`0x6f2bxx`) - they're
candidate related triplet inside one module (class identity not established).

## Cross-references

- `docs/net/receiver-gates.md` - the 3 receivers
  are listed in the "A2.1 - pack-and-forward" group)
- `docs/net/receiver-class-inventory.md` - the 43-receiver
  inventory; these 3 share the `SetPushEventConditionWith*` naming)
  context (the three implementations have distinct layouts and call shapes)
