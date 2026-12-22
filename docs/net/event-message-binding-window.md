# Event messages and the actor binding window

An actor-addressed event message is handled by the actor implementation that is
installed when it arrives. Before the actor's Lua implementation is bound that
is `NullActorImpl`, afterwards it is `LuaActorImpl`. Several messages are kept
by one and dropped by the other, so the arrival order against the binding
decides whether they have any effect.

## Artifact and method

Retail Windows 1.23b `ffxivgame.exe`, size `15996808`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Disassembly, memory reads and cross references
came from the Ghidra CLI. No client ran.

Tiers are STATIC (read from instructions or data), RETAIL (counted in tracked
retail payload samples), INFERRED and UNKNOWN. Payload offsets start after the
16 byte game message header. The switch receives the message view and passes
`view+0x10` on.

## Route

STATIC. `0x004D8860` subtracts `0xCC` from the message opcode and selects a case
through byte table `0x004D8C24` and dword table `0x004D8BC0`. Each case tail
calls a thunk that jumps through one virtual slot of the implementation at
`[E+0x80]`. A null holder skips the call. `NullActorImpl` uses table
`0x00FE02AC` and `LuaActorImpl` uses table `0x00FDFB2C`.

Before the switch, a set byte `E+0x92` together with a true result of
`0x00574AA0` on the holder drops every message except `0x00CC`
(`0x004D8863..0x004D8889`). The meaning of that state is UNKNOWN.

## Slot behaviour

STATIC. "Ignored" means the slot body is `RET 4`: nothing is stored and no
reply is built.

| Opcode | Message | Slot | Before binding (`NullActorImpl`) | After binding (`LuaActorImpl`) |
| --- | --- | ---: | --- | --- |
| `0x012E` | SetTalkEventCondition | 50 | `0x00761B90`, queued on `+0x08` | `0x00759DF0`, ignored |
| `0x012F` | KickEvent | 56 | `0x0076A1B0`, kept on `+0x38` | `0x0076C0D0`, submitted |
| `0x0130` | RunEventFunction | 57 | `0x0075AF00`, ignored | `0x0076C220`, submitted |
| `0x0131` | EndEvent | 58 | `0x0075AF10`, ignored | `0x0076C3B0`, submitted |
| `0x0132` | Command descriptor | 49 | `0x0076CA90`, pending record at `+0x48` | `0x00759DE0`, ignored |
| `0x0133` | GenericData | 59 | `0x007622E0`, queued on `+0x20` | `0x00759E50`, applied |
| `0x0157..0x016A` | SendLog family | 63 | `0x00762460`, queued on `+0x20` | `0x00759FD0`, applied |
| `0x016B` | SetNoticeEventCondition | 51 | `0x00761CA0`, queued on `+0x08` | `0x00759E00`, ignored |
| `0x016C` | SetEmoteEventCondition | 52 | `0x00761E10`, queued on `+0x08` | `0x00759E10`, ignored |
| `0x016F` | Circle push condition | 53 | `0x00761F30`, queued on `+0x08` | `0x00759E20`, ignored |
| `0x0170` | Fan push condition | 54 | `0x00762060`, queued on `+0x08` | `0x00759E30`, ignored |
| `0x0175` | Trigger box push condition | 55 | `0x007621A0`, queued on `+0x08` | `0x00759E40`, ignored |

The SendLog thunk `0x00575E30` has its own shape and reaches slot 63
(`+0xFC`).

