# Resource load queue, states and failed loads

This page records what `ffxivgame.exe` does between a resource request and its
callback, including the case where the DAT file is absent. The
[resource path producer](resource-path-producer.md) owns the id-to-path rule.
The [font source request](bitmap-font-source-request.md) follows one
successful request from end to end.

All addresses are VA in retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, image
base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Instructions were decoded with Capstone in x86-32 mode from the original file.
No client was run. `STATIC` is read from the cited instructions or data.
`INFERRED` is a consequence or role that the bytes do not state.

## Request

STATIC. Slot 1 of `Component::Resource::ResourceModule` (`0x00C99130`) takes
nine stack arguments. The names below describe their use.

| # | Use | Stored at |
|---:|---|---|
| 1 | Resource id | `Resource+0x58` |
| 2 | Read length, 0 for the whole file | `+0x5C` |
| 3 | Read offset | `+0x60` |
| 4 | Byte, nonzero selects the priority queue | |
| 5, 6 | Listener and its cookie | list at `+0x74` |
| 7, 8 | Optional read object and its argument | `+0x8C`, `+0x90` |
| 9 | Byte, nonzero skips the lookup of an existing Resource | |

STATIC. Unless argument 9 is set, `0x00C97710` looks for a live Resource with
the same id. It accepts one whose offset matches, whose length covers the
request and whose state is at most 8 (`0x00CAE710`). A hit increments the
reference count at `+0xB4`, registers the listener and returns without
queuing a read. A miss builds a `0xF4` byte Resource with count 1, sets state
1 and queues it.

## Queues and the file thread

STATIC. Startup builds one `Component::Resource::FileThread`, named
`ResourceFileThread` (`0x004B336D`, constructor at `0x00C965E0`). It has two
queues and 8 in-flight slots.

| Queue | Thread offset | Size source (`SystemConfig` group 2) | Registered default |
|---|---:|---|---:|
| `file priority` | `+0x38` | key 6, `file_priority_queue_size`, 100 to 5000 | 100 |
| `file normal` | `+0x54` | key 7, `file_queue_size`, 100 to 5000 | 1000 |

The sizes are registered at `0x004B92F8` and `0x004B933D` and passed in at
`0x004B3320..0x004B336D`.

STATIC. The thread loop (`0x00C96AF0`) fills free slots from the priority
queue first and then from the normal queue. The batch routine `0x00C96850`
opens every file in the batch, then reads or writes them in the same order and
pushes each Resource to its module's completion queue. Priority therefore
acts only while a batch is being filled. When a queue is full, the enqueue
routine `0x008EDDA0` calls `SwitchToThread` until it succeeds, so the
requesting thread waits.

STATIC. The completion queue, named `read done`, holds 1000 entries. A
`ResourceModule` is built at `0x004B33B6` and another by
`Application::Scene::SceneThreadImpl` at `0x004EA925`. The update routine
`0x00C99830` drains a module's queue. A scan of `.text` for `E8` and `E9`
targets finds it called at `0x004B3CB4`, `0x004E9822` and `0x004E9990`.

## Read

STATIC. The thread opens the file only for state 1 or 4, with a nonzero
reference count and a zero cancel flag at `+0xB8`. The mode is `rb` or `wb`.
The open passes retry count 0, and its return value is not tested
(`0x00C96972..0x00C9697F`).

STATIC. The read service `0x00C961F0` copies file bytes into a buffer from
`operator new` at `+0x64`. A zero length is replaced by the file size. A
nonzero length that runs past the end of the file is replaced by the file size
minus the offset (`0x00C96290..0x00C962A5`). The plain read sets state 2 only
when the returned count equals that length. The routine does not decompress,
verify or version-check the bytes. Format parsers run later, in the listener.

