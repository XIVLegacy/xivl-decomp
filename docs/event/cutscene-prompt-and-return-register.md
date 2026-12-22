# Cutscene prompts and the returned register

A CutScene playback result carries a boolean and a dword. With the default
result controller, the dword is one `ScheduleRegister` word of the cutscene
scheduler. The clip `RaptureReturnRegisterClip` chooses which word. Without
that clip it is register 0.

`RaptureAskClip` and `RaptureQuestInfoClip` open a prompt during playback and
store the answer in a register when they end.

## Source

Source: retail 1.23b `ffxivgame.exe`, PE32 x86, 15,996,808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. The observations come from `ghidra` CLI disassembly,
`zword` decompilation of `0x006FC5F0`, direct reads of vtable cells and
strings, and the slot catalog
[ffxivgame.vtable_slots.jsonl](../../config/ffxivgame.vtable_slots.jsonl).
Nothing was executed.

M is the CutManagerActor, D is a clip record with the
[shared header](../resource/cut-scheduler-clip-layout.md#clip-records), and
slot 3 is the routine that [ends a clip](../resource/cut-scheduler-clip-timing.md#phase-word).

## The returned dword

The [result producer](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport)
`0x0061A0B0` passes `u32(M+0x224)` to slot `+0x14` of the controller at
`M+0x174` (`0x0061A14A` to `0x0061A15C`) and puts the returned dword in the
result record at `+0x28`.

With the [default embedded controller](../net/ferry-scene-notice-producer.md#default-result-controller),
that slot is `0x007DFD50`. When controller `+4` is nonzero it calls the
wrapper's slot 50 (`0x00A03AF0`), which returns Scheduler+`0xF0`, and jumps to
slot 17 of that interface (`0x00A29AC0`). Slot 17 is the
[ScheduleRegister getter](../resource/cut-caption-actor-bindings.md#actual-parameter-interface-and-read).
The argument is therefore a register index, and the dword is
`ScheduleRegister[u32(M+0x224)]`. When controller `+4` is zero the result is 0.

Two stores to `M+0x224` were found:

| Store | When | Value |
| --- | --- | --- |
| `0x0061C57D` in `0x0061C4D0` | The start request is consumed | 0 |
| `0x0060EC40`, called only from `0x00827F94` by direct call | `RaptureReturnRegisterClip` begins | `s8(D+0x14)` |

`RaptureReturnRegisterClip` slot 1 is `0x00827F50`. It runs the base begin,
resolves M from the clip context, and stores only when `u32(D+0x10)` is 0.
The search for stores covered the displacement bytes in
`[0x0060E000,0x00622000)`. A store through a block copy or a computed address
is not excluded.

The stop path of `RapturePendingStopClip` does not read `M+0x224`. It passes
its own `s8(D+0x14)`, as the
[result producer page](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport)
records. The
[class census](../resource/cut-scheduler-clip-class-census.csv) lists no
`RapturePendingStopClip`.

INFERRED from the [register seeding](../resource/cut-caption-actor-bindings.md#setup-and-indexed-writes):
setup writes `0xFFFFFFFF` to registers 0 to 7 and then the `_play` integer
arguments from register 0 upward. A scene with no arguments, no
`RaptureReturnRegisterClip` and no clip that writes register 0 therefore
returns -1.

## Prompt request

`RaptureAskClip` slot 1 is `0x00814600` and `RaptureQuestInfoClip` slot 1 is
`0x00814E50`. Both post selector `0xA` with a record of `0x1C` bytes through
`0x007CE7B0`. The record is seven words: kind, three scalars, an integer
vector pointer, a string vector pointer and the clip.

The CutManagerElement arm at `0x005667E0` appends the record to the queue at
element `+0xA0`. `0x00564600` sends the head record on only while byte
`+0x9C` is 0, and then sets that byte. One prompt is therefore outstanding at
a time. `0x00578850` passes the record to the actor implementation (`LuaActorImpl` slot
34 is `0x0075D900`), and `0x006FC5F0` builds the `_onOpenUIClip` arguments.

The tag string for a kind is at `0x0134B564 + kind * 0x54`: 1 `Message`,
2 `Caption`, 3 `Ask`, 4 `PlaneMap`, 5 `QuestInfoAsk`. After the tag,
`0x006FC5F0` appends scalars 1 and 2, then:

| Kind | Following arguments |
| --- | --- |
| 1 | Every integer entry, then the strings |
| 3 | Scalar 3 booleans, where boolean i is bit i of the first integer entry, then the remaining integers, then the strings |
| Other | The strings |

## RaptureAskClip record

The begin reads the class key entry byte `u8(key+4)`. A value of 0 posts
nothing.

| Offset | Width | Use |
| ---: | ---: | --- |
| `D+0x14` | 4 | Scalar 2, the question text row |
| `D+0x18` | 4 | Scalar 1, the speaker actor class |
| `D+0x1C` | 4 | Scalar 3, the number of choices |
| `D+0x20` | 1 | Nonzero sets clip phase 1, which holds scheduler time. Zero sets phase 2 |
| `D+0x21` | 1 | Slot 3: nonzero calls `0x00A1C620`, which sets Scheduler+`0xC8` to 2 if it is 0 |
| `D+0x22` | 1 | Slot 3: ASCII register letter |
| `D+0x23` | 8 | Key byte 1: nonzero byte i selects integer register i |
| `D+0x2B` | 5 | Key byte 1: nonzero byte j selects string register j |
| `D+0x24` | 4 | Key byte 2 or more: bits 0 to 7 select integer registers, bits 20 to 24 select string registers |

The first selected integer register is therefore the choice mask.

Slot 3 is `0x00814470`. For key byte 0 it writes register 0. For any other key
byte the index is `s8(D+0x22) - 'A'`, and it writes only for an index from 0
to 7. The word written is clip `+0x38`.

## RaptureQuestInfoClip record

| Key byte | Posted scalar 1 | Phase | Register written by slot 3 (`0x00814D50`) |
| ---: | --- | --- | --- |
| 0 | `u32(D+0x14)` | 1 | `s8(D+0x18) - 'A'` |
| 1 | `u32(D+0x14)` | 1 when `u8(D+0x19)` is nonzero, else 2 | `s8(D+0x18) - 'A'` |
| 2 or more | No post | Not set by this routine | 0 |

For key byte 1, a nonzero `u8(D+0x1A)` also makes slot 3 call `0x00A1C620`.
Scalars 2 and 3 are not assigned by this producer.

## Answer

The `_onOpenUIClip` return reaches slot 1 of the CutScene script control,
`0x006F3390`. INFERRED: that slot is the handler of the request that
`0x006FC5F0` registers. For an integer return it goes through `0x0072B060`,
`0x0075B210` and `0x00564650` to `0x005684E0`. That routine posts selector 3
with a record of `0x2C` bytes: the kind at `+0`, zero at `+4`, the value at
`+8` and the clip at `+0x28`. It removes the queue head and clears byte
`+0x9C`.

The CutManagerActor case 3 of `0x0061C6C0` (`0x0061C72B`) calls clip slot 14
with the value when the kind is 3 or 5 and the second word is 0. For every
kind with a nonnull clip it then calls slot 12 with 0, which clears the phase
word. Slot 14 of both prompt classes stores the value that slot 3 later writes
to the register.

## Shipped records

OBSERVED with a local walk of every scheduler below `client/cut` of the same
build, using `tools/scb_clip_scheduler.py`. The walk itself is not tracked.

All 76 `RaptureAskClip` records have key byte 2 and length 40. Their
`D+0x24` words are 1, 3, 5 and `0x41`. All 27 `RaptureQuestInfoClip` records
have key byte 1 and length 28. `D+0x14` is a value in the quest ID range in 26
of them and 0 in one.

All 54 `RaptureReturnRegisterClip` records have key byte 0, `u32(D+0x10)` of
0 and one of three register indexes. They are in 35 schedulers:

| `D+0x14` | Records | Cut directories |
| ---: | ---: | --- |
| 1 | 21 | `cnj20010`, `cnj30620`, `gla30010`, `gla30020`, `hrv30610`, `man20140`, `rtn0g010`, `rtn0l010`, `rtn0u010` |
| 2 | 32 | `alc20010`, `alc30020`, `arc20020`, `bsm40010`, `cnj30620`, `cul30610`, `etc5g110`, `etc5g310`, `etc5l110`, `etc5l310`, `etc5u110`, `etc5u310`, `exc30020`, `fsh40020`, `gc010714`, `gc010810`, `gld30610`, `lnc30010`, `lnc30030`, `lnc30610`, `min30620`, `thm20010`, `thm30010`, `thm30610`, `thm30640`, `wvr30010` |
| 6 | 1 | `man20603` |

In each of the 35 schedulers, the returned index is also the target of a prompt
letter or of a
[SetNumberRegisterClip](../resource/cut-track-gate-random-and-register-clips.md#register-clips)
in that scheduler. In 31 it is a prompt letter. In `man20140`, `rtn0g010`,
`rtn0l010` and `rtn0u010` the Ask records store to register 0,
`SetNumberRegisterClip` writes register 1, and register 1 is returned.

## Limits

- The controller selected at result time was not observed, as the
  [ferry page](../net/ferry-scene-notice-producer.md#default-result-controller)
  notes.
- The [skip state](../resource/cut-scheduler-clip-timing.md#skip-state) records
  which prompt clips end on a skip and what Scheduler+`0xC8` does. An aborted
  scene was not traced.
- The meaning of a particular returned value belongs to the calling script.
