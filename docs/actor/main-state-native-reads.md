# Main state native reads

Which native code writes the CharaElement dword at `+0xF0`, and which native
code reads it to choose a branch or refuse an action. The value is the main
state that `_getActorMainStat` returns.

## Evidence identity

- Binary: `ffxivgame.exe` retail 1.23b, image base `0x00400000`, size
  `15996808`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
  Addresses are VAs.
- Tools: Ghidra 12.1.4 decompiler and cross references through the `ghidra`
  CLI, zword instruction search and decode, and Capstone 5.0.7 in x86 32-bit
  mode over the file-backed PE sections.
- Tiers: STATIC is read from instructions and data. INFERRED needs the stated
  assumption. UNKNOWN was not established.
- Script facts are from the decoded client Lua and are INFERRED for the
  executable.

## Mode groups

The `_isActorMainStatMode` mode table is in the
[chara desktop contract](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/chara-desktop-native-contract.md#main-stat-mode)
and is not repeated here. A separate read of `0x0078E1A0`, `0x0078E17C` and the
case routines from `0x0078E0FA` agreed with it. The
[nameplate attachment selector](nameplate-layout-and-attachment.md#attachment-selector)
groups some of the same values by anchor name.

## Writers

`+0xF0` is the dword that `0x00585400` returns. The ordinary writers are
described under
[KO movement and committed callback](locomotion-selection.md#player-ko-movement-and-committed-callback).

| Store VA | Routine and value | Tier |
| --- | --- | --- |
| `0x0058B549` | CharaElement constructor `0x0058B4E0`, initial `0xFFFFFFFF` | STATIC |
| `0x00588BC5`, `0x00588BF2` | State setter `0x00588BA0`. It stores the request at `+0xF4`. It stores `+0xF0` when `+0xF0` was `-1`, or when the request is neither 1 nor 3 | STATIC |
| `0x0058E3BC` | Local selector `0x54` arm, sign-extended byte. A changed value calls `0x00575260(new, old)` | STATIC |
| `0x005870B4` | `0x005870B0`, stores its argument and posts record `0x3D`. Its six direct calls are described below | STATIC, INFERRED that the targets are CharaElements |

`0x005870B0` is called at `0x006ACC06` (in `0x006ACBE0`), at `0x006ACCBC` and
`0x006ACF2C` (in `0x006ACC10`), at `0x006AE956` and `0x006AEB75` (in
`0x006AE910`) and at `0x006A7725` (in `0x006A7570`). The calls at `0x006ACC06`,
`0x006ACCBC`, `0x006AE956` and `0x006AEB75` push 0. The other two push a
register whose value was not traced. The object at `0x006A7725` is the return
of `0x00881050`, which is `xor eax,eax` and `ret`, so that call would store
through a null pointer. No execution of it was observed.

`0x00588BA0` has three direct callers, all in the element receive routine
`0x0058CCA0`:

- `0x0058D326` passes message offset `+0x10`, the clientbound `0x0134` route.
- `0x0058D3A3`, opcode `0x0197`, passes the constant `0x0F`.
- `0x0058D40C`, opcode `0x01A0`, passes the constant `0x0F`.

For `0x0197` and `0x01A0` the own-element test and the current-state test skip
only the actor implementation call (`0x0058D364..0x0058D385` and
`0x0058D3D6..0x0058D3EE`). Both paths then reach the state setter (STATIC).
The [chocobo rental state](../net/chocobo-rental-state.md) page covers the
`0x0197` payload.

[Target lock and decide senders](../net/target-lock-decide-senders.md) lists as
UNKNOWN whether the `0x0134` state byte reaches `+0xF0`. It does, subject to the
1 and 3 rule above, which the
[KO movement section](locomotion-selection.md#player-ko-movement-and-committed-callback)
already records together with the later publication at `0x0058E3BC`.

## Readers through `0x00585400`

`0x00585400` has two direct callers (Ghidra cross references and a rel32 scan).

| Call VA | Use | Tier |
| --- | --- | --- |
| `0x0075C1C0` | Inside `0x0075C1B0`, which resolves an actor identity through `0x004D9970` and returns the state | STATIC |
| `0x00679BBD` | `MapScreenControl` update `0x00679940`, on the element at object `+0x9E0` when `+0x448` is nonzero. State 2 sets bit `0x40` of byte `+0xA69`, another state clears it, and each change records a clock value at `+0xA60`. This admits no gameplay action | STATIC |

`0x0075C1B0` has seven direct callers. No instruction between the registry
lookup and the load tests for a null element.

| Call VA | Routine | State test and result | Tier |
| --- | --- | --- | --- |
| `0x006F9D13` | `_getActorMainStat` | Returns the raw value to Lua | STATIC |
| `0x006FA623` | `_isActorMainStatMode` | Mode table above | STATIC |
| `0x00576EA0` | `0x00576E70` | Mode 32. Its callers are `0x004F6960` and `0x004FC6F0`, which take another branch when it is true | STATIC, INFERRED that these routines build menu lists |
| `0x00576F6C` | `0x00576F40` | State 1 or 3. `0x004FC6F0` adds none of the entries in that block when true | STATIC |
| `0x00576EF0` | `0x00576EC0` | True for modes 2, 4, 8 or 16. No direct call or absolute pointer to this routine was found | STATIC |
| `0x006ED3A9` | `0x006ED2D0`, circle push start | Described below | STATIC |
| `0x00703FED` | `0x00703F60` | Described below | STATIC |

### Circle push names

`0x006ED2D0` is reached from the circle enter receiver (see
[trigger box reactions](../event/trigger-box-reactions.md#circle-gate-shape)).
It compares the start of its name argument with the literals `_!`
(`0x00FD4AF8`) and `_@` (`0x00FD4AFC`).

| Name prefix | State | Result |
| --- | --- | --- |
| `_!` | `0x0F` | A world master notice with row `0x6595`, or `0x65A6` when byte `+0x15F` of the receiver is nonzero. The byte at `+0x164` is not set |
| `_!` | other | Sets byte `+0x164` |
| `_@` | not read | A world master notice with row `0xEA61` |
| other | not read | Calls the start routine `0x006ED140` |

The state is that of the actor passed as the first stack argument. Which actor
the callers pass was not traced.

### Sitting flag on MyPlayer

`0x00703F60` runs on arrival completion. Its code `0x16` exit and its state
`0x0F` callbacks are in
[chocobo rental state](../net/chocobo-rental-state.md#completion-code-source-and-callback-names).
The same read also serves a second test: for code 1 it sets MyPlayer byte
`+0x167` when the state is `0x0B` or `0x0D` (`0x00703FF2..0x00704005`, STATIC).

The MyPlayer state-change slot `0x00704820` sets `+0x167` to whether the new
state is `0x0B` or `0x0D` (STATIC). A nonzero `+0x167` is what admits
[`_onMoveAtSit`](../input/chara-selection-producers.md).

## Readers of the element field

These routines load `+0xF0` from the element without `0x00585400`. The list is
from a linear decode of `0x00585000..0x0058F200` for a `0xF0` displacement. It
does not cover readers outside that range.

| VA | State test | Effect | Tier |
| --- | --- | --- | --- |
| `0x00585260` | 2 | Predicate. One condition of `0x00562B70` returning its target element is that the current control element passes (`0x00562BCE..0x00562BD5`). `TargetElement` slot 6 `0x00563E60` passes the result to slot `+0x18` of its first listed object (`0x00564260`) | STATIC |
| `0x00585270` | 1 or 3 | Predicate. `0x00565410` returns false without going further when true (`0x0056546A`) | STATIC |
| `0x00585760` | `0x0F` or `0x5B` | Predicate, no direct call found | STATIC |
| `0x00585780` | `0x0B` or `0x0D` | Predicate, no direct call found | STATIC |
| `0x00588F76` | `0x0F` or `0x5B` | Current control element only. Selects a different arm of `0x00588F60` | STATIC, effect UNKNOWN |
| `0x00589084` | 1 or 3 | Selects an arm of `0x00589030`, the post-warp release | STATIC, effect UNKNOWN |
| `0x00589203` | `0x0B` or `0x0D` | `0x00589200` returns without calling `0x00587AC0`. It is the tail of the [`_turn` native](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/trophy-group-native-contract.md) path through `0x0075C360` | STATIC |
| `0x0058B00E` | `0x0F` or `0x5B` | In `0x0058AEF0`, an entry named with the `_!` prefix posts record `0x37` on the current control element only in these states. An entry with `_@` does not test the state | STATIC, meaning of the record UNKNOWN |
| `0x0058D368`, `0x0058D3DA` | not `0x0F` | Gates the actor implementation call of opcodes `0x0197` and `0x01A0` for the own element | STATIC |

## Script admission

INFERRED for the executable. These shipped scripts compare the raw value.

| Script routine | Values and result |
| --- | --- |
| `CharaBaseClass.isDead` | 1 or 3 |
| `ActivateCommand` | Command 21001 is admitted from 0, else error 32503. Command 21002 is tested against 2 |
| `ConfirmWarpCommand_Warp.canFireDetail` | Its final test returns false for every value except 0 |
| `ChocoboJudge.isRiding` | 15 only, not 91 |
| `ItemListWidget` | Before it opens `Ask/MateriaDialogWidget`, an active-mode actor, a dead actor or state 11 or 13 gets world master row 32501 instead |
| `TalkCommand` | Refuses an active-mode actor that is not in mode 2 |

## Not established

- The retail names of the state values.
- The object type of the store at `0x00586C8E`, which the range decode also
  found. It is not listed as a CharaElement writer.
- Any shipped script or native consumer of modes 64 and 128 through
  `_isActorMainStatMode`. No shipped script passes either constant.
- Readers of `+0xF0` outside the listed routines, including register-computed
  and block accesses.
- Which user actions reach `0x004F6960`, `0x004FC6F0`, `0x00588F60` and
  `0x00589030`.
- The effect for an identity that is absent from the registry. It was not run.