STATIC. A nonzero `+0x8C` replaces the plain read. While the
`SceneThreadImpl` exists, the global `0x01376038` holds `0x004EA560`, set at
`0x004EAAF6` and cleared at `0x004E93DB`. That routine calls the read object
and, when the object does not take over, splits a
[PWIB file](gtex-pwib-loader.md#pwib) or reads the whole file into memory the
object supplies. With the global zero, the read service calls slot 1 of the
read object directly (`0x00C96253..0x00C96276`).

## Missing or unreadable file

STATIC. A failed open leaves `LocalFile+0x04` zero. The read service then sets
state 3 (`0x00C96225`, `0x00C9634B`). The same state follows a cancel, a zero
reference count, a failed allocation and a short read. No retry, dialog or
substitute file appears on this path.

STATIC. The failed open is not entirely unrecorded. The open wrapper
`0x00453C00` calls `0x00456960` with the CRT error, and that routine stores
error codes in per-thread storage through `0x00456060`. The reader of those
codes was not traced, so whether they reach a log or a message is UNPROVED.

STATIC. When the file did not open or the read failed, and the request has a
nonzero length and no buffer yet, the service still allocates a buffer of
that length (`0x00C96325..0x00C96344`). It skips this when the request has a
read object and `0x01376038` is nonzero. The path writes nothing into the
buffer.

## Completion and listeners

STATIC. `0x00C99830` maps the queued state through the table at `0x00C999EC`.

| Queued state | Published state | Listeners told |
|---:|---:|---|
| 2, read done | 7 | read listeners, success |
| 3, read failed | 8 | read listeners, failure |
| 4 | 9 | none |
| 5, write done | 7 | write listeners at `+0x80`, success |
| 6, write failed | 7 | write listeners, failure |
| any other | 9 | none |

A read listener is slot 1 of an object. It receives a success byte, the
Resource and the cookie. A write listener is slot 2. Each entry is removed
after its call (`0x00CAE9E0`, `0x00CAEAC0`). If a failure had listeners and
none returned true, the state then becomes 9.

STATIC. Resource slot 6 (`0x00CAE670`) returns the buffer only in state 7.
Slot 8 (`0x00CAE6B0`) returns it in state 7 or 8. Slot 9 (`0x00CAE780`) moves
a Resource between 7 and 8.

STATIC. Three listeners show what consumers do on failure.

| Listener | Slot 1 | On failure |
|---|---|---|
| `Component::Resource::ResourceEvent` | `0x004437D0` | releases its reference and returns false |
| `TextureManager::TextureResourceEvent` | `0x00CA1FE0` | creates no texture, releases and returns false |
| `Component::Lua::GameEngine::LpbLoader::ResourceEvent` | `0x00D0FD70` | loads no script, releases and returns false |

INFERRED. A missing texture or script is silent at this layer. What the
waiting game code does next depends on the consumer and was not traced for
other listeners.

## Release, reuse and shutdown

STATIC. Resource slot 5 (`0x00CAECA0`) takes a listener, a cookie, a cancel
byte and a remove-all byte. It decrements the reference count, removes the
listener entries and clears the read object. The cancel byte sets `+0xB8`,
which affects every holder of a Resource that is still queued.

STATIC. Each update first runs `0x00C97950`, which deletes every Resource with
a zero reference count and state 7 or higher. The same update tells pending
listeners of referenced Resources in state 7. It has no such pass for state 8.

INFERRED. A listener added by a later request to a failed Resource that is
still held in state 8 is not called by this routine. A Resource in state 9 is
not matched by the lookup, so a later request reads the file again.

STATIC. At module shutdown (`0x00C98E10`), `0x00C964E0` marks queued
Resources `0x0B` without reading them and waits for the in-flight count to
reach zero.

## Versions and patches

STATIC. The request, open, read and completion routines above read no version
file and compare no hash or version field. Their only size rule is the length
clamp. Patch and version checks belong to the separate
[in-game patch phase](../net/ingame-patch-version-check.md).

## Not traced

The behaviour of consumers other than the three above, the read objects passed
in argument 7, the caller-supplied free callback of Resource slot 11, and the
write requests of module slots 4 and 7 were not followed. No reader of the
per-thread error codes was searched for. Disk errors, races and live timing
were not observed.
