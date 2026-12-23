# Door and lift state for a client that zones in late

A `0x00D9` record starts a scheduler. No route read here stores that run for a
client that arrives later. What such a client shows is expected to come from
the authored layout, from what the actor script does at initialization and
from any synchronized work the script reads (INFERRED).

## Input and method

STATIC. Retail `ffxivgame.exe`, image base VA `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
read with Capstone. Script statements come from the tracked
`xivl-client-scripts` contracts and call-site metadata named below. No client
was run.

## 0x00D9 starts at offset zero

The `0x00D9` arm pushes a constant 0 at `0x0058D307` as the second argument
of `0x00585320`. That value passes through `0x00794690` to `0x0059D590` on
the alphanumeric branch. Payload bytes 4 through 7 are not read. A server
cannot use `0x00D9` to place a late client part way through a scheduler or at
its end. On the admitted immediate route a repeated record resets the
matching group TimeLines and starts at phase zero, while a request that
stays pending can gain elapsed time
([repeated manual requests](transmission-tower-rendering.md#repeated-manual-requests)).
The record and its readiness handling are in
[map object binding](../net/map-object-binding-requests.md).

The script native `_runBgSchedulerFromMidstream` does carry an offset. Its
handler `0x006F3BA0` multiplies the float argument by 1000.0 and truncates it
([native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/fade-actor-group-native-contract.md#background-scheduler)).

## What the door classes do at initialization

The rows are owned by the
[map object door contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/map-object-door-client-contract.md).

| Script class | Scheduler at initialization or first update | Source of the state |
|---|---|---|
| `DoorStandard` | Actor class 5900003 runs `open` from offset 5, class 5900004 runs `clos` from offset 5 | Actor class |
| `DoorStandard` class 5900001 | None. It installs the `in` and `out` reaction boxes | Later local reactions |
| `DoorServer` | With the seventh initializer tail value `true`, class 5900015 runs `open` and other classes run `hide`, from offset 5. Otherwise none | Actor initializer |
| `BeaconFortGateGimmick` | On the first `status` value other than its initial 0, the show or hide name from offset 5 | Synchronized `status` work |

`xivl-client-scripts:lua/napi_index.json` also lists
`_runBgSchedulerFromMidstream` calls in `GimmickGate`,
`GimmickMapObjBaseClass`, `MagicSquareGimmick`, `MapObjOnewayDoor`,
`MapObjShipPort` and `MapObjShipRouteLand`. The two ship classes read server
time
([ferry scripts](ferry-door-schedulers.md)). The bodies of the first four
were not read for this page.

The offset is 5000 after the native multiplication. `0x0059D590` divides it
by 1000.0 and multiplies by 300000.0 (cells `0x00F91C48` and `0x00F67020`)
before it builds the scene record. The scene clock runs at 300000 units per
second
([shutter clock](transmission-tower-shutter-clock.md#scene-producer-and-ordinary-update)).

INFERRED: the argument is in seconds, and the offset of 5 is meant to show the
finished pose of a short door timeline. The timeline spans and the clamp past
the end are not established.

## Lifts

The `ElevatorStandard` call sites in
`xivl-client-scripts:lua/scripts/chara/npc/object/elevatorstandard.calls.json`
contain no background scheduler native. They contain `_fadeOut`,
`_waitForFading`, `_delete` and `_fadeInAfterWarp`. The call-site file of the
required `NpcBaseClass` lists none either. No lift scheduler state is
established for a late client to recover. `ObjectEventDoor` and
`ObjectInnDoor` likewise list no scheduler native in their call-site files.

## Not established

- Whether a layout instance keeps its scheduler result while its layout stays
  loaded across a zone change or an actor respawn.
- The pose a freshly loaded door layout shows before any scheduler. It is
  authored per layout and was not decoded here.
- What retail servers sent to a client that arrived after a door moved.
