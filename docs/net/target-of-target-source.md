# Source of another actor's target

No target-of-target display was found. The traced gameplay consumer of another
actor's target is the `/assist` text command, which reads
`_getLookAtCharacter` on the named actor. For a player that value comes from
s2c `0x00D3`. For an NPC it can also come from the identity dword of s2c
`0x0195`.

## Input and method

STATIC. The target is retail `ffxivgame.exe`, build `2012.09.19.0001`, size
`15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
VA `0x00400000`. Disassembly came from `ghidra` CLI queries and Capstone 5.0.7
over section-mapped reads of the same image. The `xtx__textCommand` sheets
were read from local decodes of the retail install, and the Lua call sites
come from the public script census. Those rows are MEASURED. No client was
run.

| Range | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x006FA690,0x006FA7D7)` | 327 | `484cbbe37253c89927a2445471e051f7af6d6354acd1edede61f5a1b5f98b64c` |
| `[0x0072D000,0x0072D051)` | 81 | `65148fcf4a9db3bfb4a60cfb5b9dfc8ada0a657b30461d1c726a092f09e16ced` |
| `[0x0075C670,0x0075C687)` | 23 | `871860e4541e04c8805567cd8d317789bab68dd6efa45e0b9963b093f951d612` |
| `[0x0058D039,0x0058D052)` | 25 | `3fa7aa2aa4a46d82d03e9ce936f13cbcf000d5a0f1955adca51cd3a13a3bb6ac` |

## The assist command

MEASURED. Row 223 of `xtx__textCommand` is `/assist`, short form `/as`. The
English row of `xtx__textCommand_help` gives the usage `/assist [target name]`
and says that it targets the target of another PC, named with a placeholder
such as `<t>`.

MEASURED. The command 223 branch of
`DesktopWidget.executeTextCommandLocal` calls `_getLookAtCharacter` on the
target and then `setTargetCharacter(1, ...)`
(`xivl-client-scripts:docs/text-command-clause-census.md`, row 223). The
census lists no server request for that row.
`xivl-client-scripts:lua/napi_index.json` records two call sites of
`_getLookAtCharacter`: this one in `widget/desktopwidget_connector` and one in
`commanddebugger/commanddebuggertest`. The debugger script was not traced.

## Identity selection

STATIC. `_getLookAtCharacter` at `0x006FA690` picks an identity as follows.

1. `0x00CC7BE0` tests work key `0x0BBE` (`charaWork.property`), zero-based
   element 2, on the receiver (`0x006FA6C8..0x006FA6E6`). Lua calls that
   element `charaWork.property[3]`, the value that
   [`isBattleCharacter`](../actor/actor-friend-enemy-classification.md)
   returns.
2. When the test passes, receiver virtual `+0xA0` supplies an identity
   (`0x006FA6E8..0x006FA6F8`). The value `0xE0000000`, the dword at
   `0x0130C778`, is ignored.
3. When step 2 did not run, was ignored or returned `0xC0000000`, `0x0075C670`
   returns the dword at CharaElement `+0x12C`.

An identity of `0xC0000000` after these steps returns nil. An identity that
does not resolve to a CharaBase whose byte `+0x5C` is nonzero also returns nil
(`0x006FA740..0x006FA7AF`). There is no fallback from an identity that fails to
resolve.

| Receiver class (RTTI) | Table cell | Virtual `+0xA0` | Returns |
| --- | --- | --- | --- |
| CharaBase, PlayerBase, MyPlayer | `0x00FD5D4C`, `0x00FD5EA4`, `0x00FD78FC` | `0x0071E030` | `0xE0000000`, so step 3 always decides |
| NpcBase | `0x00FD651C` | `0x0072D000` | dword at receiver `+0x154` (`0x0072D027`) |

A scan of the image's RTTI hierarchies found these four classes with CharaBase
as a base. The same natives are listed in the
[presentation native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/d25367a570b2bf5a83db52eac35463b9b99dd351/docs/presentation-native-contract.md#look-at-natives).

## Writers

### Element +0x12C

STATIC. The CharaElement receive case for s2c `0x00D3` copies payload dword 0
to element `+0x12C` (`0x0058D044..0x0058D047`). It applies no identity filter
at that store. The constructor stores `0xC0000000` (`0x0058B56F`). A scan of
`[0x00550000,0x005A0000)` for stores at displacement `+0x12C` found other
hits in that range and identified none as a third write of this CharaElement
field. The hits were not all traced to a class, so this is not an exclusion.

The `0x00DB` case does not write this field. It only fills a look-at record,
which `_getLookAtCharacter` does not read. See
[look-at consumers](../actor/chara-look-at-consumers.md#server-feed).

The `0x00D3` case is admitted only on the full route of the element receive
handler. The gated route discards it, as the same section records.

### NpcBase +0x154

STATIC. The `HateStatusReceiver` apply routine `0x0089D030` writes this dword
from the s2c `0x0195` payload dword 0. The
[target-bar enmity page](../resource/target-bar-enmity.md#npc-fields-and-level-selection)
owns that route and the constructor value 0. The same dword drives the enmity
indicator on the target bar.

## Other displays

MEASURED. The public call census of `widget/TargetParameterWidget`
(`xivl-client-scripts:lua/scripts/widget/targetparameterwidget.calls.json`)
records no `_getLookAtCharacter` call. The
[target caption page](../script/target-caption-text.md) records one
`TextBlock_Name` in its form.

INFERRED. `Label_HateSignal` on that form is not a target-of-target display.
It is driven by a comparison of the NPC dword at `+0x154` with a local
identity, not by a second name. See the
[target-bar enmity page](../resource/target-bar-enmity.md#npc-fields-and-level-selection).

## Server implications

- For `/assist` on a player, the server has to send `0x00D3` with that player
  as the source actor and the player's target in dword 0. Dword 0
  `0xC0000000` makes `/assist` do nothing. `0x00DB` alone does not feed it.
- For an NPC whose `charaWork.property[2]` (zero-based) is set, the `0x0195`
  dword takes precedence over `0x00D3`. The values `0xE0000000` and
  `0xC0000000` fall back to the `0x00D3` value. Every other value is used as
  is. This includes the constructor value 0, so `0x00D3` does not feed
  `/assist` on such an NPC until `0x0195` has supplied one of the two fallback
  values. A value that does not resolve returns nil.

## Not established

- A native widget or name plate that shows another actor's target name was not
  found. The search covered the public call sites of `_getLookAtCharacter`,
  the callers of `0x0075C670` and the text command branch. It is not an
  exhaustive proof of absence.
- Retail server policy for when `0x00D3` is sent for player actors was not
  derived from captures.
- Readers of NpcBase `+0x154` other than the two cited here were not
  searched.
