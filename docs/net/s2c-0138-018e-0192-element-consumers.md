# s2c 0x0138, 0x018E and 0x0192 element consumers

All three opcodes have a client consumer. `0x0138` reaches the timing packet
receiver (`_onReceiveTimingPacket`), `0x018E` reaches the system flag receiver
and `0x0192` reaches the play time limit receiver. `0x0192` is acted on only
when the client language dword is 4 or 5.

## Input and method

| Item | Identity |
|---|---|
| Executable | retail `ffxivgame.exe`, FINAL FANTASY XIV 1.23b |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | `ghidra-cli` disassembly and xrefs, `zword` disassembly and RTTI, file-backed reads of tables and literals |

All addresses are VA. Payload offsets are relative to the application payload,
which starts at message `+0x10`. Analysis was static, with no client
execution.

Script observations use the decompiled corpus that
`xivl-client-scripts:manifests/scripts.json` identifies at
`396bb1acdf23bccbe21bb3660c2293c65d7abdd3`:
`chara/player/playerbaseclass.lua`
(`6226b3fa15dfdbad279b7dba453f8a3b76fcb8b68bad6e14f5403d52987f76e4`),
`widget/desktopwidget_connector.lua`
(`9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01`) and
`actorbaseclass.lua`
(`6597174c9dcab11381c2a62275f19a12d22fa171a73793c17ed234a6915a9377`).
They are decompiler renderings of the shipped scripts.

Labels:

- STATIC: read from instructions or data at the cited address.
- SCRIPT: read from the decompiled script named above.
- INFERRED: a reading that joins static facts. The join is stated.
- UNKNOWN: not established.

## Admission by element class

STATIC. The dispatcher `0x004DC690` looks up the element by key and calls its
slot 9, as [Receive dispatcher ranges](receive-dispatch-ranges.md) records. A
lookup miss drops the packet.

| Element receive routine | Treatment of `0x0138`, `0x018E`, `0x0192` |
|---|---|
| `CharaElement` `0x0058CCA0`, `0x004D8830` returned nonzero | Selector `0x0058D330`, byte table `0x0058D994`, default `0x0058D675`, which calls `0x004D8860` |
| `CharaElement` `0x0058CCA0`, `0x004D8830` returned 0 | Byte table `0x0058D8C4` sends all three to `0x0058D67D`. They are discarded, not queued |
| `MapLayoutElement` `0x0059CED0` | Opcode minus 5 exceeds `0xD4`, so `0x0059CFD4` calls `0x004D8860` |
| Element classes whose vtable slot 9 is `0x004D8860` itself | The three cases run directly |

The last row comes from the data references to `0x004D8860`, named by RTTI.
They include `RaptureElement`, `DaemonElement`, `XamlElement`, `FormElement`,
`WidgetElement`, `CameraElement`, `MainElement`, `TargetElement`,
`EffectElement` and `LightElement`, among others. The only direct calls to
`0x004D8860` are the two in the table (`0x0058D678`, `0x0059CFD5`). Whether
any class in the last row holds a nonzero `+0x80` was not traced.

The [rebuild gate](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/client-architecture.md)
therefore matters for ordering. A packet of these three opcodes that reaches a
`CharaElement` while its gate is closed is lost.

`0x004D8860` applies these checks before the case:

1. When element byte `+0x92` and dword `+0x80` are nonzero and `0x00574AA0`
   returns true, only opcode `0x00CC` is handled.
2. Each of the three cases returns without effect when dword `+0x80` is null.

| Opcode | Case | Thunk | Actor implementation slot | `LuaActorImpl` | `NullActorImpl` |
|---|---:|---:|---:|---:|---:|
| `0x0138` | `0x004D8A1A` | `0x005750F0` | `+0xF4` | `0x00759F50` | `0x007623A0` |
| `0x018E` | `0x004D8B1E` | `0x00575120` | `+0x100` | `0x0075A060` | `0x00762520` |
| `0x0192` | `0x004D8B3A` | `0x00575130` | `+0x104` | `0x0075A0E0` | `0x007625E0` |

`0x007623A0` builds a `SetTargetTimeReceiver` from the same three dwords and
hands it to `0x007945A0` instead of applying it. The later replay was not
traced for any of the three `NullActorImpl` slots.

