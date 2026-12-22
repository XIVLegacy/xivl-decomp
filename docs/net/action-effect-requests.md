# Action effect request records 0x00DA, 0x00E0 and 0x00E1

The three records queue a one-target action record on the receiving
`CharaElement` without a combat result. They differ in where the target and the
control halfword come from.

## Input and method

STATIC. Retail `ffxivgame.exe`, 15996808 bytes, image base VA `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs, read with read-only `ghidra` CLI queries. No client was run.
Payload offsets are application offsets, message offset minus `0x10`.

## Layout

| Opcode | Case | Selector, u32 at 0 | Target | Control |
|---|---|---|---|---|
| `0x00DA` | `0x0058CFFA` | read | The receiving actor | 0 |
| `0x00E0` | `0x0058D00A` | read | u32 at 4 | 0 |
| `0x00E1` | `0x0058D020` | read | u32 at 4 | u16 at 8, zero extended |

Bytes past the listed fields are not read by the cases. `0x00DA` calls
`0x0058CAD0`, which supplies the element's own actor ID as the target of
`0x0058C690`. The other two call `0x0058C690` directly.

`0x0058C690` builds a record with the receiving actor as source, the selector as
action ID, one row and that one target. It classifies the selector with
`0x00585800(5, selector)`, stages it through `0x00587370` and pushes it with
`0x005901D0` on the ring at element `+0xA80`. It does not test the selector or
the target.

The class rules are those of the
[combat result classifier](combat-result-element.md#classifier), with fallback
class 5 here. The same page owns the
[staging](combat-result-element.md#staging), where a nonzero control halfword
also calls the logger route. The
[action queue](../actor/action-queue.md) and
[job-change effect](../actor/job-change-effect.md) pages follow a `0x00DA`
record to its scheduler. [Emote animation IDs](../actor/emote-animation-ids.md)
owns the selector packing that emotes use.

The record does not retain the opcode. A `0x00E0` or `0x00E1` with zero control
and the receiver as target stages the same fields as a `0x00DA`.

The closed-gate filter of a `CharaElement` drops all three
([closed gate](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/client-architecture.md#what-a-closed-gate-admits-on-a-charaelement)).

## Retail records

MEASURED. The 54 captures of
`xivl-captures:sources/pcap-1.23b/manifest.yaml`, walked with
`walk_capture_payloads` of
`xivl-captures:tools/extractors/extract_payload_samples.py`.

- 31 `0x00DA` records of 8 application bytes. The most frequent selectors are
  `0x040C9000`, `0x04000FFA` and `0x04000FFB`. The second dword is zero in all of
  them.
- 3 `0x00E1` records of 16 application bytes. Their selector and control
  halfword pairs are `0x0500B000` with 21102, `0x05013000` with 21182 and
  `0x05010000` with 21151.
- No `0x00E0` record.

## Not established

- Whether the unread second dword of `0x00DA` ever carried a value.
- What the logger route does with the control halfword, and whether the value
  is a text ID.
- Behaviour for a target that resolves to no actor.
