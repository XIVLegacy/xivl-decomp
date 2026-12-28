# Part breakage drain gates

A `0x0144` that arrives after an actor's first publication is queued on the
actor and is not applied until a drain reaches its serial or the
[delay drain](../actor/part-break-state-drain.md#the-delay-drain) empties the
queue. This page records the gates of every record drain route, the two action
bits of the per-frame route, the
part reaction that a result row can request, and what a server sends so that a
part visibly breaks.

[State ring serials](../actor/part-break-state-drain.md) owns the serial
counter, the ring layout and the drain rule. [Battle NPC body
parts](../actor/battle-npc-body-parts.md#opcode-0x0144-and-exact-bit-order)
owns the `0x0144` word, the part bit order and the apply helpers.

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), PE32 x86, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. All addresses are VA. Instructions were read with
`ghidra` CLI disassembly and Capstone over the file-backed PE bytes. Ghidra
decompiler output was used to orient and cross references came from
`ghidra x-ref`.

STATIC is read from instructions or data. MEASURED is read from installed
1.23b resources. OBSERVED is read from a retained retail capture product.
INFERRED is a stated join. UNKNOWN is not traced. No client ran.

## Route summary

Every record drain ends in `0x007BF2E0(component, serial, flag)` on the component at
actor `+0x1110`. The serial is the first dword of a combat result record. The
flag has no effect on a type 2 entry, which carries the breakage byte. The delay
drain `0x007BF4D0` takes no serial and needs no result record.

| Route | Entry to the drain | Actors drained |
| --- | --- | --- |
| Kick clip | `0x00829730`, `0x00662C80`, `0x0065A9E0`, `0x0065A860` | every row target of the record, then the clip actor |
| Action queue release | `0x0065A960`, `0x0065A860` | every row target of the record, then the queue actor |
| Per-frame damage drain | `0x007C21B0`, `0x007BFBD0` | the record source actor, then the receiving actor |

The first two go through `0x0065A860`. The third does not. It calls
`0x007BF2E0` itself at `0x007C0CC8` and `0x007C0CE1`, or at `0x007C0D0D` and
`0x007C0D26`, and does not drain the other row targets.

## The actor virtual at `+0x268`

STATIC. For `CharaActor` the slot is `0x00669650`, bit 6 of actor `+0x2B70`.
[Refused insert](../actor/chara-scheduler-release.md#refused-insert) records its
setter and the removal routine that sets it. A nonzero answer does this:

| Site | Effect |
| --- | --- |
| Scene receiver `0x00662D30` (`0x00662D4E..0x00662D58`) | drops the whole message, so a `0x0144` is never queued and a scene command for a result inserts no queue entry |
| Kick clip `0x00662C80` | no drain |
| Queue insert `0x00845E80`, through `0x0065DF20` (`0x00845EE1..0x00845EE8`) | refuses the entry and takes the release call at `0x00845FB6..0x00845FBD`, which drains |
| Class 0 insert `0x00845D70` | refuses the entry and does not call `0x0065A960` |
| Damage clip queueing `0x0065E550` and `0x007B71B0` | the record is not queued |
| Actor update `0x006679C0` (`0x00667A61`) | skips past the call of `0x007C21B0` at `0x00667F04` |
| `0x007BFBD0` (`0x007BFBF2..0x007BFC04`) | returns with no drain |

INFERRED. The traced setter route of the bit is actor removal, so the bit is
not a knock-out state. Raw writes of the bit were not searched exhaustively.

## Route 1: the kick clip

STATIC. `RaptureActionSubStatusSchKickClip` enter `0x00829730` requires all of:

1. the clip actor ordinal `u8(D+3)` resolves and its virtual `+0x1C` is true,
2. the dynamic cast to `CharaActor` succeeds (`0x009DA6CC`),
3. the scheduler parameter is nonnull and its dword `+0x04` is `0x00766678`.

It passes parameter `+0x68`, the embedded result record, to `0x00662C80` with
the clip actor. That routine adds the `+0x268` test. A record serial of 0 drains
nothing.

## Route 2: the action queue release

STATIC. `0x0065A960` always calls `0x0065A860(actor, record, 0)` before it
posts the release event `0x58`. It runs for more than a refused entry.
[Who releases a record](../actor/chara-scheduler-release.md#who-releases-a-record)
lists its four direct callers:

| Call site | When |
| --- | --- |
| `0x00845FBD` | the insert is refused or allocation fails |
| `0x00843D74` | queue entry destructor `0x00843CF0`, with no condition of its own |
| `0x008441EB` | the entry is told to stop while its scheduler wrapper is still listed |
| `0x00843B01` | slot 5 of vtable `0x0103E3B8`, the `0x10`-byte entry that the class 0 insert `0x00845D70` builds |

INFERRED. Slot 5 is the delete query of the queue entry contract, as
`0x00844200` is for vtable `0x0103E428`.

So a result record that is staged as a queue entry drains when the entry ends,
with or without a kick clip. The
[element drain](combat-result-element.md#drain) posts classes 0 to 25 to the
scene actor and drops higher classes. Command 3 (class 0) reaches `0x00845D70`
and command 4 (classes 1 to 25) reaches `0x00846080` and `0x00845E80`
(`0x00663319..0x00663340`).

An entry whose resource load never calls back stays alive, so this route does
not run for it until something else releases it
([loads that do not call back](../actor/chara-scheduler-release.md#loads-that-do-not-call-back)).
The class 0 insert refuses an entry without a release, so a refused class 0
result does not drain here.

## Route 3: the per-frame damage drain

A record reaches this route only through a parameter that a
`RaptureActionSelectDamageMccClip`
[queued](../actor/hit-damage-schedulers.md#raptureactionselectdamagemccclip-enter).
A result that plays no damage clip does not take it.

### Update gates

STATIC. The actor update `0x006679C0` reaches its call of `0x007C21B0`
(`0x00667F04`) only when all of these hold:

- the `+0x268` answer is 0 (`0x00667A5D..0x00667A61`),
- actor `+0xE0` is not `0x7FFFFFFF`, or the actor virtual `+0x270` answers
  nonzero (`0x00667A67..0x00667A81`),
- bit `0x200` of actor `+0x2B70` is set, tested at `0x00667B98` and again at
  `0x00667EE7`. That is the
  [activation bit](../actor/ground-placement-acceptance.md#dispatch), which activation
  sets after a model load.

The [result drain](../actor/hit-damage-schedulers.md#result-drain-0x007c21b0)
owns the countdown at parameter `+0x208` that decides which frame calls
`0x007BFBD0`.

### The action parameter

`0x007BFBD0` receives one `0x20C`-byte parameter object. The fields it gates on
are:

| Offset | Content |
| --- | --- |
| `+0x08` | flag byte, bits 0 and 1 gate the drain |
| `+0x0B` | signed byte, a second event `0x59` is posted when positive |
| `+0x0C` | signed row ordinal selector, negative for none |
| `+0x68` | the `0x1A0`-byte result record, so `+0x68` is the serial, `+0x74` the source actor ID, `+0x98` the row count and `+0xA0` the first `0x14`-byte row |

It comes from the second container at actor `+0xFC0`, filled by the
[damage clip enter](../actor/hit-damage-schedulers.md#raptureactionselectdamagemccclip-enter)
and by the delayed guard copy of the
[result drain](../actor/hit-damage-schedulers.md#result-drain-0x007c21b0).

### Entry gates

STATIC, `0x007BFBD0..0x007BFD02`. The routine returns without a drain unless
all of these hold:

1. the receiver's `+0x268` answer is 0,
2. `0x007A0150(+0x74)` finds the source actor,
3. a row is selected. With `+0x0C` negative it is the first row whose target is
   the receiver's `+0xDC` (`0x007BFCB6..0x007BFCDC`). Otherwise it is the row
   index of the first entry of the parameter's target list (`0x0080B0F0`,
   `0x0080B020`, entries of `0x10` bytes) whose dword `+0x08` is the receiver
   and whose signed byte `+0x0C`, the row index, is not negative, where the
   row ordinal byte (row `+0x0F`) equals parameter `+0x0C`
   (`0x007BFC60..0x007BFC8C`).

The builders store only the low four bits of the ordinal byte in `+0x0C`, and
the compare reads the whole row byte, so a row ordinal of 16 or more never
matches on the second branch.

The caller sets `+0x208` to -10000.0 after the call whether or not a gate
failed, so a refused parameter is not tried again.

### Bits 0 and 1

STATIC, `0x007C0CA8..0x007C0D45`. The routine body between the entry gates and
this test has no exit that skips it.

| Test | Calls |
| --- | --- |
| bit 0 set | `0x0065FC40(record, 1)`, drain the source with flag 1, drain the receiver with flag 1 unless a part reaction started, then `0x0065FC40(record, 1)` again when `+0x0B` is positive |
| else bit 1 set | the same with 0 in place of 1 |
| neither | no drain |

For a type 2 entry bits 0 and 1 have the same effect.

STATIC. `0x0065FC40` posts event `0x59` with 16 bytes through `0x007CE7B0`: the
record serial, the class and, in bit 0 of the byte at `+0x08`, the flag.
`0x007CE7B0` is the helper that carries the release event `0x58`.

STATIC. The [actor event queue](combat-result-element.md#actor-event-queue)
delivers it as element event `0x59` to the element keyed by the source actor,
which starts the [row trigger](combat-result-element.md#row-trigger). The event
runs rows only for classes 6 to 10 inside the range gate. The flag is 1 for bit
0, which runs every row, and 0 for bit 1, which runs one ordinal group. This is
not the only [publisher](combat-result-element.md#publishers), and posting the
event drains nothing.

### Who writes the bits

STATIC.

| Writer | Bit 0 | Bit 1 |
| --- | --- | --- |
| constructor reset `0x0080C550` (`0x0080C560..0x0080C56D`) | set | clear |
| copies `0x007C7F80`, `0x007C8160` | copied | copied |
| builder `0x007B27A0`, action type 1 | last pass and last entry | last pass, or the first entry of the first pass when the entry count is odd |
| builders `0x007B23B0`, `0x007B2CA0`, `0x007B3090`, types 2, 8 and 9 | last pass | copied from the source record |
| builder `0x007B4530`, the other types | copied | copied |

The [player dispatch](../actor/attack-scheduler-selection.md#player-dispatch)
owns the types. Each builder also writes `+0x0B` as bits 4 to 7 of the second
dword of its entry, and `+0x0C` as bits 1 to 4 of the first dword. It clears the
target list and appends to it (`0x0080C340`, `0x0080D8A0`).

INFERRED. A builder parameter reaches `0x007BFBD0` as the copy that a damage
clip of its scheduler queues. A parameter that kept the reset value has bit 0
set and drains. A builder leaves both bits clear only on early passes or
entries of a multi-pass attack, provided no source record sets bit 1. A later
pass then drains if it is played.

Writers of these bits outside the table were not enumerated exhaustively.

## Part reaction requested by a result row

The same routine reads two fields of the selected row's effect ID E before the
drain (`0x007BFD99..0x007BFE12`):

| Field | Meaning |
| --- | --- |
| `(E >> 19) & 3` | 1 requests the break reaction, 2 the recovery reaction, 0 and 3 request nothing |
| `(E >> 21) & 7` | lane i, which is part i + 1 and word bit `0x80 >> i` |

It calls `0x007A8F60(lane, serial, on)` with ECX at receiver `+0xB80`, where
`on` is 1 for value 1. E is the effect ID at row `+0x08` of the
[staged record](combat-result-element.md#staging). `0x007BFBD0` is the only
direct caller of `0x007A8F60`, so the other two routes request no reaction. If
one of them drains the `0x0144` first, the lane is already marked when a break
request arrives.

STATIC. `0x007A8F60` returns false unless the receiver virtual `+0x114` object
answers its virtual `+0x08` and the effect controller at actor `+0x12F0`
exists. It reads the dword at `+0xB80+0x60`, the lanes that the apply helper
has marked broken.

| Request | Condition | Scheduler name | Serial given to it |
| --- | --- | --- | --- |
| break | lane not marked broken | `pb0N_1`, N = lane + 1 | the result serial |
| break, lane 5 or 6 | runs after the line above in either state | `pb_%c%c_%c%c_1` | none, the reset value 0 |
| recovery | lane marked broken | `pb0N_0` | the result serial |

The strings are at `0x00FE76C8` (`pb00_1`), `0x00FE76D0` (`pb00_0`) and
`0x00FE76D8` (the combined format). In the combined name the first pair is `6`
or `0` and `7` or `0` for the broken state of lanes 5 and 6, and the second pair is
`6` or `0` and `7` or `0` for the requested lane. The lookup is the actor
virtual `+0x10` with type `scb`. The routine returns true when it started a
scheduler.

When it returns true, `0x007BFBD0` skips the receiver's own drain and the
`0x007BBDD0` reaction call. The source drain still runs. The `pb0N_1`
parameter carries the result serial and zero rows, so a kick clip inside that
scheduler drains only its clip actor, at the clip's frame. INFERRED: that actor
is the receiver.

These names have no `init_` prefix. The apply helper requests `init_pbNN_1`.
INFERRED: `init_pbNN_1` holds the lasting broken state and `pbNN_1` plays the
one-time break reaction.

The apply helper forces part 1 off, so it does not mark lane 0. A break request
for lane 0 therefore searches `pb01_1`, and a recovery request for it does not
search.

### Reaction schedulers in the install

MEASURED. The directory walk `tools/vfx_qix_resource.py` and
`tools/scb_clip_scheduler.py` were run over the 1899 files of
`client/chara/mon/mNNN/act/*/*/base/*`. One file did not walk. A byte search of
every file under `client/chara` for the same names without the `init_` prefix
found them only under `mon`, and found no `pb01_1` and no `pb0N_0`.

| Scheduler name | Models holding it | Schedulers with a kick clip |
| --- | ---: | ---: |
| `pb01_1` | 0 | 0 |
| `pb02_1` | 14 | 0 |
| `pb03_1` | 13 | 0 |
| `pb04_1` | 17 | 1 |
| `pb05_1` | 31 | 6 |
| `pb06_1`, `pb07_1` | 6 each | 4 each |
| `pb08_1` | 11 | 5 |
| five `pb_%c%c_%c%c_1` names | 1 (`m012`) | 1 each |
| any `pb0N_0` | 0 | 0 |

So the searched files hold no recovery reaction. A model without `pbNN_1` for
the requested lane takes the ordinary path, unless lane 5 or 6 finds its
combined name.

### Captured rows

OBSERVED.
`xivl-captures:studies/battle-result-backfit/derived/battle-result-rows.csv`
has 622 rows. Seventeen have a nonzero value in bits 19 to 23 of `effect_id`:
sixteen request value 1 and one value 2, all for lane 0. Value 2 on lane 0 does
not search, and no file under `client/chara` holds `pb01_1`, so none of these
starts a reaction on this install. The four `30112` break message rows
have `effect_id` 0. No captured row requests a reaction for parts 2 to 8.

## What becomes visible

STATIC. A drained type 2 entry reaches `0x007BB740(word, 0)`:

- A word equal to the stored one at `+0xB80+0x48` does nothing.
- Otherwise the word is stored (`0x007BB7C1`), `0x007A5380` consumes its top
  byte, and `0x007A8970` requests the `init_pbNN` schedulers for the changed
  lanes ([break and recovery
  presentation](../actor/battle-npc-body-parts.md#break-and-recovery-presentation)).
  A dispatch on actor byte `+0xB39` follows.
- `0x007A8970` returns early when the resource object or the effect controller
  is missing (`0x007A8AEC`, `0x007A8AFC`). The word is already stored by then
  and the broken lane mask is not updated, so a drain of the same word does not
  retry.

### Reapplication at activation

STATIC. The activation routine `0x00664890` calls `0x007BB880` on actor
`+0xB80` (`0x00664D01`). That routine takes the stored word, zeroes `+0x48` and
applies the word again through `0x007BB740` (`0x007BB8CB..0x007BB8D3`). It then
zeroes the lane mask `+0x60` and runs `0x007A8970` once more
(`0x007BB8E7..0x007BB8F3`). So an applied word survives a model load, and
activation retries a presentation that a missing resource skipped. A word that
is still queued is applied later in the same activation, by the delay drain
(`0x00664D2F`).

No text, status icon or popup call was traced on the type 2 path. The callees
of `0x007A5380` and of the `+0xB39` dispatch were not followed for that.

## What a server sends for a part to break

Each step follows from the STATIC gates above. The order as a whole was not
executed.

1. Send `0x0144` for the monster with breakage bit `0x80 >> (part - 1)` set for
   part 2 to 8, keeping the other fields of the word and the mode byte. If this
   is the actor's first publication it applies at once and no drain is needed.
2. Otherwise the word applies when the delay ends, a nominal 10 s after the last
   publication that armed it. To apply it earlier, send a result (`0x0139` to
   `0x013C`) after it that names the
   monster either as the sub-event source or as a row target. Its class must be
   0 to 25, and see route 2 for a refused class 0 entry. A result sent before
   the `0x0144` has a lower serial and cannot drain it. Through routes 1 and 2
   a result with no rows drains only its own actor. Route 3 needs a row.
3. For the hit reaction, set on the monster's row `(E >> 19) & 3 = 1` and
   `(E >> 21) & 7 = part - 1`, in a result sent while the lane is not yet
   broken. The result must reach route 3 for that row. INFERRED: with a `0x0144`
   queued ahead of that result, a model whose `pbNN_1` holds a kick clip applies
   the lasting state at that clip's frame, if no other route drains first.
4. For the log line, send a row with text ID `30112` and the part name row as
   the text parameter
   ([result consumers](../actor/battle-npc-body-parts.md#result-consumers-and-the-part-name-parameter)).
   The [result element](combat-result-element.md#row-trigger) owns which classes
   and ranges process rows.

For recovery, clear the bit in step 1 and keep step 2. Value 2 in bits 19 and
20 found no scheduler in the searched files.

## Not established

- Which frame each route reaches on screen, and which of several pending routes
  runs first for a given action.
- The meaning of parameter `+0x0B`.
- Whether retail sent the reaction fields for parts 2 to 8. No capture shows
  one.
- Which of the three routes, or the delay drain, applied the captured `30112`
  breaks, and any observed recovery.
- Whether an activated monster can lack the resource at a drain. Nothing
  traced retries that before the next changed word or activation.

## Reproduction

```text
ghidra disasm 0x007BFBD0 -n 1400
ghidra decompile 0x007A8F60
ghidra decompile 0x007C21B0
ghidra disasm 0x0065A960 -n 20
ghidra disasm 0x00843CF0 -n 50
ghidra disasm 0x00845E80 -n 110
ghidra disasm 0x0080C550 -n 20
ghidra disasm 0x006679C0
ghidra disasm 0x007BB880
ghidra x-ref to 0x007bb880
ghidra decompile 0x007B27A0
ghidra x-ref to 0x007bf2e0
ghidra x-ref to 0x0065a960
ghidra x-ref to 0x007a8f60
```

For the census, walk each file with `walk_bank` and `name_table`, take the last
path component of every `SEDBSCB` entry name that is `pb0N_0`, `pb0N_1` or a
`pb_` combined name, and count its `RaptureActionSubStatusSchKickClip` records.
