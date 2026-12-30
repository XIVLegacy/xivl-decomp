# State ring serials and the kick clip drain

This page records how a queued `0x0144` state publication reaches the model
apply helpers: the serial that stamps each ring entry, which ring entry type
carries the part-breakage byte, who drains the ring and with which serial, and
which monster schedulers hold a `RaptureActionSubStatusSchKickClip` and when it
starts. The reader and the apply helpers of the breakage byte are owned by
[battle NPC body parts](battle-npc-body-parts.md#recovery-publication-and-ordering).
The model-state route of the other word is owned by
[model-state transitions](model-state-color-transitions.md#m049-model-state-route).

Labels: STATIC is read from the executable. INFERRED is a stated join. UNKNOWN
is not traced. Input is retail `ffxivgame.exe`, PE32 x86, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs. The instruction reads were decoded with Capstone 5.0.7 from the mapped
bytes and the call graph was read in Ghidra.

## Summary

- The kick clip does not pass serial 1. The literal 1 is a second argument that
  no ring consumer reads. The serial it drains up to is the first dword of the
  action's result record.
- The breakage byte is byte 0 of the `0x0144` packed word. It rides ring entry
  type 2, not type 3. Type 3 carries the 16-bit word that 0x0144 stores from
  wire byte `+0x04`, the mode flags.
- A type 2 entry is queued only after the actor's first publication. The first
  one is applied at once.
- A queued entry leaves the ring when a drain call supplies a serial greater
  than or equal to the entry serial. The `0x0144` receiver and the result
  receiver draw their serials from one process-wide counter, so a clear that
  arrives before a result is drainable by that result and a clear that arrives
  after is not.
- Three routes drain by a result record serial. Only one of them is the kick
  clip. [Part breakage drain gates](../net/part-break-drain-gates.md) owns their
  gates.
- A fourth drain applies the whole ring without a serial, when a 300 unit delay
  runs out or when the model activates or reloads. See
  [the delay drain](#the-delay-drain).

## The serial counter

STATIC: the dword at `0x01338D2C` lies past the raw size of its section, so it
starts at zero. Exactly four routines increment it, each as
`counter += 1`, with a zero result replaced by 1 so the stamp is never zero:

| Routine | Publishes | Meaning |
| --- | --- | --- |
| `0x00588BA0` | `0x39` then `0x3A` | a dword state, subtype `0x3A` |
| `0x00588C50` | `0x39` then `0x3B` | the `0x0144` receiver, packed word and mode word |
| `0x00588D20` | `0x39` then `0x3C` | the `0x0177` and `0x0179` receiver, 20 u16 status ids |
| `0x00587210` | `0x39` only | builds a combat result record |

Every publication goes through `0x004D7980(subtype, payload, size)` on the
actor-implementation object. The scene receiver `0x00662D30` dispatches subtype
`0x39` (table `0x00663C08`, jump table `0x00663AE8`) to `0x00663860`, which
calls `0x007B43B0` on the component at `actor+0x1110`. That routine stores the
serial at component `+0x54` and enqueues a type 0 marker entry
`{serial, 0}`. The drain has no case for type 0, so the marker is popped and
ignored. The component `+0x54` stores seen in the executable's component range
`0x007B3000-0x007C9000` are this one and an unrelated store at `0x007B97F5`
into another object.

The serial of an entry is therefore the counter value of the most recent `0x39`
the actor's component received before the enqueue. Because `0x00588C50`
publishes `0x39` immediately before `0x3B`, a `0x0144` entry carries that
packet's own number. A result record built by `0x00587210` takes the next
number, stored at record `+0x00`, and the same routine publishes it as `0x39`
to the receiver of the call.

## Which ring entry carries the breakage byte

STATIC: `0x006638A4` handles subtype `0x3B` with a payload of 8 bytes:

| Payload | Source in `0x00588C50` | Ring path |
| --- | --- | --- |
| dword at `+0x00` | `*(u32*)packet`, kept at actor work `+0xF8` | `0x007BF270`, entry type 2 |
| word at `+0x04` | `packet[4]` zero extended | `0x007B4440`, entry type 3 |
| word at `+0x06` | `*(u16*)(packet+6)` | `0x007A5260` |

`0x007BF270` tests the byte at `+0x5D`. If it is clear the routine sets it,
stores the word at `+0x0C` and calls `0x007BB740(word, 0)` at once. Otherwise
it enqueues `{serial = [+0x54], type 2, word}`. `0x007B4440` always enqueues
`{[+0x54], 3, u16}` and never applies. So the breakage byte in the low byte of
the dword is type 2 and the first publication is direct, as
[battle NPC body parts](battle-npc-body-parts.md#break-and-recovery-presentation)
records for `0x007BB740 -> 0x007A8970`. Type 3 is the `init_msb%u` mode word
applied by `0x007A82F0` on `actor+0x0B80`.

## Ring layout and drain rule

STATIC: the ring of the component at `actor+0x1110` is a pointer array at
`+0x40`, capacity at `+0x44`, head index at `+0x48`, count at `+0x4C`. Each
entry holds the serial at `+0x00`, the type at `+0x04` and the payload from `+0x08`.

`0x007BF2E0(comp, serial, flag)` returns at once when `serial` is zero or the
ring is empty. Otherwise it examines the head entry. If `serial` is below the
entry serial (the compare at `0x007BF332-0x007BF338`) the drain stops. Otherwise
the entry is applied and popped:

| Type | Apply |
| --- | --- |
| 0 | none |
| 1 | stores a dword at `+0x08` and a byte at `actor+0x0B3A` |
| 2 | stores the word at `+0x0C`, calls `0x007BB740(word, 0)` on `actor+0x0B80` |
| 3 | stores the word at `+0x10`, calls `0x007A82F0(word, flag)` on `actor+0x0B80` |
| 4 | stores a word at `+0x12` and at `actor+0x0C20` |
| 5 | copies 20 u16 status ids to `+0x14` and to the [status array](status-movement-flags.md#array-writers) at `actor+0x0B54` |

After the loop, a drain that applied a type 5 entry calls `0x007BA190` once
(`0x007BF4A8`), which sets the [status pose and face](status-pose-and-face.md).

The ring is first in first out, so a lower-serial entry is never skipped. An
entry behind a higher-serial head waits. `0x007A82F0` never reads its second
argument, so `flag` has no effect on a type 3 apply. `0x007BB740` is always
called with a second argument of 0 from the drain.

## The three record drains

| Caller | Serial | flag | Condition |
| --- | --- | --- | --- |
| `0x0065A9E0` from `0x00662C80` from kick clip begin `0x00829730` | record `+0x00` | 1 | see below |
| `0x0065A960`, four direct callers | record `+0x00` | 0 | a queue entry is refused, stopped or destroyed |
| `0x007BFBD0` called by `0x007C21B0` (per frame, caller `0x00667F04`) | record `+0x00` | 1 or 0 | bit 0 or bit 1 of action byte `+0x08` |

The first two reach `0x0065A860(actor, record, flag)`, which walks the
record's target list (count at record `+0x30`, entries from `+0x38` at stride
`0x14`, each looked up through `[actor+0x118]+0x54` with `0x007A0150`), calls
`0x007BF2E0` on the component of every target found, then calls it on the
`actor+0x1110` component of the caller. The serial passed to `0x007BF2E0` is
`[record]` (`0x0065A88A-0x0065A8B4`). The flag is the literal at
the call site. `0x007BFBD0` does not call `0x0065A860`. It calls `0x007BF2E0`
for the record source actor and, unless a part reaction started, for the
receiving actor. The record the kick clip passes is the action object's record at
`+0x68`, after a type tag check `[obj+4] == 0x00766678`.

Kick clip begin `0x00829730` runs only when the clip's owner resolves
(`0x00A1FFA0`, owner slot `+0x1C`, dynamic cast `0x009DA6CC`) and the action
context passes the tag check. `0x00662C80` additionally skips when actor virtual
`+0x268` is nonzero. The same virtual gates the whole subtype receiver
`0x00662D30` at `0x00662D4C-0x00662D58`.
[The actor virtual at `+0x268`](../net/part-break-drain-gates.md#the-actor-virtual-at-0x268)
records what it returns.

Consequences, all static:

1. Entry serial is at most the record serial exactly when the `0x0144` arrived
   before the result record was built. Then the first drain by that action
   applies it, whichever of the three callers runs, unless the delay drain has
   already done so.
2. A `0x0144` that arrives after the result record is stamped higher than that
   record. It stays queued until a later action's record, or a record built
   later in the same stream, reaches a drain, or until the delay drain runs.
3. A drain also reaches the actors in the record's target list. A source actor
   is drained by every action it runs. A target that is not the actor is
   drained only while the actor's record lists it.
4. A result that becomes a queue entry drains when that entry is destroyed, so
   an action without a kick clip does not by itself leave a breakage entry
   queued. An entry whose load never calls back is not destroyed by that route.

## The delay drain

STATIC. `0x007BF4D0(comp)` applies and pops every entry of the ring, whatever the
serials, with the applies of the table above. It passes flag 1 to a type 3 apply
and calls `0x007BA190` once at its end (`0x007BF70F`) when a type 5 entry was
applied. Its callers are:

| Call | When |
| --- | --- |
| `0x007C21A8` in `0x007C2170` | the delay at component `+0x58` runs out |
| `0x007C2160`, called at `0x00664D2F` | model activation `0x00664890` |
| `0x00665114` | the same activation, only while bit `0x100` of `actor+0x2B70` is clear. The routine then sets the bit |
| `0x00665E7F` in `0x00665E40` | a model reload, only while that bit is set |

The actor update calls `0x007C2170` at `0x00667F16`, after its test of the
[activation bit](ground-placement-acceptance.md#dispatch), so the delay runs only
on an active actor. The routine subtracts the update delta from a positive delay.
When the result is not above 0 it stores -1.0 and drains.

| Writer of `+0x58` | Value |
| --- | ---: |
| first main state, `0x007B4417` | 150.0 (`0x00FE816C`) |
| first type 2 word, `0x007BF2C2` | 300.0 (`0x00FA5128`) |
| each type 3 push, `0x007B446C` | 300.0 |
| each type 4 push, `0x007B44AC`, whose routine `0x007B4480` has no direct caller | 300.0 |
| each type 5 push, `0x007B451C` | 300.0 |

The value is in [delta units](chara-turn-chase.md#delta-unit), so 300.0 is a
nominal 10 s. A write restarts the delay for the whole ring. Every `0x0144`
pushes a type 3 entry and so restarts it. A queued main state (type 1) and a
queued word (type 2) do not write it themselves.

So a queued entry applies at the first of a record drain that reaches its
serial, the end of the delay, an activation and a model reload. An entry that
arrives before the model is active is applied by activation, with no result
record.

## Kick clip placement in monster banks

STATIC census of `client/chara/mon/mNNN/act/<set>/<bank>/base/*` on one
install, 1.23b data. A scheduler is an `SEDBSCB` span read with
`tools/scb_clip_scheduler.py` (`find_scheduler_starts`, `parse_scheduler`, a span
ending at the next start). A kick clip is a clip of class
`RaptureActionSubStatusSchKickClip` and its frame is the dword at clip record
`+0x04` divided by 10000, the ticks per frame that the ordinary CutScenePlayer
update writes over the image value 10010 at the selected 30.0 rate
([clip timing](../resource/cut-scheduler-clip-timing.md#time-unit)).

| Bank | Schedulers | With a kick clip | Kick frames seen |
| --- | ---: | ---: | --- |
| `mgc` | 1060 | 529 | 30 only |
| `bid` | 1452 | 335 | 0, 2, 3, 5 (260 of them), 7, 9, 10 (28), 14, 19, 21, 22, 24, 29, 31, 35 and more |
| `wss` | 1649 | 130 | 0 to 19 and above |
| `btl` | 656 | 12 | 5, 10 |
| `fid` | 92 | 1 | 0 |

`bid` frame 5 matches the `cast_mon_NN` family, whose clip list is
BindActorClip, RaptureCasterSchClip, the kick clip and RapturePutActionLogClip,
as the [cast selector page](cast-selector-schedulers.md) lists for `cast_gen_1`.
The `wss` banks hold the `mon_main` schedulers of the monster skills. Example:
`m013/act/emp_emp/wss/base/0003` holds one `mon_main` span with a kick clip at
frame 65 and `0007` another at frame 65.

For the 16 models whose body bank holds an `init_pbNN` scheduler, schedulers
with a kick clip per bank (`wss` kick frames in brackets):

| Model | `wss` | `bid` | `mgc` |
| --- | --- | --- | --- |
| m004 | 0 of 9 | 2 of 8 | 8 of 16 |
| m009 | 2 of 28 [80, 90] | 9 of 20 | 8 of 16 |
| m012 | 0 of 21 | 10 of 21 | 8 of 16 |
| m013 | 2 of 12 [65] | 6 of 16 | 8 of 16 |
| m017 | 0 of 18 | 6 of 22 | 8 of 16 |
| m021 | 1 of 26 [20] | 5 of 14 | 8 of 16 |
| m031 | 2 of 19 [99, 100] | 6 of 31 | 8 of 16 |
| m035 | 0 of 8 | 3 of 9 | 8 of 16 |
| m037 | 5 of 30 [10, 11, 40] | 7 of 33 | 8 of 16 |
| m040 | 0 of 24 | 15 of 29 | 4 of 8 |
| m043 | 0 of 15 | 5 of 12 | 8 of 16 |
| m046 | 6 of 32 [13, 32] | 7 of 20 | 8 of 16 |
| m047 | 11 of 49 [0, 18, 29, 30, 39, 40] | 5 of 27 | 4 of 8 |
| m051 | 3 of 34 [18, 34, 60] | 10 of 25 | 4 of 8 |
| m054 | 3 of 28 [29, 100] | 7 of 27 | 4 of 8 |
| m852 | 7 of 48 [0, 5, 30, 41] | 8 of 23 | 4 of 8 |

The census says what the banks can play. It does not say which scheduler a
monster action selects, so it does not say which action drains a given
breakage change.

## Reproduction

1. Verify the executable size and SHA-256 above. Decode the cited ranges with
   Capstone in 32-bit mode over the mapped image.
2. `ghidra x-ref to 0x01338D2C` lists the four increment routines. `ghidra
   x-ref to 0x007BF2E0` lists the callers `0x0065A860` and `0x007BFBD0`.
   `ghidra x-ref to 0x007BF4D0` lists the calls of the delay drain.
   `ghidra x-ref to 0x0065A860` lists `0x0065A960` and `0x0065A9E0`.
3. Read the jump table at `0x00663AE8` and the byte table at `0x00663C08` to
   map subtype `0x39` to `0x00663860` and `0x3B` to `0x006638A4`.
4. For the census, walk the files named above with
   `tools/scb_clip_scheduler.py` on Python 3.11 and tally clip class names and
   `u32(record+4) // 10000`.

## Limits

No capture shows a `0x0144` and its result ordering on the wire for a break,
no live client run observed a drain, and no capture contains a recovery
transition. The result routine's receiver of subtype `0x39` is the `this`
passed by its callers `0x00587370`, `0x005873E0`, `0x005874B0` and
`0x0058C7D0`, which were not traced to an actor.