## s2c 0x0138: timing packet

### Payload

STATIC. `0x00759F50` passes three dwords to the constructor `0x0089DFA0` of
`SetTargetTimeReceiver`. The apply routine is `0x008A04B0`.

| Offset | Width | Read as | Use |
|---:|---:|---|---|
| `+0x00` | 4 | unsigned | Target time, whole seconds |
| `+0x04` | 4 | unsigned | Target time, milliseconds. No range check |
| `+0x08` | 2 | unsigned | Kind |
| `+0x0A` | 2 | signed (`SAR 16` at `0x008A0502`) | Flag, passed to the script |

The fixed payload extent is UNKNOWN. The client reads 12 bytes. It performs no
actor class cast.

This differs from `xivl-client-structs` record `BCS-S-0433`, which states that
the upper half of the third dword is masked away. Only the kind is masked. The
upper half is pushed to both timing paths (`0x008A056E`, `0x008A05A7`).

### Timing

STATIC. The client computes
`delta = seconds * 1000 + milliseconds - now` as a signed 64-bit value. `now`
comes from `0x0075BDA0`, the
[cast timing clock](../actor/cast-timing-clock.md#native-clock-model) in
milliseconds.

| `delta` in ms | Action | Seconds argument |
|---|---|---|
| below 0 | Call the script now | `delta / -1000.0` (constant at `0x01057520`), the lateness |
| 0 to 32 | Call the script now | `0.0` |
| above 32 | Create a timer of `delta` ms | `0.0` when the timer calls |

The timer is `anonymous namespace'::Timer`, derived by RTTI from
`Component::Lua::GameEngine::LuaTimer` (vtable `0x010573E8`). `0x00CC8510`
passes it to `0x00CD70B0`, which files it under the addressed script object.
Its slot 1 `0x008A2DF0` calls the same script routine as the immediate path.

STATIC. `0x00CD6B50` compares the elapsed `timeGetTime` value, taken from the
start stored at timer `+0x20`, with the duration at `+0x10`. Once the elapsed
value is at least the duration it calls slot 1 (`0x00CD6B83`) and returns true,
because the byte at `+0x31` was copied from the global `0x0130CF06` that it is
compared with. Its only direct caller is the timer walk `0x00CD6E60` (`0x00CD6F67`). The wait is
therefore measured on `timeGetTime`, not on the cast timing clock that set
`delta`.

Two behaviors apply to the deferred path only:

- The timer keeps only the low byte of the kind (`+0x30`). The immediate path
  passes all 16 bits.
- `0x00CD6C10` tests that byte against 1 to 8 and reports a range error through
  `0x00CD5B60(1, 8)` otherwise. Whether the report stops the insert is UNKNOWN.

`0x00CD70B0` removes the first existing timer of the same script object with the
same kind byte before it inserts the new one (STATIC). An immediate call does
not reach this routine, so it does not cancel a pending timer (STATIC for the
call graph, from the single caller of `0x00CC8510` at `0x008A0621`).

### Script callback

STATIC. `0x008A0370` raises `_onReceiveTimingPacket` (literal `0x01057268`) on
the addressed element's script object with three arguments in this order:
seconds (number), kind (integer), flag (integer).

SCRIPT. `PlayerBaseClass._onReceiveTimingPacket` forwards to
`desktopWidget:showGauge(self, kind, seconds, flag)`.
`DesktopWidget.showGauge` reads none of the four values. It only calls
`updateActionMenuWidget(false)`. No other effect of this opcode on a player was
found in these two routines. The script registry also lists the callback on
`ActorBaseClass`, where its body is empty.

### Relation to 0x00D3

STATIC. The only direct call to the thunk `0x005750F0` is at `0x004D8A2C`, the
`0x0138` case. The `0x004D8860` case table sends `0x00D3` to the common exit
`0x004D8BBB`, and the `CharaElement` case for `0x00D3` is the
[look-at target write](../actor/chara-look-at-consumers.md#server-feed). These
routines do not support an identification of `0x00D3` with
`SetTargetTimeReceiver`.

## s2c 0x018E: system flag word

The apply path and `_onChangeSystemFlag` are owned by
[status record slot reads](../actor/status-record-slot-reads.md#system-flag-word).
Two points extend it:

- STATIC. The whole dword at `+0x00` (`0x0075A08A`) reaches the stored word.
  The `SetRetainerStarPacket` layout `BCS-S-0281` names only the first byte and
  leaves the other seven bytes uninterpreted, so it understates the read by
  three bytes.
- STATIC. The `CharaBase` cast at `0x0089CA80` has no null test before the jump
  to `0x006FAE70`. INFERRED: an element whose script object is not a
  `CharaBase` faults, because `0x006EEC00` then reads `+0xDC` from a null
  pointer.

## s2c 0x0192: play time limit notice

### Language gate

STATIC. Before the thunk, the case at `0x004D8B3A` calls `0x004B68A0` on the
object at `[element+0x7C]+0x4F4`, twice at most. It continues only when the
result is 4 or 5. Every other value returns with no state write and no script
call.

INFERRED. The result is the client language dword, where 4 is `chs` and 5 is
`cht`, so clients in `ja`, `en`, `de` or `fr` ignore this opcode.
`0x004B68A0` is the `+0x20` language getter recorded in
[the language token](../resource/sqwt-form-locale-resolution.md#the-language-token).

STATIC. The container constructor `0x004DBF40` stores its fifth argument at
`+0x4F4`, as [appearance dirty apply](../actor/appearance-dirty-apply.md)
records. In `0x004B2DF0` that argument is the ESI loaded at `0x004B2E2B`. The
same ESI is the object of the language getter call at `0x004B3306` and the push
at `0x004B3694`. The stored object is therefore the startup options object.
That `[element+0x7C]` is this container was not traced, which is why the
language reading stays INFERRED.

### Payload and native effects

STATIC. `0x0075A0E0` reads one unsigned byte, the kind, at `+0x00`. The fixed
payload extent of 8 bytes is recorded by `BCS-S-0293`.

`0x0089C8B0` casts the script object to `MyPlayer` and jumps to `0x00704230`
with no null test.

First, `0x00704230` writes a tier by kind through `0x0076A810`:

| Kind | Tier | Script argument (kind + 1) |
|---:|---:|---:|
| 0, 1 | 0 | 1, 2 |
| 2, 3 | 1 | 3, 4 |
| 4 | 2 | 5 |
| 5 to 255 | not written (unsigned `JA` at `0x00704286`) | 6 to 256 |

The tier is stored as an integer in element 50 of the vector reached through
`[[[0x00CC7510 result]+4]+0xDC]+8`. INFERRED: this is the
[rich-text global parameter vector](../resource/rich-text-global-parameters.md#gp-02-seed-values),
whose element 50 is seeded to 0, because the holder shape and the accessor
`0x008A68A0` match. No text row that reads element 50 was identified.

Second, `0x00CC7780` looks for `_onReceiveLimitAddicted` on `PlayerBaseClass`.
When it is found, `0x00CC7A90` raises it on the cast result with the integer
kind + 1. The tier write comes first and does not depend on this lookup.
STATIC: a null receiver makes the dispatcher read address `0x7F` when the
error handler byte is clear
([The wrapper](../script/lua-callback-dispatcher.md#the-wrapper)). Whether
this caller tests the cast result before the call was not traced.

### Script effect

SCRIPT. `PlayerBaseClass._onReceiveLimitAddicted` acts on 1 to 5 and does
nothing for any other value. Each arm appends a log line and then calls
`desktopWidget:openWarningInformDialogWidget`.

| Argument | `worldMaster` text row | Row parameter |
|---:|---:|---:|
| 1 | 25252 | 1 |
| 2 | 25252 | 2 |
| 3 | 25253 | none |
| 4 | 25254 | none |
| 5 | 25255 | none |

The log call frames and English row availability are in
[Player LogControl producers](../script/logcontrol-player-producer.md#player-call-frames).

## Not established

- Retail use of any of the three opcodes. `xivl-opcodes:opcodes.json` lists no
  observation for them.
- The meaning of the timing packet kind values and flag.
- Whether a retail server ever addressed `0x0192` or `0x018E` to an actor other
  than the local player.
- How often the timer walk `0x00CD6E60` runs.
