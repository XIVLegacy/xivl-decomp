# CharaActor ground placement acceptance

How a CharaActor applies the answer of its downward ground query. The binary is
the retail 1.23b `ffxivgame.exe`, image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs read with LLVM `llvm-objdump` and the Ghidra decompiler.

The query itself, its endpoints and its filter word are on
[Character query inputs](../resource/attribute-resource-and-scene-binding.md#character-query-inputs).
Its origin is two units above the supplied position and its direction is down.
Its length is two plus the float at `C+0x11E0`. A zero float there is replaced
by 5 for the actor at `u32(C+0x118)+0xD0` and by 10 for any other actor.

`C` is the CharaActor, `H` its movement helper at `C+0xBF0` and `G` the object
returned by `C` virtual `+0x130`. The selected actor is the one for which
`0x0065A500` returns true, `u32(u32(C+0x118)+0xD0) == C`.

## Dispatch

STATIC. `0x007A78E0` takes the position at `H+0x10`.

| Condition, in order | Route |
|---|---|
| `0x0065E020` returns an object | The position of that object is applied. No ground query |
| Selected actor and bit 2 of byte `C+0xB7D` set (`0x007A7944`) | No position step |
| `u32(C+0x1104) != 4` and byte `C+0x1109 != 0` (`0x007A79BE..0x007A79CE`) | Mode 0, `0x007CE080`. No ground query |
| Otherwise, selected actor | Mode 1 (`0x007A7A34`), slot 165 `0x00660D80`, only when bit `0x200` of `u32(C+0x2B70)` is set (`0x0065B7F0`) |
| Otherwise, any other actor | Mode 2 (`0x007A7A59`) through `0x007A77B0`, slot 166 `0x00660F70` |

`0x007A77B0` has a further early return in mode 2, which this page does not
trace.

STATIC. The table, with its tests of `C+0x1104`, byte `C+0x1109` and bit 2 of
`C+0xB7D`, is the dispatch of `0x007A78E0`. It is not the only route to slot 165. Earlier
in the same call, `0x007B6C20` passes `H+0x10` to `0x007A77B0` at `0x007B717B`
with mode 1 for the selected actor
([movement call routes](../resource/attribute-resource-and-scene-binding.md#character-query-inputs)),
and mode 1 there goes to `0x0065B7F0`. `0x007B6C20` reaches that call only
during a forced move
([sweep cadence](local-actor-collision-and-fall.md#sweep-cadence)).

STATIC. Bit `0x200` of `u32(C+0x2B70)`, the mode 1 gate, follows activation.

| Store | Routine | Effect on the bit |
|---|---|---|
| `0x0065F7F1` | Constructor `0x0065F180` | Cleared, the word is stored as zero |
| `0x006650F9` | Activation `0x00664890` | Set |
| `0x0065B131` | `0x0065B0E0` | Cleared |

No jump in the activation routine leaves it or passes over `0x006650F9`, and
its one return follows at `0x00665130`. `0x0065B0E0` has one direct caller,
`0x00664861` in `0x00664460`, which is called at `0x00665E68`, `0x006661D9` and
`0x0066653D`. `0x00665E40`, which holds the first of these, deactivates the
character before a model load, and activation runs when the load finishes
([Group flag setters](../resource/attribute-resource-and-scene-binding.md#group-flag-setters)).
The other stores addressed as a register plus `0x2B70` keep this bit. None is
addressed as a register plus `0x2B71`.

## Hit gates shared by both slots

STATIC. Both slots require nonzero `C+0x110` and nonzero `G`, then call the
query through virtual `+0x29C`.

- A hit is discarded when bit 3 of `u32(C+0x2B74)` and bit 2 of byte `G+0x58`
  are both clear (`0x00660E56..0x00660E69` and `0x0066101D..0x0066102B`).
- An accepted hit in the height branch of each slot sets bit 3 of
  `u32(C+0x2B74)` (`0x00660EF7`, `0x00661057`).
- The controller constructor leaves bit 2 of `G+0x58` clear
  (`0x007D4A4F..0x007D4A56`). The controller probe `0x007D8840` copies the
  result of `0x0062B8F0` into it (`0x007D88C6..0x007D88DA`).
- `0x0062B8F0` returns false when byte `+0x1FA` of its receiver is nonzero
  (`0x0062B901`). Otherwise it looks up the coordinate of the controller proxy
  and returns true when what it finds there passes `0x0062B750`. When the lookup
  returns several elements, every one of them must pass
  (`0x0062B9B3..0x0062B9DB`).
- The global at `0x0133EFF0` would clear both bits. The one direct write found,
  at `0x00660C33`, stores 0.

INFERRED: `0x0062B8F0` reports that the map around the coordinate is ready. The
objects it tests were not identified.

## Selected actor, slot 165

STATIC, `0x00660D80`.

- When `u32(C+0x118)+0x78` is nonzero and `0x006245D0` returns true, the hit is
  discarded (`0x00660E6F..0x00660E85`).
- With no accepted hit the new height is the current actor height
  (`0x00660E8D..0x00660EA3`).
- With an accepted hit and bit 2 of `u32(C+0x2B74)` clear, the new height is the
  hit height. No rise limit applies (`0x00660EFE..0x00660F0D`).
- With an accepted hit and that bit set, the new height stays the current one
  when `(hit - current) - 2 * s >= 0.0`, and is the hit height otherwise
  (`0x00660F0F..0x00660F67`, zero at `0x01086650`). `s` is the float that
  `0x007D4660` reads from the proxy of `G`, through `0x00AFB2B0`.
- When `0x007D3A80` returns no object there, the term `2 * s` stays 0
  (`0x00660F0F..0x00660F2C`), so with that bit set any rise of zero or more is
  refused.
- Bit 2 of `u32(C+0x2B74)` then takes the accepted hit result
  (`0x00660EBB..0x00660ED3`), and the position is applied through `0x007CE290`.

The first accepted hit after a miss therefore places the selected actor on any
surface the query reaches, above or below it. A later rise of twice `s` or more
is refused. A fall in height has no such test here.

## Other actors, slot 166

STATIC, `0x00660F70`. The height changes only when the top three bits of
`u32(C+0xDC)` are clear or bit 3 of byte `C+0x2AF0` is set
(`0x0066102D..0x0066103F`). Then an accepted hit gives the hit height plus the
[floating offset](chara-turn-and-field-consumers.md#floating-offset) and no
accepted hit keeps the current actor height. Otherwise the supplied height is
kept. This slot has no rise limit.

## Open

- UNPROVED: the values of `C+0x1104` and byte `C+0x1109` for the local player
  after a zone arrival or a server placement. Bit 2 of `C+0xB7D` follows the
  [status ids](status-movement-flags.md#ids-and-flags) that the actor holds. No
  store addressed as a register plus `0x1109`, and no wider store covering that byte,
  was found. A store through the pointer of an embedded object would not show
  in that search.
- UNPROVED: that activation has run for the local player, with no later clear of
  bit `0x200`, when a placement reaches the dispatch.
- UNPROVED: that the position at `H+0x10` on the first update after a placement
  is the received one.
- UNPROVED: the meaning of `s`. The
  [collision page](local-actor-collision-and-fall.md) reads its value as 0.05
  and finds no other writer.
- UNPROVED: what `u32(C+0x118)+0x78` and `0x006245D0` select.
- UNPROVED: no run of the retail client was observed.

## Reproduction

Disassemble `0x007A78E0`, `0x0065B7F0`, `0x00660D80`, `0x00660F70`,
`0x0062B8F0` and `0x007D8840`. Check the order of the dispatch tests, the two
hit gate tests, the branch on bit 2 before the rise comparison and the constant
at `0x01086650`. For the second route, disassemble `0x007B716B..0x007B717B` and
`0x007A77B0`. For the mode 1 gate, disassemble `0x0065F180`, `0x00664890`,
`0x0065B0E0` and `0x00664460`, then search the code section for stores whose
displacement is `0x2B70` or `0x2B71`.
