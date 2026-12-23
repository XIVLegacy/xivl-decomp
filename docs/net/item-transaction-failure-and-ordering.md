# Item transaction failure and ordering

This page covers how the retail 1.23b client treats `0x016D`, `0x0146`, the
item, link and removal families `0x0148` to `0x0156`, and `0x016E` when their
values or order differ from a complete transaction. It does not cover item
gameplay rules.

The normal frame and its publication are in
[retainer item storage](retainer-item-storage.md#refresh-and-packet-ordering).
Package creation, capacity changes and links are in the
[item package client model](../script/item-package-client-model.md).
The `0xFD` rewrite at End, which also changes the destination queue key, is in
[player trade item publication](player-trade-item-publication.md#received-package-keys).

Labels: STATIC means read from instructions or data in the pinned executable.
INFERRED means a consequence that the cited instructions do not state and that
was not run.

## Inputs

`ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The tools were ghidra-cli decompile,
disassembly and references, zword instruction search, and direct PE table
reads.

## Receipt, queue and execution

STATIC. An item record passes three stages. They are keyed by the actor key of
the sub-event that carried it, after the
[source normalization](player-trade-item-publication.md#received-package-keys).
The one exception is the `0xFD` rewrite: End queues that batch under the local
character's key.

| Stage | Holder | Advances when |
|---|---|---|
| Building batch | A per-actor command list, created on first use by `0x0076B950` | `0x016E` (`0x0076BB00`) appends an End command, sets batch byte `+4` and moves the batch |
| Actor queue | A per-actor list of ended batches (`0x0076BA10`, `0x00768B10`) | The delivery pass `0x007694D0` hands the front batch to the item manager |
| Manager queue | Manager `+0x20` | The drain `0x0089BBA0` executes commands, at most 16 per call. The limit is the dword at `0x00FD49C4` |

The receive cases at `0x004DC690` call the item wrappers directly. They do not
look up the actor. A gate at the head of that function applies when receiver
byte `+0x54B` is nonzero (`0x004DC6D5`) or `0x00575740` returns true
(`0x004DC6F2`). While it applies, every message whose u16 `+2` is not 4 is
dropped.

The delivery pass handles one batch per actor per call (`0x00769561` to
`0x00769634`).

| Actor state at the pass | Effect on its ended batches |
|---|---|
| No Lua control, and no entry in the actor map (`0x004D9910`) | All of that actor's queued batches are erased |
| Actor map entry, but no Lua control | Kept |
| Control that is not a `CharaBase`, or whose byte `+0x5C` is 0 | Kept |
| Manager not ready (`0x006E0E50`) | Kept |
| Ready | The front batch is installed (`0x0075F6A0`, `0x006E0E70`) and popped |

A manager is ready when byte `+0x60` is not 0 and its queue at `+0x20` is
absent or empty. The constructor sets `+0x60` to 1 (`0x006F516D`). Installing
a batch sets it to 0 (`0x006E0EC7`). After construction, only publication sets
it back to 1 (`0x007036F7`, and `0x007037C8` on the immediate End path). Each
actor is therefore serialized behind its own unpublished batch, and other
actors are not. The finalize path under
[records for an absent actor](#records-for-an-absent-actor) also writes 0.

Within the regular update `0x00578970`, the call at `0x005789D3` leads to the
[gated object walk](retainer-item-storage.md#callback-invocation-and-ordinary-input-order)
that reaches the drain. It precedes the delivery pass (`0x00578A27`).
INFERRED: a batch installed by one pass is first executed by a later walk.

## Payloads and record counts

STATIC. Offsets are in the application payload. Scalars are little endian.

| Opcode | Bytes read | Meaning |
|---|---|---|
| `0x016D` | u8 `+0` | Update mode (`0x0076BADE`) |
| `0x016E` | none | The case at `0x004DD31E` passes only the actor key |
| `0x0146` | u32 `+0`, u16 `+4`, u8 `+6` | Actor dword, capacity, package key |

| Family | Entry | X01 | X08 | X16 | X32 | X64 |
|---|---|---|---|---|---|---|
| Item | `0x70` bytes: quantity at `+0x08`, slot u16 at `+0x10` | `0x0148` | `0x0149`, count i8 at `+0x380` | `0x014A` | `0x014B` | `0x014C` |
| Link | 6 bytes: destination slot u16 `+0`, source slot u16 `+2`, source package u8 `+4` | `0x014D` | `0x014E`, count i8 at `+0x30` | `0x014F` | `0x0150` | `0x0151` |
| Removal | slot u16 | `0x0152` | `0x0153`, count i8 at `+0x10` | `0x0154` | `0x0155` | `0x0156` |

Count handling:

- X01 reads one entry.
- X16, X32 and X64 read exactly 16, 32 and 64 entries. No count field, zero
  value or sentinel ends them early. The decoders are `0x00771490`,
  `0x00771540`, `0x007715F0`, `0x00768E40`, `0x00768EF0`, `0x00768FA0`,
  `0x00769170`, `0x00769200` and `0x00769290`. An unused entry is applied like
  any other. An all-zero removal entry clears slot 0.
- X08 sign extends the count byte (`0x0077142F`, `0x00768DD5`, `0x0076911C`)
  and does not compare it with 8. A count of 0 creates a command with no
  entries. A count of 9 to 127 reads past the eight entry positions.
- A negative X08 count is treated as a large unsigned value by the reserve
  call and the loop test. INFERRED: the message is not rejected cleanly. The
  exact failure was not traced.

No case in the item wrappers compares the message length with the family size.

All five item sizes decode an entry with `0x0076B760`, at a stride of `0x70`
(calls at `0x0077139E`, `0x00771447`, `0x007714F5`, `0x007715A5` and
`0x00771655`). That decoder does not read record bytes `+0x6A` to `+0x6F`. The
field names are in the
[bazaar native wire contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/bazaar-native-wire-contract.md).
A link decoder reads entry bytes `+0` to `+4` and not byte `+5`
(`0x00768D80`, `0x00768E40`, `0x00768EF0`).

Adjacent records of one family are merged into one command (`0x00764A30`,
`0x00764B30`, `0x00764C30`). Entry order is preserved.

## Update mode

STATIC. `0x006DD8C0` stores the mode byte zero extended at manager `+0x68`,
clears the defer flag at `+0x61` and clears the current package at `+0x64`. It
does not clear the staged map.

The only comparison of the mode found in item code is with 2, at `0x006F432B`
in the package start `0x006F41A0`. A search for that compare form does not
cover a mode copied to a register first.

| Key state at `0x0146` | Mode 2 | Any other value, 0 to 255 |
|---|---|---|
| Staged, and also committed | Staged package reused | Same |
| Committed only | New empty package, old occupied slots marked dirty | Copy of the committed package |
| Not committed | New package | Same |

A key that is not committed is not searched in the staged map. A second
`0x0146` for such a key in one unpublished transaction replaces the staged
entry with an empty package. INFERRED: records already applied to the first
one are not published.

The value `0xFF` also appears internally. `0x018F` and `0x0176` queue a start
command with that mode (`0x00759220`).

Retail observation: the 60 sampled `0x016D` bodies and the 60 sampled
`0x016E` bodies in
[`payload_samples.json`](https://github.com/XIVLegacy/xivl-captures/blob/49e41749e693c6ed06b29b4694b4ddc3baad42a2/derived/payload_samples.json)
are each 8 zero bytes. The sample is capped, so it does not show that retail
never sent another mode.

## Applying removals and links

STATIC. Removal execution `0x006F4800` uses the current staged package.

| Package key or slot | Result |
|---|---|
| `0xFE` | Each slot is cleared by `0x006EE220`. No slot is marked dirty |
| Any other key | Each slot is cleared and marked dirty |
| Empty slot inside capacity | Storage unchanged. The slot is still marked dirty outside `0xFE` |
| Slot at or past capacity | The checked index `0x0052F7F0` raises `invalid vector<T> subscript` (`0x005CF390`) |

The slot is zero extended (`0x006F484A`). A removal does not set the defer
flag, request a load or cancel a pending load.

Link execution `0x006F46C0` applies entries only when the current key is `0xFD`
(marks dirty) or `0xFE` (does not). For any other key it returns without
reading a slot. Under those two keys a destination at or past capacity raises
the same subscript error (`0x006EE2E0`).

An item record marks its slot dirty when its command executes, and requests a
load (`0x006F45F6`, `0x006E0F20`). The item is installed later by the load
completion `0x006F7A60`, through the checked setter `0x006EE0F0`.

The loop in `0x006F4490` applies no test to catalog id 0, quantity 0 or an
empty record. Every entry is inserted into the dirty set (`0x006F4651`,
`0x007213F0`). Each gets a `0xD0` byte `ItemBuilder` (`0x006F4539`, constructor
`0x006EF520`) and a `0x20` byte `ItemSheetLoadRequest` (`0x006F45AA`,
constructor `0x006E0F20`), and the request is queued.

The command reads no package capacity. The slot reaches the checked index
`0x0052F7F0` only at installation (`0x006EE12A` to `0x006EE12D`), where an
occupied slot object is destroyed and replaced. INFERRED: a slot at or past
capacity fails at installation, and a request whose load never completes never
reaches the check.

Under `0xFD` and `0xFE`, link execution calls `0x006EE2E0` for every entry.
There is no empty or sentinel value, and only the destination is bounds-checked
(`0x0052F7F0`).

INFERRED. An all-zero entry that pads a fixed size item record targets slot 0
with catalog id 0. It either holds publication, if row 0 does not resolve, or
later installs over slot 0. An all-zero link entry under `0xFD` or `0xFE` links
destination slot 0 to slot 0 of package 0. An X08 entry past the count is not
applied. None of these was run.

INFERRED. Commands of one batch execute in the drain before the load pass of
that call. A removal that follows an item record for the same slot, within the
same group of 16 commands, is therefore applied first, and the item is
installed afterwards. A removal followed by an item record gives the same
occupied result. A batch cannot be relied on to add and then remove a slot.

What happens to the remaining commands after a subscript exception was not
traced.

## Missing frame messages

STATIC for the paths. The outcomes marked INFERRED were not run.

| Omission | Path | Outcome |
|---|---|---|
| Record with neither `0x016D` nor `0x0146` before it in the actor's batch | The appender reads the last command of an empty list and calls the CRT invalid parameter handler `0x009D22B4` (`0x00764A5E` for items; `0x00764B30` and `0x00764C30` have the same test) | Fails at receipt. INFERRED: client termination |
| `0x016D` present, no `0x0146` | Execution reads key `+4` through `+0x64`, which the start cleared, with no null test (`0x006F4806`, `0x006F46C7`, `0x006F44C0`) | INFERRED: null read when the command executes |
| `0x0146` present, no `0x016D` | The package start runs with the mode and defer flag left by earlier commands. `+0x64` is set by the package start | Applies. Before any start command the mode is 0 |
| No `0x016E` | The batch stays in the building stage | Nothing executes or publishes. The manager queue is not stalled |
| `0x016E` with no earlier record | A batch holding only End is created and queued | End takes the path selected by the defer flag that earlier commands left, and publishes whatever is staged |
| `0x0147` | Its jump-table entry is the common exit `0x004DD3A9` | No item effect |

A building batch is not replaced by a later `0x016D` (`0x0076BAD0` reuses it).
The next `0x016E` therefore executes the unterminated records and the next
transaction together. The second start clears `+0x64` and the defer flag, but
the staged packages of the first part survive. A later `0x0146` for the same
committed key reuses the staged package even under mode 2.

INFERRED. In such a merged batch, if only the first part held item records, the
second start clears the defer flag and End publishes at once, before those
loads finish. The items are then installed after their dirty slots were
already published.

A batch with no `0x016E` also outlives a missing actor, because neither the
delivery pass nor the finalize path below removes it. The holder's destructor
helper `0x00769320` frees building batches and actor queues.

## Records for an absent actor

STATIC. Receipt accepts them. They are built and ended under the actor key.
The delivery pass erases the ended batches if the queue key then has neither a
Lua control nor an actor map entry. No replay of an erased batch was found.

A record for actor B is not covered by actor A's `0x016D` or `0x0146`. Each
actor key has its own building batch.

A rewritten `0xFD` batch is delivered under the local character's key, so the
presence of the sending actor does not gate it. INFERRED: its link records do
nothing, because they execute with current package `0xFC`.

A `CharaBase` control also discards item work when it is finalized. Slot
`+0x14` of `CharaBase`, `PlayerBase` and `NpcBase` is `0x006FA7E0`, and the
`MyPlayer` override `0x00706A50` calls it. It erases that actor's queue of
ended batches (`0x00766B30`) and calls `0x006F6900`, which names the
`_onFinalize` script method. With a manager present it then calls
`0x006F9040`, which empties the load request queue, writes 0 to `+0x60`
(`0x006F90D9`) and frees the manager queue.

## Related opcodes that share the queues

STATIC.

- `0x0176` (`0x0076BD00`) builds its own complete batch and queues it at once.
  Sent between `0x016D` and `0x016E` of the same actor, it is queued ahead of
  the open transaction.
- `0x018F`, `0x0190` and `0x0191` (`0x0076BE30`, `0x0076BE60`, `0x0076BF10`)
  use the same building batch as the item records. `0x0191` ends it, which also
  ends any open item records for that actor. See the
  [`0x0190` consumer](s2c-0190-persistent-consumer.md).
- The `0x018F` start command clears the current package and the defer flag like
  `0x016D`. INFERRED: an item, link or removal record that follows it in an open
  item transaction, with no new `0x0146`, hits the null read described above.

## Defer flag and stalls

STATIC. Manager byte `+0x61`:

| Access | Site |
|---|---|
| Cleared | Manager construction (`0x006F5171`) and every update start command (`0x006DD8C6`) |
| Set to 1 | Every full item command execution (`0x006F4490`), including one with zero entries: `0x006F4691` and `0x006F4697`. Link and removal commands do not set it |
| Tested by End | `0x00703725` |

Publication does not clear it. A search for byte displacement `0x61` found no
other write in the manager's own functions. It does not exclude a write through
an untraced pointer.

With the flag clear, End publishes inside its own command. With it set, End
queues a terminator behind the load requests (`0x006F1B70`). The load pass
`0x006EF710` runs from `0x006F1A40` after the drain. It consumes the terminator
and publishes only when all of these hold:

- the terminator is at the head of the request queue
- no load is in flight (request queue `+0x2C` is 0, manager `+0x50`). At most 16
  loader objects are allocated
- `0x006ED9E0` finds no unready entry in the set at request queue `+0x30`
  (manager `+0x54`, `0x006EFA76`)

The request queue is at manager `+0x24` (`0x006F1A8A`).

An in-flight request finishes only after both of these:

1. `0x006DFB50` returns 1, which stores loader byte `+8`. It returns 0 when the
   `_item` sheet object is null, when that object's slot `+4` returns true, or
   when the row lookup for the catalog id gives null. The call is retried on every pass.
   The catalog id is record `+0x0C`, held at item `+0x24`. The third argument of
   `0x006DFB50` is that item, returned by request vtable slot `+8`
   (`0x00CB1C80`, `0x006EF97D` to `0x006EF987`) from request `+0x0C`.
   `0x006DFBFC` passes item `+0x24` to the row lookup `0x0078E220`.
2. Loader byte `+0x0A` is set by the script listener slot at `0x006E0EF0`. The
   other listener slot, `0x006DD900`, sets `+0x0B`, which the pass does not
   read.

No timeout, retry limit or discard path appears in `0x006EF710`. INFERRED: a
request that never satisfies both conditions holds `+0x60` at 0. The commands
of that batch have executed but nothing is published, and every later batch
for that actor stays queued until the control is finalized.

The callers of `0x006F1A40` are three slot `+0x10` bodies: `0x006F3000`
(`CharaBase` and `PlayerBase`), `0x006F3110` (`NpcBase`) and `0x0070A350`
(`MyPlayer`). They require a manager at control `+0xD8`.

## Not established

- Whether an unknown catalog id makes the row lookup return null permanently.
- What makes the script listener report through `+0x0B`.
- The members of the set at request queue `+0x30`.
- When a control's finalize slot runs.
- Recovery, or client behavior, after the invalid parameter call, the null
  read or a subscript exception.
- Retail use of a mode other than 0, or of `0x0154` to `0x0156`. No sample of
  those three removal opcodes is in the capped sample set.
- Run-time behavior. No client was run.
