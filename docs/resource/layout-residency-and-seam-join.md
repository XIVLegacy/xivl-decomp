# Layout block release, manager readiness and the seam join

This page records when resident layout blocks are released, how the low layout
selects its blocks, which manager states stream, what drains the deferred
block set, and what the layout element keeps across a seam SetMap. It builds on
[Layout manager block selection](layout-block-streaming.md),
[Layout residency modes](layout-block-residency.md) and
[Repeated SetMap and the layout loading byte](../net/seam-layout-staging.md).

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| Selection passes, two rebuild routes and owner release free blocks. Resident folders are exempt from the first three | STATIC | [Release](#release) |
| The deferred set is drained by manager update `0x00650750`, one block per call unless scene byte `+0x1F9` or `+0x1FB` is set | STATIC | [Deferred set](#deferred-set) |
| A manager with two or more deferred folders streams, one with fewer loads all, apart from types 0, 1 and `0x4000` to `0x4002` | STATIC | [Manager readiness](#manager-readiness) |
| Zone entry does not raise mode 5. The reached setter calls are in two cut clips | INFERRED, assumes the unreferenced camera wrappers are not reached indirectly | [Mode 5](#mode-5) |
| Mode 5 loads all only for type `0x1000` managers | STATIC | [Mode 5](#mode-5) |
| Scene `+0x1F0` is the region request mode, and 3 is the cut background setup mode | STATIC | [Scene bytes](#scene-bytes) |
| The low layout takes its blocks from the name pairs of a separately resolved low record | STATIC | [Low layout selection](#low-layout-selection) |
| The repeated self `0x00CA` finds slot 2 true | INFERRED, no replacement writer is shown to run at a map change | [Self element](#self-element) |
| At the seam SetMap, L `+0x94` is the incoming region and `+0xBC` is clear | INFERRED, depends on an earlier consumption for that region | [Region and byte](#region-and-byte) |
| A staged region with no consuming arrival stays staged until a consumer or reset runs | STATIC for direct stores | [Unconsumed stage](#unconsumed-stage) |
| The camera carries on unchanged across a seam | INFERRED, rests on both seam joins and the dropped self `0x00CE` | [Camera and streaming](#camera-and-streaming) |

## Evidence identity

- Binary: retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
  `0x00400000`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
  Addresses are VAs.
- Tools: Capstone x86-32 disassembly of the file-backed PE. Call sites come
  from a scan of `.text` for relative calls and jumps. Byte writers come from
  a scan for the displacement followed by a decode. Table cells and float
  constants were read from the image. No client execution was used.
- Scene means the MapLayoutActor. L means the MapLayoutElement. Manager
  offsets are those of the complete object.

## Release

STATIC. A folder whose flag byte `+0x12` has bit 0 set is skipped by both
`0x00645660` and `0x0064DD30`, including the release-all form.

| Trigger | Route | Form |
| --- | --- | --- |
| A selection pass of a streaming manager no longer requests the block | `0x00645660` marks, the pass requests, `0x0064DD30(0)` releases what stays marked | Deferred or immediate, see [Release](layout-block-residency.md#release) |
| Arrival [stage 8](../net/seam-layout-staging.md#same-zone-continuation-through-stage-12) with L `+0xBC` set | L posts local record `0x14`. Scene arm `0x0062CE05` calls `0x006294D0(0)` | All blocks, immediate |
| Region request with transition result 4 or 5 | `0x0062D3A4` calls `0x006294D0(0)` | All blocks, immediate |
| `0x0064EAB0`, no direct reference or table cell found | Releases each manager as `0x0064E1B0` does, skipping type `0x1000` when its argument is nonzero | All blocks, immediate |
| Region request that [replaces the layout owner](seasonal-decoration-update-order.md#pending-region-and-owner-construction) | `0x0062C760` | Owner teardown |
| Block manager destruction `0x0064BC50` | Releases every entry of its deferred set | Immediate |

`0x006294D0` returns when scene byte `+0x1FA` is set. Otherwise it sets
`+0x1FA` and `+0x1FB` and calls `0x0064E1B0` on each manager in the vector at
`+0x138` whose state is not `0x0A`. A nonzero argument also skips type
`0x1000`, and both calls above pass 0. `0x0064E1B0` calls `0x0064DD30(1)`,
which ignores the unload byte and releases through the factory `0x01365788`
slot `+0x38`, then picks the manager state again with `0x00644B10` and clears
its cached record at `+0x1F0`. `+0x1FA` clears at `0x0062AC93` once
`0x00626A80` reports nothing pending, and a region request also writes it
(`0x0062D36D`, `0x0062D3B2`, `0x0062D3CA`).

Delivery of record `0x14` to the scene is conditional on the
[local envelope transport](../event/airship-scene-sequence.md#map-loading-state-and-writers).

## Deferred set

STATIC. The block manager's member at `+0x30` is a set keyed by block
pointer. `0x0062F320` looks the key up and `0x00655D60` inserts it. Before the
insert, `0x0064DD30` removes the block from the live member at `+0x0C`.

Manager primary slot 7, `0x00650750`, calls `0x00650520` (queued creations)
and then `0x006488A0`, the consumer. `0x006488A0` returns when the set is
empty or block manager byte `+0x3C` is set. Otherwise it releases one entry
through the factory slot `+0x38` and erases it. When scene `+0x1F9` or
`+0x1FB` is set it releases every entry in the same call. `0x00650520` applies
the same one-or-all rule to queued creations.

The two bytes have these further effects.

| Site | Effect when either byte is set |
| --- | --- |
| `0x0064C236`, `0x0064C49C` | Blocks are created at once, not queued |
| `0x0064DE10` | Released blocks bypass the deferred set |
| `0x0065042E..0x00650459` | Block byte `+0x91` is cleared. With both clear it is set when manager `+0x1A8` is below 5 or block priority `+0x94` is above 10 |

`0x00650750` also bounds its block loop by time, computed as performance
counter times 1000000 over `0x004B3F20`. The deadline is 10000 ahead, or 30000
with `+0x1F9` set. The loop can stop early only while `+0x1FB` is clear, after
a block handler has returned true, at a block that passes the `+0x91` test
above. `+0x1A8` counts the blocks in states 1 to 5.

## Manager readiness

STATIC. Manager byte `+0xF4` is bit 0 of byte `+0x2C` of the LaySettings node,
stored at `0x0064F4A9..0x0064F4B1` (through interface offset `+0xF0`). The
constructor clears it (`0x00651D4F`).
Per-frame selection `0x00650A20` returns while it is clear. The load-all pass
does not test it, and neither does the state choice for two or more deferred
folders.

State dword `+0x140` runs through dispatcher `0x00648950`. The
[earlier states](map-layout-request-boundary.md#registered-states-and-typed-view)
acquire the resource.

| State | Dispatch | Next |
| ---: | --- | --- |
| 5 | `0x00645520` waits for `0x00623E20` | `0x00644B10` result |
| 6 | `0x0064E200` runs load-all `0x0064C330` | 9 |
| 7 | `0x0064C1D0` waits for a nonnull scene `+0x164` | 8 |
| 8 | Slot 17, `0x00650A20`, per-frame selection | stays |
| 9 | No call | stays |
| `0x0A` to `0x0D` | Clears busy byte `+0x1B0` | stays |

`0x00623E20` is the set-wide test. It returns false while scene `+0x188`
(pending region) is nonzero and an owner exists. With an owner it requires
every retained manager to be in state 5 or higher (`0x00644E90`).

`0x00644B10` picks the state in this order.

1. Type `0x1000` with scene byte `+0x1FE` set: clear the byte, state `0x0A`.
2. Manager byte `+0x1B2` set: state `0x0A`.
3. Scene byte `+0x1BB` set and type not 0 or 1: state 7 when the deferred
   folder vector `+0x110/+0x114` holds two or more boxes (`0x00653830`). With
   fewer, state 7 for types `0x4000` to `0x4002` with `+0xF4` set.
4. Otherwise state 6.

The constructor sets `+0x1BB` at `0x0062D70E`, and a scan of
`0x00610000..0x00660000` found no other store. A field layout with many deferred folders therefore streams from entry
and never takes the load-all pass.

`0x0062D1C0` sets `+0x1FE` when the request mode is not 3 and the incoming
zone at scene `+0x198` is `0xEF`, `0xFA` or `0x100`
(`0x0062D228..0x0062D247`). The first low manager to reach `0x00644B10` then
stays unloaded.

The [busy byte](../event/airship-scene-sequence.md#enumerated-layout-manager-states)
`+0x1B0` is the separate signal that `0x00626A80` reads.

## Mode 5

STATIC. The [setter](layout-block-residency.md#mode-choice) `0x00629760` is
reached from `0x00815F00`, which is slot 2 of `RaptureBgSetupClip`, and from
`0x00817180`, which is slot 1 of `RaptureBgFocusClip`. The wrappers
`0x00613AA0` and `0x00613AD0` also call into the camera routines, and no
direct reference to either was found, nor to the camera routine `0x00612D00`.
Construction and scene reset leave `+0x1E8` clear, so an ordinary region
request does not produce mode 5. The flag passed to the setter comes from the
calling clip. INFERRED. Zone entry reaches none of these three unreferenced
routines.

In mode 5 the [dispatch](layout-block-streaming.md#per-frame-entry) runs
load-all only for type `0x1000`. Field, town and dungeon managers take
`0x0064FE90`. The setter clears the area record at `+0x170`, and with a null
record `0x0064FE90` skips the primary point (`0x0064FF2E..0x0064FF30`). It
requests only the extra focus points of scene vector `+0x128` through
`0x0064E550` and releases the other blocks. Air and line managers keep the
radius query.

### Radius changes by the same routines

STATIC. The same camera routines call `0x00629650(name, radius)`, which writes
the named manager's radius `+0xF8` when `+0xF4` is set. The value is held to
8.0 through 1024.0, or through 10000.0 for type `0x1000`. `0x00626B60` calls
`0x00642EB0` on each manager of the vector at `+0x138`, which recomputes the
radius from the settings node and scene `+0x338`. Scale setter `0x006297F0`
and scene reset `0x0062B660` both reach it, so a scale change applies to built
managers and not only at [manager build](layout-block-residency.md#radius-scale).
The recompute replaces a radius written by `0x00629650`.

## Scene bytes

STATIC.

| Byte or dword | Set | Cleared |
| --- | --- | --- |
| `+0x1F0` | Third argument of `0x0062D1C0` through `0x006274A0`. The constant 2 at `0x0062425E`, `0x006242CB` and `0x00626EC7` (owner construction, unless it holds 3) | Reset `0x0062B660` copies the saved mode `+0x1F4` back |
| `+0x1F9` | Owner construction (`0x00626EFE`, `0x00626FFE`), direct region request (`0x0062D296`), scene arm `0x0062CE72` with the byte of record `0x2C`, setter `0x00626DD0` (no direct reference found) | `0x0062AC39` when `0x00626A80` is false, which also [sends byte 0](../event/airship-scene-sequence.md#map-loading-state-and-writers) as record `0x2C` |
| `+0x1FB` | Release-all `0x006294E7`, radius override `0x00629701`, mode 5 setter `0x006297DA`, reset from mode 5 `0x0062B6AA` | `0x0062AC66`, `0x0062AC80` once nothing is pending |

INFERRED from those writers, `+0x1F9` marks a layout load in progress,
including one that L asked for with record `0x2C`, and `+0x1FB` a residency
change in progress. No client name for either byte was read.

STATIC. The ordinary SetMap arrival posts queued operation 7, which is mode 2
(`0x0059E409..0x0059E424`), unless L byte `+0xBD` is set. Mode 3 comes from the
[background setup clip](cut-background-setup-inputs.md#second-request-argument-consumer),
directly or queued. So `+0x1F0` equal to 3 means such a setup holds the scene,
and it selects mode 6 when `+0x1E9` is also clear.

## Low layout selection

STATIC. The [area resolution](layout-block-streaming.md#area-resolution)
resolves the low pair apart from the field pair. `0x00645FD0` with flag 1
runs the area search over type `0x1000` managers only and fills scene
`+0x16C` (manager) and `+0x174` (folder record). Without a layout owner, the
single low manager at `+0x184` supplies them.

In modes 3, 4 and 6 a low manager runs `0x006505D0`. Modes 1 and 2 run it
too when the record at `+0x174` has name pairs, and run `0x0064FE90`
otherwise.

| Record | Effect |
| --- | --- |
| Has name pairs | Mark all blocks. For each pair whose layout name is empty or equals this manager's name, call `0x0064E220`. Add the extra focus points. Release what stays marked |
| Null or no pairs, `+0x1F0` not 3 | Load-all `0x0064C330` |
| Null or no pairs, `+0x1F0` equal to 3 | Radius query `0x00650020` |

The paired arm repeats only when the changed flag is set, the record pointer
differs from the one cached at manager `+0x1F0`, or an extra focus point moved
(`0x0064E3E0`). It does not use the position
[snapshot](layout-block-residency.md#re-evaluation-snapshot), so movement
inside one folder does not rerun it. A named group of a low manager is
[requested whole](layout-block-residency.md#name-pairs-and-the-dispatch),
without a radius test.

## Self element

The [seam join](../net/seam-layout-staging.md#seam-join) needs slot 2 of the
self implementation to be true at the repeated `0x00CA`.

STATIC. `0x00CA` reuses the held element and
[does not replace its holder](../actor/peer-player-job-initialization.md#record-ownership-and-holder-state).
The script-side routes that change the implementation are these.

| Route | Callers |
| --- | --- |
| `0x0075BE30` to `0x004D87C0` to `0x00574970` with a control | `0x006E1A96`, `0x006E1DA4`, `0x006E36F7`, `0x006E39C7` |
| `0x0075BE80`, the same with a null control, which keeps a NullActorImpl and replaces any other implementation through its slot `+0x10` | `0x006E1A89` (key `0xC0000005`), `0x006F6D1B` (key `0xC0000007`), `0x006FCB57` |
| `0x0075BEA0` to `0x004D87E0` to `0x00574AB0` | `0x006F6A5E` |

Native code also calls `0x004D87C0` at `0x00774BD5` for key `0xC0000024`.

INFERRED. The login binding leaves a LuaActorImpl on the self element, the
element survives the
[seam trim](../actor/current-area-master-list.md#elements-deleted-before-the-trim),
and no route above is shown to target the self key at a map change. The gate
then closes and drops the following self `0x00CE`. No memory read or trace
confirms the implementation at that moment.

## Region and byte

STATIC. The only nonzero store to L `+0x94` found in
`0x0059C000..0x0059FFFF` is in consumer `0x0059E3C0` (`0x0059E443`). Its
direct callers are below. BootupManager is the RTTI class
`Application::Main::Menu::Bootup::BootupManager`. Its slot 2 in table
`0x00FD25E0`, `0x006B0220`, serves the subobject at `+0x34`.

| Caller | Region | Context |
| --- | --- | --- |
| `0x0059E6F7` | staged `+0xAC` | Arrival stage 6, type 1 or zoning flag 1 |
| `0x006A7970` | `0x65` | `PhaseOptimizeTest` slot 2 |
| `0x006B0A34` | `0xCE` | BootupManager `0x006B0220` |

`0x0059D0D0`, which zeroes `+0x94` and `+0xBC`, is called from `0x006B24D2` in
the same routine and from `0x006AF403` in `0x006AF200`, which that routine
calls on the same object (`0x006B0962..0x006B0965`). Both sites run only when
the object's byte `+0x68` is set (`0x006AF3FB`, `0x006B24CA`), and `0x006B0220`
sets it at `0x006B0A9B` after its consumer call. INFERRED. The class names
place the last two consumer calls and both resets outside field play.

INFERRED. L `+0x94` equals the incoming region at a seam only if an arrival of
type 1 or with the zoning flag consumed that region since the last reset. A
login whose arrival is neither leaves `+0x94` at 0, and every later SetMap
then stages. `+0xBC` is clear only if a
[clear](../net/seam-layout-staging.md#static-who-clears-0xbc) ran after the
last [`0x00E2` that sets it](../net/seam-layout-staging.md#static-who-sets-0xbc),
which can belong to another actor.

## Unconsumed stage

STATIC. The stage branch `0x0059CF4F..0x0059CF6C` stores `+0xAC`, `+0xB9` and
`+0xBA` and posts no local record. Direct stores of zero to `+0xBA` in
`0x0059C000..0x0059FFFF` are in the consumer (`0x0059E49C`), resets
`0x0059C8F0` and `0x0059D0D0`, and the constructor. Its one reader,
`0x0059C960`, has one caller, arrival stage 6. Stage 15 clears `+0xBC` and
not `+0xBA`.

So with no admitted arrival the stage does not expire. A later nonzero staged
SetMap overwrites `+0xAC`. A later SetMap that takes the early return leaves
it, and the next consuming arrival then requests the older staged region.

The loading byte `+0xB9` also stays 1. The three direct calls of its setter
`0x0059CEB0` (`0x00563DC2`, `0x0058A45A`, `0x0058AA07`) pass 1. Zero arrives
from reset `0x0059C8F0` or from a record `0x2C` reply, which the scene sends
only after its own `+0x1F9` was set. A later arrival that reaches stage 8
posts byte 1 and so starts that round trip.

## Camera and streaming

STATIC. Neither outcome of the `0x0005` arm, staged or early return, itself
posts a region operation, record `0x14` or record `0x2C`. Without an arrival
the scene therefore keeps its layout owner. While `+0x1F9` and `+0x1FB` are
clear, streaming continues from the focus position, with one queued creation
and one deferred release per manager update.

INFERRED. With the self element kept and its `0x00CE` dropped, the focus does
not jump and no arrival stage runs, so a seam is ordinary walking for layout
residency.

INFERRED, on the same assumptions. None of the traced
[camera seat triggers](../actor/camera-input-chain.md#reset-and-seats) fires at
a seam.

- The kept self element leaves the followed actor object in place.
- The dropped `0x00CE` posts no record `0x27 {3,type}`, so the reset does not
  run.
- The actor walks on, so the key 0
  [position jump](../actor/camera-held-keys-and-lock-aim.md#position-jump) test
  stays below 10.0.

The camera key, direction, height or pitch, distance, smoothing state and
target therefore continue as in ordinary walking. The layout stays, so the same
geometry answers the camera queries. In the direct callers of the view actor
command sender `0x004D7660`, no path from SetMap or `0x00CA` to container
`+0xD0` was found. If the self join fails, a type 1 arrival
[seats an unlocked camera](../actor/zone-arrival-and-loading-release.md#camera)
behind the heading.

## Open

- The runtime values of L `+0x94` and `+0xBC` and the self implementation at a
  seam. A memory read or trace at a crossing settles them.
- Which arrival type the login sequence uses on a given server stream.
- Live camera state at a crossing, which was not observed.
- The callers of `0x00613AA0` and `0x00613AD0`, and the record values that
  make a cut clip pass a nonzero mode 5 flag. A scan of the file found no
  relative call, relative jump or stored dword that targets `0x00613AA0`,
  `0x00613AD0` or `0x00612D00`, so only computed targets remain.