`0x016D`, `0x016E` and `0x0171..0x0174` take the default case of this switch.
The first two are handled
[elsewhere](item-transaction-failure-and-ordering.md) and the last four have
[no consumer found](opcode-handling-bounds.md#zone-down).

## Binding order

STATIC. `0x0076C8D0`, called from `0x00574880` and `0x00774745`, moves the
retained work in this order:

1. Each kick on `+0x38` is appended to the
   [order receiver queue](../event/order-receiver-retry-queue.md)
   (`0x0076C8FF..0x0076C9F3`).
2. Queue `+0x08`, the condition receivers, drains from the front
   (`0x0076CA06`).
3. Queue `+0x20` drains from the front (`0x0076CA10`). It also holds
   [SetEventStatus](set-event-status.md).

The `0x0132` record moves separately, as
[the command record page](../input/chara-selection-producers.md#pending-native-command-record-input)
describes.

INFERRED. A kick queued before binding runs after the queued conditions are
registered, because step 1 only appends it to a queue that a later scheduling
pass consumes.

## Consequences for a server

These follow from the table (STATIC for the slot bodies, INFERRED as server
rules).

- Send every `0x012E`, `0x016B`, `0x016C`, `0x016F`, `0x0170` and `0x0175` of an
  actor before the message that binds its Lua implementation. A later one has
  no effect. Changing a registered condition at run time is done with
  [`0x0136`](set-event-status.md).
- A `0x0130` or `0x0131` that arrives before binding is lost. The client builds
  no refusal reply for it.
- A `0x012F`, `0x0133` or SendLog message that arrives before binding is held.

A conditional reset can install a fresh implementation, as
[receiver dispatch](actorimpl-receiver-dispatch.md) records. When a retail
server relied on that to register conditions again is UNKNOWN.

## Condition payloads

Each condition message has its own field page:

| Opcode | Application bytes | Fields |
| --- | ---: | --- |
| `0x012E` | 40 | [Talk](../event/talk-condition-receiver.md) |
| `0x016B` | 40 | below |
| `0x016C` | not observed | [Emote](../event/npc-emote-condition-wire.md#s2c-0x016c-fields) |
| `0x016F` | 56 | [Circle](../event/push-condition-receivers.md#circle-receiver-field-layout) |
| `0x0170` | 64 | [Fan](../event/push-condition-receivers.md#fan-factory-payload-layout) |
| `0x0175` | 64 | [Trigger box](../event/trigger-box-reactions.md#receiver-fields-from-the-0x0175-payload) |

The byte counts are RETAIL, the sample sizes of
`xivl-captures:derived/payload_samples.json`. No decoder above reads a payload
length.

### 0x016B

STATIC. Decoder `0x00761CA0`.

| Payload | Width | Load | Receiver | Use |
| ---: | --- | --- | --- | --- |
| `0x00` | u8 | `0x00761D3A` | `+0x58` through `0x0075AEE0` | Priority. 0 is replaced by `byte[0x01355296]`. Stored only by the Block leaf, at condition `+0x5C`. |
| `0x01` | u8 | `0x00761D2B` | `+0x59` through `0x0078DDE0` | Leaf selector, compared with `byte[0x0134C3FE]`. Equal builds the Block leaf. |
| `0x02` | C string | `0x00761CF7` | `+0x04` | Condition name. |

- The name length argument is `dword[0x00F67298]` (`0xFFFFFFFF`), so the client
  runs an unbounded string length. An EventStart copies 32 bytes of the name, so
  keep it to 31 bytes and a NUL.
- Neither byte is range checked. Every selector value other than the cell value
  builds the NonBlock leaf.
- The append is a push back with no replace of an equal name. A lookup by name
  returns the first one.
- The [status condition receivers](../event/status-condition-receivers.md) page
  owns the apply and the director or plain actor container.

RETAIL. The 59 tracked samples, a capped set, carry (byte 0, byte 1) = (0, 1)
46 times, (14, 0) 12 times and (4, 0) once. INFERRED, resting on the selector
cell reading its image value 0: the first group is NonBlock and the other two
are Block with priority 14 and 4. Names are zero filled by the extractor.

## Not established

- The run time writers of `byte[0x0134C3FE]` and `byte[0x01355296]`.
- What sets `E+0x92` and what `0x00574AA0` tests.
- Retail behaviour when a condition arrives after binding. No capture was
  matched against this question.
- Other erase paths of the condition vectors.

## Reproduction

Read 400 bytes at `0x004D8BC0` and 260 bytes each at `0x00FE02AC` and
`0x00FDFB2C`. Disassemble `0x004D8860`, the thunks `0x00574FC0` to
`0x00575060` and `0x00575E30`, the slot bodies in the table, and `0x0076C8D0`.
