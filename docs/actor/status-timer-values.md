# Status timer values

What `getStatus`, `getStatusTime` and `getStatusLostTime` return to Lua, the
clock they are measured against, and the value of a slot that has no timer.

## Evidence identity

- Binary: `ffxivgame.exe` retail 1.23b, image base `0x00400000`, size
  `15996808`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
  Addresses are VAs. Tools: Ghidra 12.1.4 through the `ghidra` CLI.
- Script bytecode: the retail `.le.lpb` files under `client/script/`, unwrapped
  and listed with a local Lua 5.1 instruction dumper. `main` function names
  follow the `SETTABLE` that installs each closure.

| Script | Client-relative LPB | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `chara/charabaseclass` | `client/script/729s9/729s989r57y9rr.le.lpb` | 13821 | `c7cd1dad84f7d9b723f5a10fb66108da9d9d6ef5d7c15186b48ec55092465238` |
| `chara/charabaseclass_battle` | `client/script/729s9/729s989r57y9rr_89qqy5.le.lpb` | 14538 | `ef6a85336b605cb404428efbc711cdf54c5b39a34f7cb9f18dab480568b650c3` |

- Tiers: STATIC is read from instructions, bytecode or script text. MEASURED is
  computed from retail captures. INFERRED needs the stated assumption.

## The three methods

STATIC.

| Lua method | Defined in | Result |
| --- | --- | --- |
| `getStatus(slot)` | `charabaseclass` | Returns `_getSubStatStatus(slot)`: the status object in the 1-based slot, or nil |
| `getStatusTime(status)` | `charabaseclass` | Returns `charaWork.statusShownTime[slot]` for the slot that holds `status` |
| `getStatusLostTime(status)` | `charabaseclass_battle` | Tail calls `getStatusTime(status)` and adds nothing |

No other script in the retail set defines any of the three.

The argument of `getStatusTime` is a status object, not a slot or a status id.
The loop runs over all `#charaWork.statusShownTime` slots, calls
`_getSubStatStatus` for each and compares a non-nil result with the argument.
It does not stop at a match, so the highest matching slot wins. With no match
the slot variable stays nil and the method indexes the array with nil. The work
array `__index` admits 1 to the declared count and pushes nil outside it
([initial values](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/work-binder-native-contract.md#initial-values)).
How it converts a nil key was not read.

What the status object is, and the native behind `getStatus`, are covered by
[status record slot reads](status-record-slot-reads.md). The array declaration,
20 `integer32` entries, is covered by
[StatusEffectWidget lifecycle](../script/status-effect-widget-lifecycle.md#local-player-flag-and-array-capacity).
Lua slot `i` is the property name `charaWork.statusShownTime[i-1]` (INFERRED
from the subtraction of one in the array `__index` path on that page and from
the capture pairing below).

## The value is a signed 32-bit integer

`Component::Lua::GameEngine::Work::Integer32Information` has its vtable at
`0x0110FDA4`. Slot 7, `0x00D29B00`, copies the stored bits into a dword through
`0x00D11E50` and converts it with `FILD dword` at `0x00D29B78`. `FILD` is a
signed load, so the stored bytes `ff ff ff ff` reach Lua as -1 (STATIC for the
instructions). That this reader serves `statusShownTime` is INFERRED from its
declared type.

## Clock and units

The value is an absolute end time in whole seconds, not a duration.
`DesktopWidget.getCharacterBufferStatus` returns
`getStatusLostTime(status) - worldMaster:_getServerTime()` as the remaining
time and also returns the unsubtracted value. `_getServerTime` is the client
[server clock in whole Unix-compatible seconds](cast-timing-clock.md#native-clock-model).

### Retail values

MEASURED. Source rows are
`xivl-captures:studies/property-stream-hash-catalog/derived/property-records.csv`
at commit `49e41749e693c6ed06b29b4694b4ddc3baad42a2`, filtered to the
hashes of `charaWork.statusShownTime[0]` to `[7]`. The names of those hashes
are in `xivl-client-structs:manifests/gam_hash_names.json`.

| Observation | Count |
| --- | ---: |
| Records | 269 |
| Records under `charaWork/status` with a time | 77 |
| Records under `charaWork/status` with `0xFFFFFFFF` | 77 |
| Records under `/_init` with a time | 3 |
| Records under `/_init` with `0xFFFFFFFF` | 112 |
| Records with 0 | 0 |
| Records for slots 8 to 19 | 0 |

Each of the 80 times was compared with the u32 timestamp of the message that
carried it. The timestamp was taken at byte 8 of the body that follows the
16-byte subevent header of `0x0137`. Every difference is from 3 to 1800
seconds. The common values are 13 (18 records), 30 (14), 1800 (11), 60 (5) and
5 (4). This fits an end time equal to the message time plus the remaining
duration (INFERRED).

### No timer

MEASURED for the retail values, STATIC for the client arithmetic.

`0xFFFFFFFF` is the value of a slot without a countdown. It covers two cases.

- An empty slot. In `combat_skills.pcapng`, `party_battle_leve.pcapng` and
  `war_quest_update2.pcapng`, 23 `0x0177` messages that set a slot of the
  capturing player to status id 0 were followed, within eight outer frames, by
  `0xFFFFFFFF` for the same slot. 25 messages that set a nonzero id were
  followed by a time for that slot. No pair crossed. One further removal shared
  a frame with a set for the same slot, and one time followed. One further time
  record had no `0x0177` nearby.
- A held status sent without a countdown. In `login.pcapng` and `return_to_inn.pcapng`,
  the `0x0179` snapshot puts wire id `0x5ADF` in slot 0 of the capturing player
  and the following `/_init` sets `statusShownTime[0]` to `0xFFFFFFFF`.

The `0x0177` body was read as a u16 0-based slot followed by a u16 status id,
and the `0x0179` body as twenty u16 ids. The id arithmetic is in
[status wire translation](status-wire-translation.md).

## What the UI does with the value

STATIC for the script branches, described in
[status icon blink](../script/status-effect-widget-lifecycle.md#status-icon-blink).

| `statusShownTime` value | Timer label | Blink command |
| --- | --- | --- |
| -1 | Collapsed | Stopped |
| Later than the server time | Visible | Armed, delayed to 30 and 15 seconds before the end |
| Positive and not later than the server time | Collapsed | Armed with both delays 0 |

The last row is what the branches select when such a value is first written to
the button. That an expired icon visibly blinks is INFERRED from the storyboard
bindings on that page.

The button caches the absolute value and skips the whole update when it is
unchanged, even if the status id differs. Replacing one untimed status with
another in the same slot without first clearing the slot therefore leaves the
previous icon. The captured removals above send id 0 and `0xFFFFFFFF`.

The party and target widgets take the status id and icon from the same
connector and draw no countdown.

## Not established

- Whether the client ever clears a slot on its own when its time passes. No
  such path was found in the scripts read here, and no exhaustive search of
  native code was made.
- The value retail used for a timed status that was paused or frozen, if any.
- Why `/_init` and the captured updates cover only slots 0 to 7.
- Any live rendering. No client was run.
