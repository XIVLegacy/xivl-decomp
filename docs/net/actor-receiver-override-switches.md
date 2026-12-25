# Actor receiver overrides with their own opcode switches

Two element classes replace the base element receive routine `0x004D8860` in
virtual slot 9: `CharaElement` with `0x0058CCA0` and `MapLayoutElement` with
`0x0059CED0`. Each carries its own opcode switch whose default arm passes the
packet to the base routine. In `CharaElement` an admission filter sits in
front of the switch and can exit first. This page is the case index of both
switches.
Most arms already have an owning page, which the tables link. The arms without
one are recorded here.

## Identity and method

The executable is retail `ffxivgame.exe`, FINAL FANTASY XIV 1.23b,
`15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VA. Instructions were listed with
`llvm-objdump -d`. Jump tables, vtable cells and RTTI names were read from the
file bytes with a Python script that maps VA to file offset through the PE
section table. Slot holders were counted from
`config/ffxivgame.vtable_slots.jsonl`. Analysis was static, with no client
execution.

P is the native packet view that slot 9 receives. The opcode is the word at
P+2. Application offsets count from P+`0x10`.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| `0x0058CCA0` is slot 9 of the `CharaElement` table `0x00FA7C50`, and `0x0059CED0` is slot 9 of the `MapLayoutElement` table `0x00FAAD88`. Each function is referenced by that one cell only | STATIC | [Owners](#owners) |
| The slot they replace holds `0x004D8860` in the `RaptureElement` table and in 24 further catalogued tables | STATIC | [Owners](#owners) |
| No other catalogued element table of that shape replaces slot 9 | INFERRED | [Owners](#owners) |
| The `MapLayoutElement` switch has cases for `0x0005`, `0x000D`, `0x0010`, `0x00D8` and `0x00D9` only | STATIC | [MapLayoutElement switch](#maplayoutelement-switch) |
| The `0x00D8` and `0x00D9` cases of `MapLayoutElement` return without reading the packet and without calling the base routine | STATIC | [MapLayoutElement switch](#maplayoutelement-switch) |
| The `CharaElement` case selection has 48 opcodes with their own case: `0x000F`, the 22 opcodes of `0x00CE..0x00E5` less `0x00D1..0x00D2`, `0x0134`, and 24 opcodes from `0x0135` to `0x01A7` | STATIC | [CharaElement case selection](#charaelement-case-selection) |
| The `0x0194`, `0x019C`, `0x019D`, `0x019F` and `0x01A5` arms push the application payload pointer and call thunks that jump through vtable offsets `0x11C`, `0x128`, `0x12C`, `0x134` and `0x140` (slots 71, 74, 75, 77 and 80) of the object behind element `+0x80` | STATIC | [Arms without an earlier locator](#arms-without-an-earlier-locator) |
| The `LuaActorImpl` slot 77 routine `0x0075A630` reads three dwords at application offsets 0, 4 and 8 for `0x019F` | STATIC | [Arms without an earlier locator](#arms-without-an-earlier-locator) |

## Owners

STATIC. Cell `0x00FA7C74` holds `0x0058CCA0`. It is cell 9 of the table at
`0x00FA7C50`, whose locator dword at `0x00FA7C4C` points to `0x01148980`. That
locator has offset 0 and a type descriptor at `0x01269CC0` named
`.?AVCharaElement@Chara@Element@Main@Application@@`.

STATIC. Cell `0x00FAADAC` holds `0x0059CED0`. It is cell 9 of the table at
`0x00FAAD88`, whose locator dword at `0x00FAAD84` points to `0x01149728`. That
locator has offset 0 and a type descriptor at `0x0127184C` named
`.?AVMapLayoutElement@Map@Element@Main@Application@@`.

STATIC. A search of the whole file for each function address as a
little-endian dword finds one hit apiece, the two cells above. The base value
`0x004D8860` occurs 25 times. All 25 are slot 9 cells in
`config/ffxivgame.vtable_slots.jsonl`, the first being `0x00F9115C` in the
`Application::Main::RaptureElement` table `0x00F91138`. The other holders are
element classes under `Application::Main::Element`, among them
`DaemonElement`, `XamlElement`, `FormElement`, `WidgetElement`,
`EffectElement`, `LightElement` and the `System` elements.

INFERRED. Among catalogued tables that share at least slots 1, 2, 5, 11, 12 and
13 with the `RaptureElement` table, only these two hold a different slot 9.
The comparison uses the slot catalog, not a walk of the RTTI base class
arrays, so a table with a different slot pattern is outside it.

The route into slot 9 is owned by
[receive dispatcher ranges](receive-dispatch-ranges.md#element-routed-opcodes).
The base switch `0x004D8860` and its opcode to slot map are owned by
[actor pre-bind state](../actor/actor-pre-bind-state.md) and
[receiver dispatch](actorimpl-receiver-dispatch.md).

## MapLayoutElement switch

STATIC. `0x0059CED0` reads the opcode at `0x0059CED7`, subtracts 5 and
compares with `0xD4` (`0x0059CEDB..0x0059CEE5`). In range, the byte table
`0x0059CFF4` selects one of five dwords at `0x0059CFE0`. Out of range, and for
every in-range opcode whose byte is 4, control reaches `0x0059CFD4`, which
passes P to `0x004D8860`. There is no admission predicate in front of this
switch.

| Opcode | Byte | Target | What the arm does | Owner |
|---:|---:|---|---|---|
| `0x0005` | 0 | `0x0059CEF9` | Reads dwords at application 0 and 4 and the byte at 8 | [Seam layout staging](seam-layout-staging.md), [setmap layout inputs](../resource/setmap-layout-and-actor-inputs.md) |
| `0x000D` | 1 | `0x0059CF79` | Reads the word at application 0 and the byte at 2 | [Weather transition runtime](weather-transition-runtime.md) |
| `0x0010` | 2 | `0x0059CFC4` | Stores the byte at application 0, zero extended, at element `+0xF0` | [Ambient Garlean fleet](../resource/ambient-garlean-fleet.md) |
| `0x00D8`, `0x00D9` | 3 | `0x0059CF73` | Restores three registers and returns | This page |
| Every other opcode | 4 | `0x0059CFD4` | Calls `0x004D8860` with P | [Receiver dispatch](actorimpl-receiver-dispatch.md) |

STATIC. `0x0059CF73` is the shared epilogue of the `0x0005` arm one byte past
its `pop ebp`. The instructions there are three pops and `ret 4`. A `0x00D8` or
`0x00D9` packet resolved to a `MapLayoutElement` is therefore consumed with no
read and no effect in this routine. The `CharaElement` cases for the same two
opcodes are owned by
[map object binding requests](map-object-binding-requests.md).

## CharaElement admission filter

STATIC. `0x0058CCA0` calls the predicate `0x004D8830` at `0x0058CCE5`. A
nonzero AL jumps from `0x0058CCEC` to the case selection `0x0058CD21`. A zero
result runs a filter first. The predicate is owned by
[combat result element](combat-result-element.md#admission). The filter result
per opcode is tabulated in
`xivl-client-structs:docs/client-architecture.md`, section "What a closed gate
admits on a CharaElement". The table bytes read here agree with that table.

| Range | Byte table | Dword table | Opcodes that continue to `0x0058CD21` |
|---|---|---|---|
| `0x000F..0x00E3` | `0x0058D6B0` | `0x0058D6A4` | `0x000F`, `0x00CC`, `0x00E2`, `0x00E3`, and `0x00CE` through `0x0058CD17` when the dword at P+`0x14` is `0xFFFFFFFF` |
| `0x0134` | none | none | Compared at `0x0058CCF2`, continues |
| `0x0137..0x01A0` | `0x0058D8C4` | `0x0058D8BC` | `0x0137`, `0x0144`, `0x0145`, `0x0197`, `0x01A0` |

STATIC. Every other opcode jumps to the exit `0x0058D67D`. Opcodes `0x0135`
and `0x0136` fall below the second range base, and opcodes above `0x01A0`
exceed its bound `0x69`.

## CharaElement case selection

STATIC. The selection at `0x0058CD21` uses byte table `0x0058D7E4` and dword
table `0x0058D788` for `0x000F..0x00E5`, a direct branch for `0x0134`, and byte
table `0x0058D994` with dword table `0x0058D930` for `0x0135..0x01A7`. The
default of both tables is `0x0058D675`, which passes P to `0x004D8860`.

| Opcode | Target | Owner |
|---:|---|---|
| `0x000F` | `0x0058CD71` | [Low opcode pair staging](low-opcode-pair-staging.md) |
| `0x00CE` | `0x0058CE03` | [Position report cadence](../actor/position-report-cadence.md), [seam layout staging](seam-layout-staging.md) |
| `0x00CF` | `0x0058CEF7` | [Remote actor auto-move](../actor/remote-actor-auto-move.md) |
| `0x00D0` | `0x0058D052` | [Remote actor auto-move](../actor/remote-actor-auto-move.md) |
| `0x00D3` | `0x0058D039` | [Chara look-at consumers](../actor/chara-look-at-consumers.md) |
| `0x00D4` | `0x0058CFBC` | [Heading records](../actor/heading-records-d4-d5.md) |
| `0x00D5` | `0x0058CFDB` | [Heading records](../actor/heading-records-d4-d5.md) |
| `0x00D6`, `0x00D7` | `0x0058D0C6` | [Appearance path decoder](../actor/appearance-path-decoder.md) |
| `0x00D8` | `0x0058D2F2` | [Map object binding requests](map-object-binding-requests.md) |
| `0x00D9` | `0x0058D307` | [Map object state after zone-in](../resource/map-object-state-after-zone-in.md) |
| `0x00DA` | `0x0058CFFA` | [Job change effect](../actor/job-change-effect.md) |
| `0x00DB` | `0x0058D1A1` | [Chara look-at consumers](../actor/chara-look-at-consumers.md) |
| `0x00DC` | `0x0058D1CE` | [Chara look-at consumers](../actor/chara-look-at-consumers.md) |
| `0x00DD` | `0x0058D1F8` | [Chara look-at consumers](../actor/chara-look-at-consumers.md) |
| `0x00DE` | `0x0058D21B` | [Chara look-at consumers](../actor/chara-look-at-consumers.md) |
| `0x00DF` | `0x0058D229` | [Chara look-at consumers](../actor/chara-look-at-consumers.md) |
| `0x00E0` | `0x0058D00A` | [Action queue](../actor/action-queue.md) |
| `0x00E1` | `0x0058D020` | [Action queue](../actor/action-queue.md) |
| `0x00E2` | `0x0058CD81` | [0xE2 selector state](e2-selector-state.md) |
| `0x00E3` | `0x0058CDF3` | [0x00E3 state index](e3-state-index.md) |
| `0x00E4` | `0x0058D158` | [s2c 0x00E4, 0x0135 and 0x0176](s2c-00e4-0135-0176.md) |
| `0x00E5` | `0x0058D246` | [0x00E5 field staging](e5-field-staging.md) |
| `0x0134` | `0x0058D319` | [State callback fire contracts](../script/state-callback-fire-contracts.md) |
| `0x0135` | `0x0058D4D0` | [s2c 0x00E4, 0x0135 and 0x0176](s2c-00e4-0135-0176.md) |
| `0x0139` | `0x0058D553` | [Combat result element](combat-result-element.md) |
| `0x013A` | `0x0058D565` | [Combat result element](combat-result-element.md) |
| `0x013B` | `0x0058D577` | [Combat result element](combat-result-element.md) |
| `0x013C` | `0x0058D541` | [Combat result element](combat-result-element.md) |
| `0x0144` | `0x0058D44B` | [Battle NPC body parts](../actor/battle-npc-body-parts.md) |
| `0x0145` | `0x0058D4C0` | [Receiver dispatch](actorimpl-receiver-dispatch.md) |
| `0x0177` | `0x0058D45B` | [Status wire translation](../actor/status-wire-translation.md) |
| `0x0179` | `0x0058D488` | [Status snapshot input](status-snapshot-input.md) |
| `0x0194` | `0x0058D589` | This page |
| `0x0197` | `0x0058D34C` | [Mount and dream state](mount-and-dream-state.md) |
| `0x0199` | `0x0058D423` | [Mount and dream state](mount-and-dream-state.md) |
| `0x019A` | `0x0058D59D` | [Player achievement titles](../script/player-achievement-titles.md) |
| `0x019B` | `0x0058D5B1` | [Player achievement titles](../script/player-achievement-titles.md) |
| `0x019C` | `0x0058D5C5` | This page |
| `0x019D` | `0x0058D5D9` | This page |
| `0x019E` | `0x0058D5ED` | [Player achievement titles](../script/player-achievement-titles.md) |
| `0x019F` | `0x0058D601` | This page |
| `0x01A0` | `0x0058D3BE` | [Mount and dream state](mount-and-dream-state.md) |
| `0x01A1` | `0x0058D437` | [Mount and dream state](mount-and-dream-state.md) |
| `0x01A2` | `0x0058D612` | [Job quest triple receiver](../event/job-quest-triple-receiver.md) |
| `0x01A4` | `0x0058D623` | [Peer player job initialization](../actor/peer-player-job-initialization.md) |
| `0x01A5` | `0x0058D634` | This page |
| `0x01A7` | `0x0058D645` | [Mount and dream state](mount-and-dream-state.md) |

STATIC. Opcodes inside the table ranges that take the default are
`0x0010..0x00CD`, `0x00D1`, `0x00D2`, `0x0136`, `0x0137`, `0x0138`,
`0x013D..0x0143`, `0x0146..0x0176`, `0x0178`, `0x017A..0x0193`, `0x0195`,
`0x0196`, `0x0198`, `0x01A3` and `0x01A6`. Opcodes below `0x000F` and above
`0x01A7` reach the same default through the bound checks at `0x0058CD41` and
`0x0058D338`.

## Arms without an earlier locator

STATIC. Five arms have the same shape. Each loads the pointer at element
`+0x80` into ECX, pushes P+`0x10` and calls a thunk. Each thunk loads the
object pointer from `[ECX]`, loads that object's vtable and jumps through one
slot. The thunks do not fix the class of that object. That it is a
`LuaActorImpl` (`0x00FDFB2C`) or a `NullActorImpl` (`0x00FE02AC`) is owned by
[receiver dispatch](actorimpl-receiver-dispatch.md). The cells of those two
tables at each slot are listed.

| Opcode | Arm | Thunk | Slot offset | Slot | `LuaActorImpl` cell | `NullActorImpl` cell |
|---:|---|---|---:|---:|---|---|
| `0x0194` | `0x0058D589` | `0x00575190` | `0x11C` | 71 | `0x00FDFC48` = `0x0075A400` | `0x00FE03C8` = `0x0076CEA0` |
| `0x019C` | `0x0058D5C5` | `0x005751D0` | `0x128` | 74 | `0x00FDFC54` = `0x0075A4B0` | `0x00FE03D4` = `0x0076D010` |
| `0x019D` | `0x0058D5D9` | `0x005751E0` | `0x12C` | 75 | `0x00FDFC58` = `0x0075A530` | `0x00FE03D8` = `0x0076D0E0` |
| `0x019F` | `0x0058D601` | `0x00575200` | `0x134` | 77 | `0x00FDFC60` = `0x0075A630` | `0x00FE03E0` = `0x0075AF20` |
| `0x01A5` | `0x0058D634` | `0x00575230` | `0x140` | 80 | `0x00FDFC6C` = `0x0075A730` | `0x00FE03EC` = `0x00762860` |

The receiver named for each slot is in the
[recovered slot map](actorimpl-receiver-dispatch.md#recovered-slot-map-luaactorimpl).
Payload and state for four of them have owners:
[grand company promotion](../event/grand-company-promotion.md) and
[player profile work accessors](../event/player-profile-work-accessors.md) for
`0x0194`, [player achievement titles](../script/player-achievement-titles.md)
for `0x019C` and `0x019D`, and
[armoire storage state](armoire-storage-state.md) for `0x01A5`. What each slot
does before the actor is bound is in
[actor pre-bind state](../actor/actor-pre-bind-state.md).

STATIC. For `0x019F` the `LuaActorImpl` cell `0x0075A630` reads the dwords at
application offsets 0, 4 and 8 (`0x0075A65A..0x0075A660`) and passes them in
that order to the constructor `0x0089C700`, which stores them at receiver
`+4`, `+8` and `+0xC` and installs the table `0x010572D0`. The RTTI name of
that table is
`.?AVAchievementAchievedCountReceiver@Network@Command@Client@Script@Lua@Application@@`.
`0x0075A630` then calls `0x0089C7C0`, cell 1 of that table, at `0x0075A682`.
`0x0089C7C0` passes the three stored dwords, after one leading argument, to
`0x00704690` (`0x0089C7DB..0x0089C7F1`). The `NullActorImpl` cell
`0x0075AF20` is a bare `ret 4`. The meaning of the three dwords is not
established here.

## Server implications

These are leads for a server implementation. They follow from the static
reads above and were not observed against a live client.

- `0x00D8` and `0x00D9` delivered to a `MapLayoutElement` return from its
  slot 9 routine with no read and no write. The cases that read them are the
  `CharaElement` ones.
- `0x019F` delivered while the object behind element `+0x80` is a
  `NullActorImpl` reaches a bare return. See
  [dropped before bind](../actor/actor-pre-bind-state.md#dropped-before-bind).
- An opcode with no case in the `MapLayoutElement` switch reaches the base
  routine, whose own table decides. The same holds for `CharaElement` only
  when the opcode gets past the admission filter. With a zero predicate
  result every opcode outside the filter's admitted set exits at
  `0x0058D67D` without reaching the base routine.

## Open

- Which actor ids resolve to a `MapLayoutElement` in the element registry, and
  whether a retail server ever addressed `0x00D8` or `0x00D9` to one.
- The meaning of the three `0x019F` dwords and the body of `0x00704690`.
- Whether an element class outside the slot pattern used in
  [Owners](#owners) replaces the same virtual slot. The RTTI base class arrays
  were not walked.
- The arm bodies owned by other pages are not restated here. This page
  establishes only their table targets.
- The first argument that `0x0089C7C0` passes to `0x00704690` ahead of the
  three `0x019F` dwords, and the object it is called on, are not traced.
