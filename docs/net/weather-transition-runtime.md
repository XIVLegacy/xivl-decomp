# Weather transition runtime

This note documents the packet-driven weather transition state in the pinned
FFXIV 1.23b executable. The image has base `0x00400000` and SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.

## Packet fields and publication

The opcode tables at `0x004dc71a..0x004dc749` route game opcode `0x000d` to
the weather packet path at `0x004dcbf7`. Its case at
`0x0059cf79..0x0059cfb8` reads:

- weather ID as an unsigned 16-bit integer at packet `+0x10`;
- transition duration as an unsigned byte at packet `+0x12`.

The byte is zero-extended and staged at receiver `+0xb4`. Values 0 through
255 are therefore valid; 180 is not a signed-byte overflow. A wider server
value is truncated on the wire: 256 is observed as 0 and 300 as 44.

At `0x0059ec7d..0x0059ec9f`, the client converts the staged duration to a
whole-seconds counter with a zero fractional part. `0x0059e4d0` publishes the
duration before publishing the weather ID. The duration travels through world
message 114 (`0x0059e1f0` sender and `0x0062d004` receiver).

The [retained region and weather path](seam-layout-staging.md#static-retained-region-and-weather-publication)
records the pending-byte and current-region guards, zero-ID preservation,
region-request weather promotion, reset retention and the direct Lua setter's
different admission. It separates the HUD's retained inputs from scene and
timer scheduling.

## Lua weather-ID setter

The Lua `_setWeather` path also supplies a weather ID, rather than a u32
resource key or a list of effect/lighting components. Registration helper
`0x00733750` associates string `_setWeather` at `0x00FD6AD4` with thunk
`0x0071E410`. The thunk dispatches through receiver slot 81 (`+0x144`).
The RTTI-named `Application::Lua::Script::Client::Control::PlayerBase`
table has a no-op target at cell `0x00FD5F48`; the corresponding `MyPlayer`
cell `0x00FD79A0` targets `0x006E6070`.

That MyPlayer method obtains argument 0 through `0x005819A0`, reads its
low word at `0x006E60AC`, obtains argument 1 and reads its low byte at
`0x006E60DD`, then calls `0x0075C910` at `0x006E60F8`. The adapter
sign-extends that word and byte at `0x0075C91C` and `0x0075C917`, and
tails to `0x0059E700`. The latter constructs the duration counter and
calls `0x0059E4D0` at `0x0059E71D`. The existing publication path sends
scene selector `0x0C`, which reaches region-based weather-ID selection.
The Lua adapter's signed extensions differ from the packet receiver's
unsigned extensions. Seasonal IDs 8027 and 8032 fit the positive word range.

Passing resource key `0x29B00020` through this Lua argument therefore
supplies ID 32 after truncation, not that resource key. Scene selector
`0x0D`, whose separate native consumer accepts a resource key, is not
selected by this bridge.

The recovered `director/weatherdirector.lua:58-69,92-103` calls this API
with its synchronized `weatherId` and durations 1 or 15.
`director/weather/weatherdirectorbaseclass.lua:64-77` also supplies its
`weatherId` and duration 15. These are decoded retail Lua observations,
not proof of a server activation. Source: `xivl-client-scripts`,
`manifests/private_lua_corpus.json`, archive SHA-256
`0e8f902f7a2f592fc1220d41b89a3f35ec395cfb261806d4bd590a530099ae31`;
decoded member SHA-256 respectively
`c270c0632b5399a70298bad9e063caecc95a825300e813c4a2525ed71c1f8e22`
and `842bd1c6271152772edbbcec13c8a18b8230f7b0d76b865ee0011df62022f62e`.
The corpus's producing pipeline used `decode_lpb.py`, `lpb_pipeline.py`,
unluac and `lua_corpus.py publish`; `xivl-client-scripts:lua/README.md`
owns that extraction and canonicalization contract.

The native observations used retained Ghidra listings, original-PE table
reads with pefile `2024.8.26`, and independent Capstone `5.0.7` x86-32
decoding. All listed instruction bytes and virtual targets matched the
pinned executable. No client or Lua method was executed.

## Elapsed and target counters

The duration receiver at `0x007e0370` stores the new target counter at
`WeatherManager+0x148`. It clamps the elapsed counter at `+0x138` down to the
new target when elapsed is greater, but it does not reset elapsed to zero.

`0x007e2330` computes the weather fraction as:

```text
(elapsedWhole * 30 + elapsedFraction)
-------------------------------------
(targetWhole * 30 + targetFraction)
```

The result is clamped to `[0, 1]`; a zero whole-second target completes
immediately. `0x007e91d0` and `0x007ea090` convert engine delta time to the
30-frame counter and accumulate elapsed time. `0x00a20380` supplies the
300,000-tick native timebase.

## Resource queue behavior

The weather resource queue contains 12-byte entries. `0x007e87f0` searches
the complete queue by resource ID. If the requested resource is already
present, it returns without inserting or reordering an entry. Appending a new
queue resource through `0x007e80f0` resets the elapsed counter at `0x007e81fa`.
`0x007e78d0` blends the oldest and newest DrawEnv resources and retires the
oldest after the weather fraction reaches 1.

This ordering means a duplicate weather packet can change the duration of an
active same-resource blend without restarting its elapsed clock. For example,
30 seconds elapsed against a 180-second target becomes complete if a duplicate
sets the target to 20 seconds. Conversely, 10 seconds elapsed against a
20-second target moves from 0.5 to about 0.056 if the target becomes 180.
These values are deterministic applications of the native formula, not a
claim about a particular captured crossing.

### Which entry a full queue erases

STATIC. `0x007E80F0` erases one record before an append only when the queue
holds two (`0x007E8156..0x007E81AD`). The choice reads WeatherManager
`+0x68` (`0x007E8192`):

| WeatherManager `+0x68` | Record erased | Queue after the append |
|---|---|---|
| Equals the object of record 0 (record `+8`) | Record 1, the newer one | Record 0, then the new record |
| Any other value, including zero | Record 0, the older one | Record 1, then the new record |

The erase goes through `0x007E7770`, the same
[retirement helper](#queue-retirement-and-weather-cleanup) as a finished
blend. The append then zeroes the elapsed counter (`0x007E81FA`). The new pair
therefore starts at fraction zero unless the target duration is zero.

The duplicate search in `0x007E87F0` runs first and compares record `+0`, the
resource key, over the whole queue. The ID setter `0x00624180` stores the
normalized ID from `0x0079B190` at actor `+0x19C` before the manager call. With
actor `+0x17C` nonnull it calls `0x007E8DB0`. With `+0x17C` zero it calls
`0x007E8DF0`, which first empties a nonempty queue through `0x007E82E0(1)`
(`0x007E8E1A..0x007E8E1E`). The request then appends to an empty queue.

INFERRED for the `0x007E8DB0` path: with A and B queued, a request for A inserts
nothing, so B stays the newest record. The actor's current ID can then name A
while the queue still blends toward B. No live client was observed in this
state.

### Meaning of WeatherManager `+0x68`

INFERRED: `+0x68` holds a queued weather object that still has to serve as the
source for a rebuild of the manager's name-keyed trees, and is zero once that
rebuild ran. The reading rests on these STATIC writers and readers:

| Writer | Value and condition |
|---|---|
| Constructor, `0x007E8BA2` | Zero |
| Append, `0x007E8231` | The new object, when the queue holds exactly one record after the append |
| `0x007E9484`, in `0x007E9400` | The first record's object, when the queue is nonempty after the mode-one object at `+0x7C` was released |
| `0x007E91B8`, in `0x007E9160` | Zero, after the `0x007E9160` sequence in the readers table |
| `0x007E9324`, in update `0x007E91D0` | Zero, after the update sequence in the readers table |
| Retirement, `0x007E7820` in `0x007E7770` | Zero, when the last record was removed and the caller's flag is nonzero |

| Reader | Use |
|---|---|
| `0x007E8192` | The erase choice above |
| `0x007E9163..0x007E91B3`, in `0x007E9160` | Requires a nonnull pointer and a true virtual `+0x48` result, then calls `0x007E90F0`, `0x007E8910` and `0x007E0D20` |
| `0x007E9290..0x007E931D`, in update `0x007E91D0` | Same two tests, then calls `0x007E90F0`, `0x007E8910` and `0x00623C60`. When manager `+0x158` is 1..3 it calls `0x00627A30` and `0x00627CA0`; when it is zero, `0x00627AF0` and `0x00627D60`. It then sets manager byte `+0x1A6` to 1. It does not call `0x007E0D20` |
| `0x007E90F3..0x007E9146` | `0x007E90F0` takes five name sources from the object and passes them to the builders of the manager trees |
| `0x007E0BF6`, in `0x007E0BC0` | A nonzero value stops the elapsed counter from advancing |

`0x007E0BC0` advances elapsed only when the queue holds exactly two records,
`+0x68` is zero and byte `+0x3B0` of the newer record's object is nonzero
(`0x007E0BD1..0x007E0C57`).

Two consequences follow for requests that keep the queue, which excludes the
`0x007E8DF0` path, and whose resource key is not already queued. A third weather
that arrives while record 0 is still
pending replaces the second one and keeps record 0. While `+0x68` is zero, a
third weather drops record 0, and the blend restarts from the former target.
INFERRED: a crossing interrupted then jumps from the partial mix to the former
target's state. No capture shows the visual result.

`0x007E7770` does not compare `+0x68` with the record it removes, so a removal
that leaves the queue nonempty keeps the old pointer. Whether normal play
reaches that with the pointer still set was not traced. The search for readers
and writers covered `0x007E0000..0x007EAFFF`. Access from code outside that
range was not searched.

Reproduce with LLVM or GNU objdump x86-32 listings of
`0x007E0BC0..0x007E0C60`, `0x007E7770..0x007E7830`,
`0x007E80F0..0x007E8235`, `0x007E90F0..0x007E9335` and
`0x007E9400..0x007E948D`.

## Limsa rain selection

The [three-city comparison](city-weather-selection.md) applies this guarded
path to selected retained Limsa, Gridania and Ul'dah region rows and payloads.

For supplied region key `101` (`sea_s0`) and weather ID `8007`, the checked
static path selects numeric resource key `0x29D90013`, the `wtr_rain` child.
The region key, actor state and retained objects are invocation inputs. This
does not identify an executed retail session or establish visible rain.

### Packet publication and scene dispatch

The nonzero packet ID is staged at element `+0xB0` by `0x0059CFAB`.
With the update's pending byte `+0xBB` set and `+0x94` nonzero,
`0x0059EC7D..0x0059EC9F` supplies that ID to `0x0059E4D0`.
After the duration publication, `0x0059E4FE` calls `0x004D7980` with
selector `0x0C`, a pointer to the unchanged dword ID and length 4.

The [element-to-scene transport](../actor/item-appearance-boundary.md#native-consumption-chain)
adds `0x15` to the selector, so the queued kind is `0x21`. Its actor key
comes from element `+0x88`. The event pump `0x004E9700` passes the copied
record through `0x0060C140` to `0x007C93C0`; the latter resolves the keyed
actor, subtracts `0x15`, and calls its primary slot 157 at `0x007C95F2`.
On MapLayoutActor table `0x00FBAE3C`, cell `0x00FBB0B0` selects
`0x0062CDA0`. This receiver binding is a condition of the following path.

For selector `0x0C`, byte cell `0x0062D0E8` is 1 and jump-table cell
`0x0062D07C` selects `0x0062CDDE`. That arm reads the supplied ID and
calls `0x0062C4D0`, which appends `(0x0C,8007)` to actor `+0x33C`.
When `0x0062AA70`'s table and region guards permit queue processing,
`0x0062AAF4..0x0062AB00` passes the stored operation/value pair to
`0x00629410`. Table cell `0x006294AC` selects `0x0062942A` for `0x0C`.
Actor state `+0x1F0 == 3` stores the ID at `+0x1A0` and returns.
Other states call `0x00624180(8007,0)` at `0x0062944A`.
Packet opcode `0x000D` is separate from scene selector `0x0D`, whose
branch accepts a resource key through `0x00624240`.

### Direct resource-key requests and retained state

The original MapLayoutActor table `0x00FBAE3C` has RTTI
`.?AVMapLayoutActor@Map@Actor@Scene@Application@@`; its slot-157 cell
`0x00FBB0B0` targets `0x0062CDA0`. That receiver accepts an operation,
payload pointer and payload length, with `RET 0x0C`. For operation `0x0D`,
byte cell `0x0062D0E9` selects the same `0x0062CDDE` arm as operation
`0x0C`: it dereferences the payload's first dword and queues the unchanged
operation/value pair through `0x0062C4D0` at `0x0062CDE8`.
The existing guarded operation pump then reaches `0x00629410`.
Table cell `0x006294B0` selects `0x00629453` for operation `0x0D`.

| Native locator | Direct-key observation |
| --- | --- |
| `0x00629453..0x00629489` | State `actor+0x1F0 == 3` reverse-resolves the requested key and stores only that ID at `+0x1A0`. Other states call `0x00624240(key)`. This state-3 branch does not retain the requested key at `+0x1A4`. |
| `0x00624243..0x0062429A` | Requires actor byte `+0x1B8`; stores the full key at `+0x1A4`, reverse-resolves it using preferred region `+0x190`, stores the result at `+0x19C`, and calls `0x007E87F0(key,0)`. |
| `0x0079B540`, `0x0079ADF0` | Tries the preferred region, then all roots. The child helper compares resource key `+0x60` and returns ID `+0x58` without a type filter. |
| `0x007E87F0`, `0x007E80F0` | An already-queued identical key can suppress insertion. New queue records retain the supplied key and separately recovered ID; they do not create a new seasonal ID. |
| `0x00624190..0x006241A1` | A later ordinary ID request equal to the current nonzero `+0x19C` exits before region lookup. It does not necessarily replace a directly selected alternate key. A different admitted ID follows normal region selection and stores its key at `+0x1A4`. |
| `0x006242F0` | When current ID `+0x19C`, weather key `+0x1A4` or sky key `+0x1A8` is nonzero, calls `0x007E94A0`, then zeros those fields and pending ID `+0x1A0`. If all three tested fields are zero, returns without clearing even a nonzero pending ID. The manager clear iterates weather removals through `0x007E82E0` before clearing its sky state. |

Helper `0x0062C710` also contains a concrete replay of a retained key:
when its input byte changes actor `+0x335`, state is not 3, region owner
`+0x17C` exists, and current ID or key is nonzero, it queues
`(0x0D, actor+0x1A4)` at `0x0062C74C..0x0062C74F`.
This does not establish an initial key source or a caller for that helper.
The state-3 ID-only branch and the explicit clear are separate boundaries
for any design that relies on retaining an alternate key.

A selector value alone does not authenticate a weather producer. For
example, `0x005624D0` sent selector `0x0D` with a float payload at
`0x005626E4`, but original table `0x00FA47A0`, slot 6, identified its
receiver as `.?AVCameraElement@System@Element@Main@Application@@`.
It did not supply a MapLayoutActor weather-key binding. No initial server
packet or recovered Lua producer of the MapLayoutActor direct-key operation
was established by this trace.

The native cutscene weather route did not provide that producer either:
`RaptureBgWeatherClip` update `0x00818150` called the ordinary ID helper
`0x00624180` at `0x008182FC`. Its full dword parameter did not become a
resource key through that call.

These table, field and branch observations used retained Ghidra 12.1.3
listings and original-PE checks with pefile `2024.8.26` and Capstone
`5.0.7`. They establish native entry points and state effects, not a live
hook, cross-region rendering compatibility or persistence after teardown.

### Pending weather ID through a region change

Let A be the MapLayoutActor on the retained table described above.
The native deferred ID path supplied a replay mechanism independent of the
map-object binding marker. State-3 selector `0x0C` dispatch stored its
ID at A+`0x1A0`. On SetMap's admitted transition path, `0x0062B660`
stored its next state into A+`0x1F0` at `0x0062B730` and called
`0x0062AEB0`. SetMap then captured a nonzero A+`0x1A0` in EDI at
`0x0062D322` before its release call could clear the field. The result
arm stored that retained ID at A+`0x18C` at `0x0062D3E4`, paired
with the pending region at A+`0x188` where the arm supplied one.

Within `0x0062AA70`, one admitted queued operation was dispatched to
`0x00629410` at `0x0062AB00`, before pending region/ID processing.
A nonnull existing owner admitted that operation only when
`0x00644E90` passed: it required every manager retained by that owner to have
complete+`0x140 >= 5`, accepting an empty list. A null owner also
reached the operation pump, so this was not a universal region-ready gate.

The later pending branches were concrete:

| Pending state | Native local order |
| --- | --- |
| A+`0x188 != 0` | `0x0062AB29` called `0x00626DF0(region,ID)`. Its call at `0x00626E1E` invoked `0x00624180(ID,region)` **before** constructing and storing the new owner at A+`0x17C`. After return, the callback cleared both pending fields. |
| A+`0x188 == 0`, A+`0x18C != 0` | `0x0062AB54` invoked `0x00624180(ID,0)`, then cleared A+`0x18C`. The ID helper used retained A+`0x190` as its region. |

Thus pending-region processing did not discard the ID before using it:
the constructor helper submitted it before owner allocation. Both branches
retained `0x00624180`'s weather-enable, region, normalization and same-ID
guards. They did not wait for every scene resource to finish rendering.

The same ID selected its weather key in two places. Original calls to
`0x0079B050` were at `0x006241F2`, followed by A+`0x1A4`'s
store, and at `0x007E8DD4` or `0x007E8E58`, followed by weather-owner
queue submission. The latter branches respectively handled an existing
region owner or its absence. A weather-specific extension that changed
the chosen key would have to keep all three resolutions consistent.

The ID setter exited before these resolutions when the incoming ID equaled
the current nonzero ID at `0x006241A1`, or when the normalized ID equaled
the current ID at `0x006241DD`. Therefore a new logical season mapped
to the same native ID would not necessarily change the key. The
[native seasonal profile](../resource/native-stock-seasonal-switch.md#reload-and-implementation-boundary)
owns its explicit mode-change policy and the remaining implementation limits.

Raw-key replay helper `0x0062C710` also had a concrete caller:
`0x00613FC4` invoked it on its selected map-control operation. The helper
required a changed mode byte, state other than 3, a nonnull owner and
`currentID != 0 || rawKey != 0`. A nonzero current ID could therefore
queue a zero raw key. This was not an unconditional resource-ready callback
or a replacement for the native pending-ID path.

### Region lookup and resource key

`0x00624180` requires actor byte `+0x1B8` and skips an already-current
nonzero ID. Its zero second argument selects actor `+0x190` as the region
key; zero there exits. With supplied value `101`, `0x0079B380` matches
RegionInfo `+0xB0`. `0x0079B190` then considers only children whose type
at `+0x5C` is zero. An exact child-key match at `+0x58` returns `8007`.
On a miss its fallback retains the first nonzero type-zero child key,
or zero if none is found.
The helper repeats the current-ID comparison after this normalization.

The [pinned RegionResourceData](../resource/region-weather-resource-rows.md)
has root `101`, token `sea_s0`, at file `0x40`. Its rain child at `0x130`
has these little-endian dwords:

| Raw field | Value | Constructed LayoutInfo field |
| --- | --- | --- |
| `+0x00` | `8007` | Child key `+0x58` |
| `+0x04` | `0` | Type `+0x5C` |
| `+0x08` | `0x29D90013` | Resource key `+0x60` |
| `+0x0C` | `2` | Stored dword `+0x64` |

Its name is `wtr_rain` at file `0x140`. Loader `0x0079D900` passes
these fields to child constructor `0x0079A280` at `0x0079DB30`.
`0x0079B050` selects the exact type-zero child key and returns its
`+0x60`, establishing `8007 -> 0x29D90013` within this root.

`0x00624180` stores normalized ID `8007` at actor `+0x19C` and the
resource key at `+0x1A4`. With actor `+0x17C` nonnull it calls
`0x007E8DB0(101,8007)`; otherwise it calls `0x007E8DF0(101,8007)`.
Both store region key `101` at the weather owner's `+0x64`, repeat the
root/type-zero-child lookup and call `0x007E87F0(0x29D90013,0)`.
The latter helper can also submit a separate type-one Sky resource through
the [mode-one path](#mode-one-id-and-wrapper-ordering).

### Queue handoff and file identity

If the resource key already occurs in the weather queue, `0x007E87F0`
returns before provider construction or insertion. Otherwise its inspected
LayoutWorld slot-4 call supplies the key, mode zero and the root-associated
value returned by `0x0079B6C0`. That last lookup returns RegionInfo
`+0xB8` for the first root containing the resource key; root `101` is
first here and its raw `+0x20` is zero. The constructed provider path
selects MapLayoutWeather. A nonnull returned `+4` interface is adjusted
to the complete object before `0x007E80F0` receives it with the key and
mode zero. Construction and the current provider bindings remain conditions.

The append branch prepares the key at record `+0`, the ID returned by
`0x0079B540` at `+4`, and the object at `+8`. With region key `101`,
the preferred-root resource-key lookup `0x0079ADF0` returns `8007` for
that middle field. `0x007E81DC` passes this 12-byte record to the queue
append helper; `0x007E81FA` clears elapsed time. This joins the selected
row to the existing resource-queue behavior, subject to its guards.

In the [numeric formatter mode](../resource/resource-path-producer.md#formatting-contract),
key `0x29D90013` names `data/29/D9/00/13.DAT`. The preserved file is
113,024 bytes, SHA-256
`11b2735ee161d302ad212a27041c84060a5b4f61da438c15c9f4bec982d83012`.
File presence and this static selection do not establish an actual open,
load completion, active provider state or rendered result.

The selected DAT's typed DrawEnv definitions, rain-instance reference and
conditional native consumers are documented in
[Limsa rain DrawEnv and VFX inputs](../resource/limsa-rain-presentation.md).

The instruction and table checks used retained Ghidra listings, pefile
`2024.8.26` and Capstone `5.0.7` in x86-32 mode against the executable
identified above. Python `struct` and `hashlib` reproduced the root/child
grouping and exact DAT fields. Reproduction needs the supplied region key
and the stated actor/receiver conditions; the text token alone does not
identify a current region instance.

## Layout providers and environment receivers

Retained Ghidra listings and original PE bytes were checked with pefile
`2024.8.26` and Capstone `5.0.7` in x86-32 mode. The addresses below are
VAs in the executable identified above.

Let O be the weather object constructed by `0x007E8AE0`, with its supplied
parent retained at O+`0x48`. On the inspected RaptureActorContainer
construction path, the container's retained world pointer reaches that
parent's `+0x114`. Helper `0x00623C70` queries the world's slot 8, then
the returned controller's slot 1 and the returned layout-system interface's
slot 3. The concrete RaptureWorld slot 8, `0x00410780`, reads the pointer
stored at world `+0x18`. The controller route through
`0x00A5E8D0/0x00A886E0` returns the layout-system `+4` interface, whose
slot 3, `0x00A88820`, reads the layout-world interface pointer stored at
`0x0136578C`. `0x00623C70` subtracts four from its nonnull result to
obtain the complete RaptureLayoutWorld object.

That object's primary table `0x00FBFB50` has slot 4 `0x00648570` and
slot 3 `0x00648600`, used by `0x007E87F0/0x007E88B0` respectively.
Their factory path reaches `0x006520B0`: its mode-zero branch constructs
MapLayoutWeather through `0x0083C970`; mode one constructs
MapLayoutWeatherSky through `0x0083C390`. The helpers recover the complete
object from the returned `+4` interface before passing it to
`0x007E80F0`. These are conditional construction paths. The finite direct
relative-transfer and literal-pointer searches found no incoming reference
to `0x007E88B0`; that result does not exclude other indirect forms.

The resulting pointer has two destinations and a shared name-source path:

| Native path | Pointer and use |
| --- | --- |
| `0x007E80F0`, argument 3 equals 1 | Stores its object argument at O+`0x7C` for replacement lookup. |
| `0x007E80F0`, other mode branch | Appends a 12-byte O+`0x6C` queue record with the object at record `+8`. |
| `0x007E78D0 -> 0x007E6690` | The blend branch passes the last/newest record's `+8` as argument 1 and the first/oldest record's `+8` as argument 2. On the continuing branch, `0x0083A750` supplies the `+0x3DC` trees for the pair after readiness checks and substitution. |
| `0x007E90F0 -> 0x007E7D90` | Uses the O+`0x68` object's `+0x3DC` tree as the name source and O+`0x7C` as the replacement object. |
| `0x007E9400` fallback | Clears O+`0x7C`. Its nonempty-queue branch recovers O+`0x68` from the first record's `+8` and enters `0x007E9160`, whose name rebuild requires nonnull O+`0x68` and a true slot-18 result. |

The mode-one branch returns before queue insertion and elapsed-counter
reset. On the blend branch, `0x007E78D0` retires the oldest record before
selecting the next pair when the fraction reaches one with multiple entries.
`0x007E6690` tests the resources' primary slot-18 results. An initially
false result for argument 2, the oldest resource, exits without tree work.
A false result for argument 1 enters a fallback that uses the oldest resource
for both inputs, sets the fraction to zero and queries readiness again.
These are resource guards and local update order, rather than selected
actor/model readiness.

### Queue retirement and Weather cleanup

STATIC, from LLVM objdump 21.0.0 x86-32 decoding and section reads of
the identified executable. With more than one queue entry,
`0x007E7967..0x007E797D` admits removal only when the supplied
binary32 fraction is ordered equal to 1. `0x007E798B` calls
`0x007E7770` for the oldest record. Clear `0x007E82E0` calls the
same helper at `0x007E831D` for each remaining record.

Let W be the complete Weather pointer at that record's `+8`.
`0x007E7796..0x007E77BF` forms W+4 for a nonnull W, obtains the
current layout world L through `0x00623C70`, and calls virtual
`+0x30` on L+4 with that Weather interface. The
[provider chain](#layout-providers-and-environment-receivers) supplies
the complete L, not its primary table as this call's receiver.
L's `+4` table is `0x00FBFAC4`, whose locator at `0x01157D7C`
records offset 4. Cell `0x00FBFAF4` selects `0x00644DA0`.

That method returns false when interface byte `+0x3C` bit 1 is set,
or when the supplied pointer is absent from interface `+0x20`'s
array over the low 24-bit count at `+0x24`. A matching pointer is
removed by decrementing that count and copying the tail pointer
into its slot at `0x00644DE7..0x00644E01`. The method then calls
`0x00A92690` at `0x00644E08` with the same Weather interface.
That helper offers it to current listener virtual `+0x14` entries.
After those callbacks, `0x00644E14` invokes Weather interface
virtual `+0x3C`. The constructed Weather table `0x0103CEC4`
has cell `0x0103CF00 -> 0x0064BE90`, which subtracts four from
ECX and jumps to complete-object cleanup `0x0064A280`.
The manager subsequently offers the same interface to global factory
`0x01365788` virtual `+0x48` at `0x00644E22`.

The queue helper does not test the manager's return value. After the
call it erases the selected 12-byte record through `0x0052D780`
at `0x007E77DD` and subtracts 12 from O+`0x74` at
`0x007E77E2`. Queue removal therefore does not acknowledge that
the membership guard admitted Weather cleanup.

The complete cleanup returns immediately when W+`0xD8` bit 4 is
already set. Otherwise `0x0064A2CC` reaches `0x006448D0`, which
sets that bit and calls the block-manager interface retained at
W+`0x24` through virtual `+0x1C` at `0x0064490C`.
For the [constructed block manager](../resource/layout-block-activation.md#concrete-manager-and-block-interfaces),
table cell `0x00FBFC78` selects `0x0064DD20 -> 0x0064BC50`.
This body requires its full object's byte `+0x3C` clear, sets it
during the walk, and removes current block membership and lookup
entries. It supplies each retained block's `+4` interface to the
current global factory's virtual `+0x38` at `0x0064BE6D`.
This is an owned-block release request on the selected W, conditional
on those current receivers and guards.

The same ordinary Weather cleanup separately calls `0x0062ACA0`
at `0x0064A332` to remove W from its registered manager vector.
[Manager removal](../event/airship-scene-sequence.md#enumerated-layout-manager-states)
and [owner destruction](../resource/seasonal-decoration-update-order.md#owner-release-and-map-object-destruction)
have their own membership and lifetime boundaries.
The [selected rain block release](../resource/limsa-rain-presentation.md#owned-block-release-and-selected-effect-stop)
follows the factory request to a conditional group stop. Its ordinary
draw refusal depends on actual delivery to the retained group. Current
W/L identity, listener callbacks and factory tables remain conditions.
A numeric resource key alone cannot substitute for the retained W pointer.

Reproduce with original PE windows `0x007E78D0..0x007E7990`,
`0x007E82E0..0x007E8328`, `0x007E7770..0x007E77E2`,
`0x00623C70..0x00623C99`, `0x00644DA0..0x00644E28`,
`0x00A92690..0x00A926CB`, `0x0064BE90..0x0064BE97`,
`0x0064A280..0x0064A3A1`, `0x006448D0..0x0064491B`
and `0x0064BC50..0x0064BE83`. Resolve the three interface cells
and the layout-world locator through the PE section table.

### Mode-one ID and wrapper ordering

The retained mode-one callers supply different ID inputs.
`0x007E8DF0` saves its supplied region key at O+`0x64` and resolves it
through the parent's `+0x154` manager using `0x0079B380`. That lookup
matches an entry's `+0xB0`. `0x0079B220` then returns the first child
`+0x60` whose child `+0x5C` equals 1. A nonzero result reaches
`0x007E87F0` with mode one at `0x007E8E7B`.
The other caller, `0x006242B0`, requires actor `+0x1B8`, saves its
supplied argument at actor `+0x1A8`, and forwards it with mode one at
`0x006242E8`. These paths do not supply a fixed selected-layout ID.

For the retained root 206, `0x0079B220` returns zero: its only child
has type `0x3000`. `0x007E8DF0` therefore skips the mode-one call on
that table result. The selected layout's concrete key/name and ordinary
manager branch are in
[Selected floor key and name](../resource/map-layout-selector.md#selected-floor-key-and-name).

The alternate `0x006242B0` input remains separate. Its inspected direct
caller is `0x00629492` in dispatcher `0x00629410`'s operation `0x0E`
branch, which forwards the dispatcher's second argument. At `0x0062AB00`,
the queued-command path supplies the pair stored at entry `+0/+4` as
operation and value. The pair's value is not derived from the first
type-1 child by these bodies.

One checked producer is message handler `0x0062CDA0`: operation `0x0E`
reaches `0x0062CDDE`, reads the dword pointed to by its second argument
at `0x0062CDE2`, and passes the original operation and that value to
`0x0062C4D0`. That method appends the pair to actor `+0x33C`.
The upstream producer of the message's pointed-to dword remains unjoined.

On the constructed Sky path, setup `0x00642F20` saves that ID at
complete object `+0x158`, mode at `+0x150`, and state 1 at `+0x140`.
Its registration through `0x0062C550` precedes the provider's return
and `0x007E80F0`'s O+`0x7C` store in the inspected direct flow.
The actor's update `0x0062B220`, under its `+0x1B8` guard, calls the
owner at actor `+0x158` through `0x007E91D0`. That body dispatches the
complete pointer at O+`0x7C` through primary slot 6, Sky `0x0083B500`,
which calls the state dispatcher `0x00648950`.

This connects the stored replacement object to the
[request, completion and loaded-wrapper path](../resource/map-layout-request-boundary.md#registered-states-and-typed-view).
O+`0x7C` retention does not establish file completion, an accepted wrapper
or readiness. The actual ID/name, acquired typed node and active source/Sky
records remain inputs; the retained selected DAT alone does not identify
this request.

The concrete MapLayoutWeatherSky `+4` table `0x0103CC3C` has slot 24
`0x00A8AC40`. It forwards name lookup to its manager's slot 16,
`0x00A898B0`, through interface `+0x1C`, complete object `+0x20`.
The complete finder hashes the supplied name, compares candidates' slot-2
names and returns the first matching candidate pointer unchanged at
`0x00A89995`. This finder does not test kind `0x0D`.
With nonnull O+`0x7C`, `0x007E7DFE` calls this `+4` interface slot 24.
The subsequent guarded minus-four/plus-four adjustments preserve a
successful interface result.
`0x007E7E29` saves it in the working tree's node `+0x64`.

Name admission is separate from the kind map. Sky interface slot 12,
`0x0064F430`, reaches `0x00A8B350` after resource type-chain checks and
a zero result from resource-interface slot 23 on the record.
That helper resolves a matching creator and its kind, then calls manager
slot 1 to construct an object. This creation path, `0x00640270`, requires
the kind policy `0x00624D10` to accept the kind before construction.
Its decision depends on singleton `0x0133DEF4`, kind-collection and
resource/actor state inputs. A successfully created object receives the
record through slot 7 before forwarding the record/object pair through
resource-interface slot 17, `0x00A8ABE0`, to manager slot 8,
`0x00A8A190`. The latter inserts the hash and supplied pointer into the
name buckets consumed by `0x00A898B0`. The eligible record, matched creator,
kind-policy result, admitted pointer and matching name remain inputs.
The name registration and lookup bodies do not establish a universal
kind-0D or RTTI whitelist.

### Record and lookup-name inputs

Python `struct` and `hashlib` inspection of the
[selected layout](../resource/floor-import-contract.md#selected-inputs-and-method)
checked these definition records. Offsets in this table are file offsets;
their stored pointers are relative to the LYB payload at file `0x190`.

| Record | Definition / descriptor | Class ID | Object name / stored hash |
| --- | --- | --- | --- |
| Selected floor BGChip | `0x1E60 / 0x16DC` | `0x0B0B` | `c0_00_plt00_h / 0x0428` |
| ScreenEnv | `0x219C / 0x1790` | `0x0F87` | `scev_0000 / 0x02D0` |

Both descriptor chains include `BaseObjects/BaseObject`. Each record's
stored hash equals the signed-byte sum of its name. These are distinct
object names. The BGChip's
[primary resource key](../resource/bgchip-model-binding.md#creator-and-attached-key)
at record `+0x20` is a separate input from the object name at `+8`.
These retained definitions do not identify the resource currently loaded
by Sky or the name supplied by an active source tree.

The constructed factory's initial registry resolves these class IDs
uniquely. `0x00A90FD0` supplies default registrations; `0x00643800`
removes and replaces the application categories. Registration
`0x00A90F50` keys creators by slot 5's kind. Every surviving creator's
complete slot-6 ID comparison was checked against the original PE.
No other initial matcher accepts either selected class ID.

| Class ID | Registered creator and kind | Created interface |
| --- | --- | --- |
| `0x0F87` | Table `0x0103C498`, matcher `0x00AA6760`, kind `0x0D` | `0x008394F0 -> 0x008D49F0` returns complete object `+4`, with table `0x01061BAC`. |
| `0x0B0B` | Table `0x0103C2B4`, matcher `0x00AA5180`, kind 1 | `0x00837FB0 -> 0x008D3E00` returns complete object `+4`, with table `0x0106126C`. |

This result requires successful construction/registration and unchanged
factory/core aliases, registry and ID cells. Creator matching by class ID
and the later creator lookup by kind are separate operations.
For both created interfaces, slot 7 attaches the record before name
registration. Slots 2/3 obtain its name from record `+8` and hash from
record `+0`. `0x00A8B350` registers that pointer before calling its later
slot-36 and slot-9 initialization methods. Registration alone does not
establish readiness.

`0x0083C110` requests kind `0x0D`, then obtains each admitted object's
slot-2 name for the `+0x3DC` tree keys. The ordinary kind-1 BGChip does
not enter that collection through these getters. If the checked ScreenEnv
record supplies a source key, its name is `scev_0000`; the checked floor
BGChip's different name cannot satisfy that comparison. A matching
ordinary ScreenEnv object has the float-getter interface above.
Other same-name objects, replaced creators and changed records remain
separate inputs because the replacement finder itself has no kind test.

### Creation policy inputs

Let S be the constructed MapLayoutActor loaded from global `0x0133DEF4`, R the
complete resource and K the creator's kind. The complete body of
`0x00624D10` selects these conditions in order:

| Condition | Creation policy result |
| --- | --- |
| S+`0x1F0` equals 3 | Calls `0x00801A70` on S+`0x350`. It rejects K when a collection entry's `+0x100` equals K, and accepts it when no entry matches. |
| Other scene state, K differs from `0x0F` | Accepts. |
| Other scene state, K equals `0x0F`, R is null | Accepts. |
| Other scene state, K equals `0x0F`, R+`0x150` differs from both 0 and 1 | Accepts. |
| Remaining kind-`0x0F` case | Accepts exactly when S+`0x335` is nonzero. |

The resource mode and creator kind are separate inputs. A kind of `0x0D`
therefore uses the collection predicate in scene state 3 and passes this
policy in other scene states. A passing policy still precedes the manager's
own creation guard and the actual creator call.

Constructor `0x0062D520` initializes S+`0x1F0/+0x1F4` to 1 and
S+`0x335` to 1. It publishes S in `0x0133DEF4` before constructing
the control object retained at S+`0x350`; teardown `0x0062DA70` clears
the control pointer and singleton. Publication does not establish safe
use before construction completes.
`0x006274A0` writes its incoming mode to S+`0x1F0`, with saved-mode
handling at `+0x1F4`. Its first explicit incoming argument is loaded into
ESI at `0x006274AF`; when the local read at `0x006274D5` is zero, the
selected branch stores ESI at S+`0x1F0` at `0x006274E5`.
Caller `0x0062D1C0` retains its own third
explicit incoming argument in EDI at `0x0062D1E9` and supplies it as the
writer's first argument at `0x0062D30C` on the selected direct branch.
The [positional source ranges](../resource/cut-background-setup-inputs.md#binary-and-selected-ranges)
identify the partial checks. They do not establish that every invocation
reaches that branch or that its calls return. Positional compositions assume
valid distinct storage and preservation of the relevant values across calls.
`0x0062B660` restores the saved mode. The inspected state-2 writers
`0x00624240/0x006242B0/0x00626E80` require the old mode to differ
from 3, alongside their other local guards. Incoming request selectors,
controller receivers and request IDs remain inputs.

The control object's denied-kind vector has begin/end at `+0x28/+0x2C`.
`0x00624D70` consumes nine mask bits using table `0x012B8170`:
bit 8 selects kind `0x0D`, while bit 0 selects kind 1. A set bit removes
the corresponding denial through `0x00802F30`; a clear bit adds a missing
kind through `0x00805330`. Its inspected calls in `0x00815F00` take a
zero-extended word from record `+0x22`. The control object's tuple and
name collections, edited by `0x00624CD0/0x00624DD0`, are separate.
These kind-admission bits do not identify a selected model mask call.

Setter `0x0062C710` writes the incoming low byte to actor `+0x335`.
The inspected call at `0x00613FC4`, selector `0x15` of `0x00613B10`,
uses the first byte of argument 2 and loads its actor through
`[[caller+0x118]+0x78]`. That receiver must alias S for this call to
change S's policy byte. Resource setup methods `0x00642F20/0x00642F60`
write their argument-2 mode to complete resource `+0x150`; the ordinary
mode-one Sky provider supplies 1 there, independently of S+`0x1F0`.

The manager guard is interface `+0x11C`, complete object `+0x120`,
bit 0. Constructor helper `0x00A8A370` initializes it clear.
Bulk teardown `0x00A89C60` sets it before traversing managed objects
and clears it on normal completion. Interface slot 3, `0x00A89DF0`,
adjusts the receiver by minus four before reaching that helper.
These inspected writers explain conditional creation admission without
supplying current policy values, selected actor identity or setter order.

### Environment slot-85 contract

Raw complete-object locators
identify environment tables `0x01061BAC/0x010A6E8C` as interfaces at
complete-object offset four, with these RTTI names respectively:

- `.?AVRaptureScreenEnvBaseObject@Layout@Map@Actor@Scene@Application@@`
- `.?AVScreenEnvBaseObject@Layout@Stella@Lay@Engine@CDev@SQEX@@`

Both tables' slot 85 is `0x00AB0010`. Its complete body calls the
receiver's slot 8, loads a pointer from the result's `+0x1C` and returns
the float at that pointer's `+0x18` in x87 ST0.
`0x007E2FED/0x007E2FFD` call slot 85 on their two incoming environment
interfaces and consume float results. `0x00A73DF4` makes the same slot
call and stores its float result at destination `+0x148`. The inspected
call windows do not push a mask argument.

These concrete getter contracts are distinct from the selected
[BgPlateActor mask forwarding](../resource/floor-model-render-path.md#mask-updates-and-caller-boundary).
The shared slot number does not join these interfaces to that actor or
model setter. Other receivers, aliases and callback effects remain
separate static questions.

## Independent spatial fade

`0x007e64c3..0x007e6536` advances a separate spatial DrawEnv fraction at
`WeatherManager+0x8c` by `deltaFrames * 0.0166666675`. It completes in 60
native frames, approximately two seconds, and does not read the packet
duration. It drives only the distance fog of `dwev_1` and `dwev_2` lanes, see
[Viewer lane change](../resource/weather-fog-parameters.md#viewer-lane-change).
That fog fade therefore cannot be lengthened by increasing opcode `0x000d`'s
transition byte.

The `+0x8c` value is not the packet-driven weather fraction. Any diagnostic
which samples it alone cannot measure a 20- or 180-second packet transition.
The [roof fade](../resource/weather-layout-effects.md#roof-fade) of weather
effects is a third value, at `WeatherManager+0x1a0`.

## Zone-name and micro-area boundary

The same executable constructs an `AreaBase` string member at
`+0x64` (`0x006F3252..0x006F3255`). The `_getZoneName` binding at
`0x006F9700..0x006F9715` passes that member to the string-return helper;
registration at `0x00749BC7` loads the binding address. This getter does
not compute a name from coordinates. The weather packet reader above also
receives no coordinate or micro-area field. These observations do not
recover historical spatial name/weather polygons or prove that no other
system could select an area name; a nearest-anchor partition derived from
client place labels and contributor spawn coordinates is a reconstruction,
not a retail boundary table.

## Evidence boundary

The binary proves field widths, counter math, queue behavior, and the separate
spatial fraction. While two weathers are queued in mode 3, the submitted
[alpha](../resource/weather-layout-effects.md#weather-change-fade) of weather
layout effects follows the packet fraction. The other visible components that a
particular layout binds to either transition are not proved here. The queue
contents for rapid changes follow from the [erase rule](#which-entry-a-full-queue-erases), but their visual
results were not observed. No live-client observation is required for the
native claims, and those historical visual outcomes remain unresolved where no
capture exists.
