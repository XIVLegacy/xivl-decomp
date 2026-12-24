# Effect caster clips and damage side

A weaponskill effect bank starts its caster motion through a chain of
scheduler clips, and the receiver of a hit picks a damage motion by the side
the attacker stands on. This page records the enter routines of the two
caster scheduler clips, the scheduler chain of three installed `wsc` banks,
the side code of `0x007BF8C0`, the motion names `0x007BBDD0` tries, and the
contents of the installed `dead` schedulers. The
[attack scheduler selection](attack-scheduler-selection.md) page owns the
auto attack scheduler and the reaction name table. The
[packed selector](animation-bank-routing.md#packed-selector) and
[posture source](animation-bank-routing.md#posture-source-and-snapshot)
sections own the bank loads and the `main` search of `0x00844330`. The
[fall progression](locomotion-selection.md#fall-progression-and-return-to-field)
section owns the death phases and their scheduler names.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. All native addresses are VA.

Producing tools are `ghidra` CLI driving Ghidra `12.1.4` disassembly and
cross-reference queries, and reads of the file-backed PE sections for
strings, jump tables and constants. Every lane, offset and constant below was
read from instruction text or section bytes. Install measurements walk the
RES directories of `xivl-tools:docs/formats/sedb-res.md`, nested RES entries
included, and parse each `SEDBSCB` child with `tools/scb_clip_scheduler.py`.
A clip start frame is `u32(D+4)` over 10000 ticks
([clip timing](../resource/cut-scheduler-clip-timing.md#time-unit)), and a
MotionClip end frame is `u32(D+0x18)` over 10000. Everything native here is
static.

## Caster clip enter routines

STATIC. The RTTI catalog
([ffxivgame.rtti.json](../../config/ffxivgame.rtti.json)) gives
`RaptureCasterManagedSchClip` the 42-slot vtable at RVA `0xc12424` (VA
`0x01012424`) and `RaptureCasterSchClip` the one at RVA `0xc117e4` (VA
`0x010117E4`). Slot 1 of the first is `0x00820880` and slot 1 of the second
is `0x0081E3D0`.

`0x00820880` asks the bound actor's object at `+0xF0` for its vfx parameter
(virtual `+0x6C`). A null parameter formats the literal
`[ERROR] RaptureCasterManagedSchClip: None Set VfxParameter` (`0x010119D8`,
pushed at `0x008208C5`). A parameter whose dword `+4` is not `0x00766678`
takes the other exit at `0x00820920`. Otherwise it calls `0x00820680` with
its argument (`0x00820968`).

`0x00820680` loads the clip record D from clip `+0x14` (`0x008206BA`) and
passes `D+0x11` (`LEA ECX,[EBP+0x11]` at `0x008206F2`) as the first argument
of `0x0081FF40` (`0x00820700`).

`0x0081FF40(name, scheduler, out)`:

- binds the actor of ordinal `u8(D+3)` through `0x00A1FFA0` and compares its
  class (virtual `+0x10`) with the descriptor `0x00A1BB80` returns for the
  literal `ProxyActor` (`0x01011AF0`). A different class returns 0
  (`0x0081FF9D..0x0081FFA9`)
- copies the name into a 16-byte buffer (`0x0062E2D0(buffer, name, 0x10)` at
  `0x00820020`) and looks it up with the type word `0x00736362` (`scb`)
  through virtual `+0x10` of the actor's resource object
  (`0x00820025..0x0082003E`)
- on a miss, or without that object, looks the same key up through
  `0x007CB890` on the resource manager of the scheduler
  (`0x00820062..0x0082009C`)

`0x0081E3D0` formats `[ERROR] RaptureCasterSchClip: None Set VfxParameter`
(`0x01010D50`, pushed at `0x0081E6FB`) for a null parameter. It resolves an
actor through `0x0081D890` (`0x0081E4A1`), then branches on the signed byte
`+0xC` of the parameter (`0x0081E4AE`). Each branch appends 8-byte entries of
an actor id and a second dword to the list at clip `+0x50` through
`0x0081F090`, which only appends:

- not negative: one entry for each item below the count of `0x0080B0F0`, with
  dword `+8` and signed byte `+0xC` of the `0x0080B020` item
  (`0x0081E4B8..0x0081E500`)
- negative: the action targets of the parameter. A zero count of
  `0x007A0FE0` appends the id of `0x007A1030`, parameter `+0x74`, with -1
  (`0x0081E507..0x0081E530`). Otherwise each target index passes the presence
  test `0x007A1070` and a kind from `0x007A1080` other than 5 before
  `0x007A0FF0` reads the target id, which is appended with -1 unless the pair
  of id and `0x007A1000` byte was already taken. When byte `+0x24` of the
  target list is set the walk starts at index 1 (`0x0081E53E..0x0081E569`)

MEASURED. In every installed record read for this page,
RaptureCasterManagedSchClip holds a NUL-terminated scheduler name at
`D+0x11` and RaptureCasterSchClip one at `D+0x10`, each inside 16 bytes.

## Caster clip child start

STATIC. `ghidra` CLI cross references and Capstone decoding of the pinned
image give this route. Slot 2 of the RaptureCasterSchClip vftable,
`0x0081E250`, works through the list at clip `+0x50`. While the index
`+0x80` is below the entry count and the countdown `+0x84` is zero, it calls
`0x0081DFF0` at `0x0081E315`, the one direct call of that routine. After a
success it loads the countdown from `u32(D+0x20)`. The index advances after
either result.

`0x0081DFF0` is the reader of the `D+0x10` name:

1. It resolves the source actor, parameter `+0x74`, through `0x0081D890` and
   requires nonzero from its virtual `+0x258`.
2. It passes `D+0x10` (`ADD EBP,0x10` at `0x0081E09C`) to `0x0081D8E0`. That
   copies up to 16 bytes and looks the name up with type word `0x00736362`
   (`scb`) through virtual `+0x10` of the source actor, and on a miss through
   `0x007CB890` on the resource manager of the clip's scheduler.
3. It resolves the actor of the current entry through `0x0081D890` and requires
   a nonzero `actor+0x12F0`, the effect controller of that actor.
4. It copies the parameter (`0x007C7F80`), empties the copy's list
   (`0x0080C340`) and appends one 16-byte item with the entry id at `+8` and the
   second value at `+0xC` (`0x0080D8A0`).
5. It calls virtual `+0x08` of that effect controller with the source id, an
   index from the resource manager, the resource and the copy
   (`0x0081E159..0x0081E179`). With the CharaActor table `0x00FF5628`, cell
   `0x00FF5630` selects `0x0080E050`, which forwards to `0x0080CC00` with a
   fifth argument of 1.

`0x0080CC00` returns zero when controller dword `+0x30` is zero. Its surviving
branch is the one on the
[action queue handoff](../resource/action-queue-scheduler-handoff.md#context-and-embedded-dispatch),
which leads from the resource to a base Scheduler and its CutSceneObject W.
For a nonzero W the fifth argument also calls W virtual `+0x2C`, before
virtual `+0xEC`.

STATIC. Slots 1 and 2 run from the scheduler that holds the clip. Its tick
calls slot 1 when the clip [begins](../resource/cut-scheduler-clip-timing.md#begin),
and slot 2 in the same tick and then from the running pass, as
[update](../resource/cut-scheduler-clip-timing.md#update) records. That
dispatch goes through the clip vftable. The class is not one of the twenty
that the timing page covers, so its cells were read here. Slot 30 is
`0x00B73290`, so by the first begin test the clip begins only while bit 1 of
scheduler byte `+0x90` is set. The code that sets that bit is unknown on that
page. Slot 1 calls the base begin, and past its parameter test it sets phase 2
(`0x0081E45E..0x0081E462`) and clears `+0x80` and `+0x84`. Phase 2 keeps the
clip from ending by duration. Slot 2 calls the base update (`0x0081E294`)
before its list work.

So the clip starts a scheduler built from the named resource on the listed
actor's effect controller when its scheduler begins and updates the clip, under
the begin tests, the conditions of that handoff and the lookups above. The bank
that answers a lookup, and how the child's BindActorClips map the source and
the listed actor, were not traced.

## Weaponskill effect banks

MEASURED. `client/vfx/wsc/1027` (214656 bytes) holds three schedulers:

| Scheduler entry | Clips (start frame) |
| --- | --- |
| `system\shoot_ws\main\bin\main` | BindActorClip 0, RaptureCasterManagedSchClip `sht00` 0, RaptureCasterManagedSchClip `ws_main` 0, RaptureActionSelectClip 0, ClipSyncClip 108 |
| `weapon\wgp\uraken01\main\bin\ws_main` | BindActorClip 0, RaptureServerMoveStopClip 0, RaptureStatusLockClip 0, RaptureClientMoveStopClip 0, MotionClip 0 to 65, RaptureSoundClip 26, ActionClip 26, RaptureCasterSchClip `wsw_csla1tar` 34, MotionClip 65 to 110, ClipSyncClip 80 |
| `weapon\wgp\uraken01\wsw_csla1tar\bin\wsw_csla1tar` | BindActorClip, RaptureSoundClip, RaptureActionSelectDamageMccClip, ActionClip, all at 0 |

The bank also holds 5 vtex, 6 vmdl, 2 veff, 2 leaf, 2 vins and 2 `ACB`
entries. Its strings name the motions `cbbm_ws_z_1` and `cbbm_ws_z_2`. Both
are entries of `client/chara/pc/c001/act/clw_clw/wsc/base/0001`, which holds
no scheduler.

`client/vfx/wsc/1028` (351128 bytes) and `client/vfx/wsc/0008` (249076
bytes) have the same `main`. Their `ws_main` starts the target scheduler
`18_0063` or `18_0008` at frame 30, holds two MotionClips at 0 to 65 and 65
to 110, and names `cbbm_ws_t_1`/`_2` or `cbbm_ws_d_1`/`_2`. Those motions are
entries of `clw_clw/wsc/base/0002` and `0003`, which hold no scheduler
either. No scheduler or entry named `sht00` was found in these six files.

INFERRED. The caster motion of these effects lives in `ws_main`, one
RaptureCasterManagedSchClip below the `main` that `0x00844330` finds, and its
motion names resolve in the character bank of the weapon set.

## m023 weaponskill banks

MEASURED. These are
`client/chara/mon/m023/act/emp_emp/wss/base/<NNNN>`. Each of `0001` to `0005`
holds `vfx\system\shoot_mon\main` and its own `mon_main`. Each `main` starts
RaptureCasterManagedSchClip `sht00` at frame 0 and `mon_main` at frame 10, and
holds no MotionClip. None of the five banks holds a scheduler named `sht00`.

| Bank | Bytes | SHA-256 |
| --- | ---: | --- |
| `0001` | 264528 | `f418fe9f0fc8f848b60935ed88552705f05318e50e285fe2e567f18ba6b0da76` |
| `0002` | 235088 | `3c2d7091f860b6ae43e27e7c9426bd417d34470f6bbdb54fece35520829a802a` |
| `0003` | 253296 | `67c6edeb2607f6c16e02e5bd0c02e6ea7524ddc2bd52a432fca842bd9e27709f` |
| `0004` | 195488 | `8c65150d10a9dbddcf8f34972aed7ee617edfa6cb2feffa3f1ff761e6819b877` |
| `0005` | 355696 | `5f72eacf48b33fa20ac305d855ab54c38c4fcd4eac1c93b5c1b71e2fd52abfeb` |

Frames in this table are on the `mon_main` clock. The motion strings are those
inside each `mon_main` span.

| Bank | Motion names | MotionClip end frames | Damage route |
| --- | --- | --- | --- |
| `0001` | `cbbm_throw` | 60 | RaptureCasterSchClip `m023_0001` at 30 |
| `0002`, `0003` | `cbbm_abl_3` | 60 | RaptureActionSelectDamageMccClip at 40 |
| `0004`, `0005` | `cbbm_sp_a01_1`, `cbbm_sp_a01_2` | 55 and 90, the second starting at 55 | RaptureCasterSchClip `m023_0004` or `m023_0005` at 27 |

The `m023_0001`, `m023_0004` and `m023_0005` schedulers are in their own banks
and each holds a RaptureActionSelectDamageMccClip at frame 0. INFERRED: with
each child starting on its parent clip's frame, the damage select of banks
`0004` and `0005` falls 37 frames after `main` starts. The run-time start of
each child and the bank that answers `main` were not observed.

## Installed effect sound clips

MEASURED. These are the RaptureSoundClip records of the effect banks below,
read with `tools/scb_clip_scheduler.py`. The
[RaptureSoundClip consumer](../resource/cut-scheduler-clip-payloads-ranks-14-22.md#rapturesoundclip)
owns the fields. Every record is 44 bytes with flag word 1 at `D+0x14`, slot
0 at `D+0x18`, volume 1.0 at `D+0x1C`, 0 at `D+0x20` and one resource ID at
`D+0x28`. The key entry byte is 3 in the `vfx` banks and 2 in the `m023`
banks. Frames are on the clock of the named scheduler.

| Bank | Scheduler | Start frame | Resource ID |
| --- | --- | ---: | --- |
| `client/vfx/mgc/0101` | `care1_tar` | 0 | `0x286D0068` |
| `client/vfx/mgc/0102` | `abi2reis1tar` | 18 | `0x286D00C0` |
| `client/vfx/wsc/1027` | `ws_main` | 26 | `0x33FE0010` |
| `client/vfx/wsc/1027` | `wsw_csla1tar` | 0 | `0x33FE0011` |
| `m023` `0001` | `m023_0001` | 10 | `0x33FD00F4` |
| `m023` `0001` | `mon_main` | 30 | `0x33FD00F3` |
| `m023` `0002` | `mon_main` | 25 | `0x33FD00ED` |
| `m023` `0003` | `mon_main` | 34 | `0x33FD00EE` |
| `m023` `0004` | `m023_0004` | 10 | `0x33FD00F2` |
| `m023` `0004` | `mon_main` | 30 | `0x33FD00F1` |
| `m023` `0005` | `m023_0005` | 10 | `0x33FD00F0` |
| `m023` `0005` | `mon_main` | 30 | `0x33FD00EF` |

`client/vfx/wsc/1027` has SHA-256
`50d9e0c4f5ff5d4b109917dd11658d120ca7b08e24aa1d99cd6ae42d87b20443`. The
`m023` banks are those of the section above. The
[cast selector page](cast-selector-schedulers.md#selected-magic-completion-schedulers)
identifies `mgc/0101` and its other clips, and the
[revival scheduler records](animation-bank-routing.md#revival-scheduler-records)
do the same for `mgc/0102`. These records do not show that a client session
played a sound.

## Damage side `0x007BF8C0`

STATIC. `0x007BF8C0(record, flag, mode)` has one caller, `0x0065E50E` in
`0x0065E4E0`. It returns at once when the receiver's virtual `+0x268` is
nonzero (`0x007BF8EE..0x007BF8F2`). `battle` is true when the receiver's
signed byte `+0xB39` is 2 or `0x51` (`0x007BF8FA..0x007BF910`).

For `mode` below 4 and a source actor `0x007A0150(record+0x74)`:

- `d = source - receiver`, both positions through virtual `+0x88`
  (`0x007BF945..0x007BF972`)
- when `|d|` is at least the float 0.001 at `0x00FB7AB4` (`0x007BF99A`),
  `a = atan2(d.x, d.z) - facing`, with `d.x` and `d.z` loaded at
  `0x007BF9BC` and `0x007BF9C0` for `0x009DAEBA` and the facing the float
  `+4` of the receiver's virtual `+0x94` (`0x007BF9DB`)
- mode 1 adds the binary64 at `0x00F62F48` (pi), mode 2 subtracts the one
  at `0x00F62FF8` (pi/2) and mode 3 adds it (`0x007BF9ED..0x007BFA1A`)
- `0x007BFA1E..0x007BFA64` adds and subtracts the binary64 2pi at
  `0x00F62FE0` until `a` lies in the range above -pi up to pi

| Range of `a` | Code | Locators |
| --- | ---: | --- |
| -pi/4 to pi/4, both included (`0x00FE81B0`, `0x00FE81A8`) | 1 | `0x007BFA66..0x007BFA8A` |
| -3pi/4 (`0x00FE81A0`) up to -pi/4 | 8 | `0x007BFA94..0x007BFAAC` |
| above pi/4 up to the float 3pi/4 at `0x00FE8198` | 2 | `0x007BFAB6..0x007BFACD` |
| anything else | 4 | `0x007BFAD7` |

Without a source actor, with `|d|` below 0.001, or with `mode` at least 4,
the code comes from the signed remainder of `mode` by 4 through the table at
`0x007BFBB4`: 0 gives 1, 1 gives 4, 2 gives 8 and 3 gives 2
(`0x007BFAE1..0x007BFB1E`).

It then walks the u16 row count at `record+0x98` with rows of 0x14 bytes,
the target at `record+0xA0` and the effect id at `record+0xA8`. The first
row whose target is the receiver's `+0xDC` and whose kind `(E >> 27) & 0xF`
is 1, 2 or 7 calls `0x007BBDD0(flag, code, battle)` (`0x007BFB50..0x007BFB99`).

## Damage motion names `0x007BBDD0`

STATIC. `0x007BBDD0` has 13 direct callers, from `0x007BFB99` to
`0x007C0C00`. Each name goes to `0x007BA0E0`, and the first that returns
true ends the list. `battle` selects the first string of each pair below
(`cbbm_`/`cbba_`), and false the second (`cbnm_`/`cbna_`).

When `0x007A3EE0(receiver+0x590)` is true, `+0x1C` of `this` is 0 and `flag`
is nonzero, the code goes through the table at `0x007BC0B8`:

| Code | Names in order | Strings |
| ---: | --- | --- |
| 1 | `dmgm_f`, `add_dmgh_f` | `0x00FE6660`..`0x00FE6688` |
| 2 | `dmgm_r`, `dmgm_f`, `add_dmgh_r`, `add_dmgh_f` | `0x00FE6708`..`0x00FE6768` |
| 4 | `dmgm_b`, `dmgm_f`, `add_dmgh_b`, `add_dmgh_f` | `0x00FE6778`..`0x00FE67D8` |
| 8 | `dmgm_l`, `dmgm_f`, `add_dmgh_l`, `add_dmgh_f` | `0x00FE6698`..`0x00FE66F8` |

The `dmgm` names take the `m` prefix (`cbbm_dmgm_f`) and the `add_dmgh` names
the `a` prefix (`cbba_add_dmgh_f`).

Otherwise the table at `0x007BC0D8` plays the additive names: code 1
`add_dmg_f`, code 2 `add_dmg_r` then `add_dmg_f`, code 4 `add_dmg_b` then
`add_dmg_f`, code 8 `add_dmg_l` then `add_dmg_f`, as `cbba_` or `cbna_`
(strings `0x00FE6580`..`0x00FE6650`). Any other code plays nothing.

INFERRED. Code 1 is the front, 4 the back, 2 and 8 the two flanks, from the
pi offset of mode 1, the pi/2 offsets of modes 2 and 3, and the `_f`, `_b`,
`_r` and `_l` suffixes of the names each code tries.

### Full-body gate `0x007A3EE0`

STATIC. `0x007A3EE0(S)` is the `receiver+0x590` predicate above. It switches
on the committed state byte `S+0x5A9` through the byte table `0x007A3F48`
and the jump table `0x007A3F30` (`0x007A3EE0..0x007A3EF3`). A state above
`0x5C` and every state not listed below returns true
(`0x007A3F2B`). The listed states forward to a machine predicate on a
member of S, each of which reads the machine's current state dword at
machine `+0x2C`:

| `S+0x5A9` | Predicate | Machine at | Current state read | True for |
| --- | --- | --- | --- | --- |
| `0x00`, `0x46` | `0x008AA020` | `S+0x04` | `S+0x30` | 0 and 1 |
| `0x02`, `0x51` | `0x008A8C50` | `S+0x64` | `S+0x90` | 0 to 7, `0x1D`, `0x1E` |
| `0x0F` | `0x008AA610` | `S+0x1D0` | `S+0x1FC` | 0, 1, `0x18`, `0x19` |
| `0x5B` | `0x008A9560` | `S+0x230` | `S+0x25C` | 0 to 7, `0x1D`, `0x1E` |
| `0x5C` | `0x008AACC0` | `S+0x28C` | `S+0x2B8` | 0, 1, `0x18`, `0x19` |

The true sets come from the byte tables `0x008A8C74`, `0x008AA634`,
`0x008A9584` and `0x008AACE4` read through their jump tables, and each
predicate returns false above its table range (above `0x1E` for `0x008A8C50`
and `0x008A9560`, above `0x19` for `0x008AA610` and `0x008AACC0`). The machines at `S+0x04` and `S+0x64` are the
field and battle locomotion machines installed for states `0x00`/`0x46` and
`0x02`/`0x51` in
[locomotion selection](locomotion-selection.md#posture-inputs-and-selected-machine).
INFERRED: the dwords at `S+0x30`
and `S+0x90` are the state numbers of the
[state machine](locomotion-selection.md#state-machine) (idle 0 and 1, turns
2 to 5, walk starts 6 and 7 among the first eight), so a walk or run loop and
a stop are outside the field machine's true set. The battle numbering is on
[battle motion states](battle-motion-states.md#full-body-gate).

### Installed additive damage names

MEASURED. A byte search of every file below `client/chara` for the strings
`cbba_add_dmg` and `cbna_add_dmg` finds the following. The strings are
names inside bank files, which does not by itself show a clip body.

| Directory | Names found |
| --- | --- |
| `pc/c001` to `pc/c009` | Each holds `cbba_add_dmg_f` 55 times and `cbna_add_dmg_f` 5 times, in 12 bank files |
| `pc/c022`, `pc/c023` | `cbba_add_dmg_f` 5 times and `cbna_add_dmg_f` 5 times |
| `pc/c021` | `cbna_add_dmg_f` 10 times |
| `pc/c010`, `pc/c024`, `pc/c025` | None |
| `mon` | `cbba_add_dmg_f` 405 times, `cbna_add_dmg_f` 60 times, and `cbba_add_dmgh_f`, `_b`, `_l`, `_r` 65 times each |

No `pc` bank holds `add_dmg_b`, `add_dmg_l` or `add_dmg_r`. A code 2, 4 or 8
hit on a `pc` model therefore reaches its `add_dmg_f` fallback from the
name list above, if the bank resolves that name. Reproduce with
`grep -rlaE "cb[bn]a_add_dmg" client/chara/pc/c001` and the same search with
`-o -h` piped to `sort | uniq -c` on each directory.

## Installed `dead` schedulers

MEASURED. No file below `client/chara/pc/c001/act` (995 files) holds a
scheduler entry whose last path component is `dead1` or `dead2`. Twelve hold
one named `dead`. Each `dead` read below holds BindActorClip,
RaptureServerMoveStopClip and RaptureClientMoveStopClip at frame 0 and one
MotionClip from frame 0. The c001 `clw_clw` one also holds a
RaptureCharaActionSoundClip at frame 10.

| Bank | Scheduler entry | MotionClip end frame |
| --- | --- | ---: |
| `pc/c001/act/emp_emp/bid/base/0001` | `sch\pc\c001\emp_emp\s_bid00` / `dead` | 155 |
| `pc/c001/act/clw_clw/bid/base/0001` | `sch\pc\c001\clw_clw\s_bid00` / `dead` | 125 |
| `pc/c001/act/swd_emp/bid/base/0001` | `sch\pc\c001\swd_sld\s_bid00` / `dead` | 120 |
| `pc/c001/act/clb_sld/bid/base/0001` | `chr\sch\pc\c001\swd_sld\dead` | 120 |
| `pc/c001/act/2bw_emp/bid/base/0001` | `sch\pc\c001\2bw_emp\s_bid00` / `dead` | 120 |
| `pc/c003/act/emp_emp/bid/base/0001` | `sch\pc\c003\emp_emp\s_bid00` / `dead` | 155 |
| `mon/m011/act/emp_emp/bid/base/0000` | nested `s_bid00` / `dead` | 100 |
| `mon/m502/act/emp_emp/bid/base/0000` | nested `s_bid00` / `dead` | 97 |

A slash separates a nested RES entry from the scheduler entry inside it.

INFERRED. With no `dead1` and no `dead2`, death phase 1 of
[fall progression](locomotion-selection.md#fall-progression-and-return-to-field)
starts `dead` and stores phase 4 for these banks. Phase 4 ends near the last
frames of the scheduler, before the dead pose of phase 5.

## Open

- The actor that a RaptureCasterSchClip child's own clips bind, and the bank
  that answers the child name lookup. For a craft `main`, the actors that the
  clip lists are also open. The
  [craft one-shot claim](crafting-presentation.md#craft-idle-and-one-shot-banks)
  keeps these as three separate unproved links.
- The `mode` and `flag` that `0x0065E4E0` passes to `0x007BF8C0`, and the
  callers of `0x007BBDD0` other than `0x007BF8C0`.
- The role of `sht00`. The enter of RaptureActionSelectDamageMccClip and the
  damage schedulers it leads to are on the
  [hit damage schedulers](hit-damage-schedulers.md) page.
