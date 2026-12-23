# Map object init natives and the background scheduler wait

`_waitForBgSchedulerFinished(name)` installs a resume checker on the calling
Lua thread. The checker is signalled when the client's scene reports that a
scheduler of that name finished on the NPC's map object. It is installed only
for a name that a run native recorded on the same actor. A later run of another
scheduler in the same group can cancel the completion. `_initAsMapObj` binds
the actor to a layout instance from two script integers, and `_isMapObj` tests
whether the actor has a binding.

The two run natives, `_runBgScheduler` and `_runBgSchedulerFromMidstream`, are
specified in the
[client structs scheduler contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/fade-actor-group-native-contract.md#background-scheduler).

## Input and method

Retail `ffxivgame.exe` 1.23b, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs, read with read-only `ghidra` CLI disassembly,
decompilation and cross references, and Capstone over the PE bytes. No client
was run.

STATIC is read from instructions or data. INFERRED joins STATIC items.

## Natives

STATIC. `0x00754850` registers all three on `NpcBase`.

| Native | Registrar | Handler | Arguments | Result | Yields |
| --- | --- | --- | --- | --- | --- |
| `_initAsMapObj` | `0x00737CE0` | `0x006E6600` | Two integers: layout selector, instance | None | No |
| `_isMapObj` | `0x007507D0` | `0x00706B60` | None | Boolean | No |
| `_waitForBgSchedulerFinished` | `0x007380D0` | `0x006E98E0` | Scheduler name | None | Only for a recorded name |

`xivl-client-scripts:lua/registry.json` lists the `_inl` wrappers for the three.
`xivl-client-scripts:lua/napi_index.json` has no call site for any of them.
INFERRED: a server could name a wrapped method in a
[RunEventFunction request](../event/event-base-callback-arguments.md#runeventfunction-binding),
as for the [break natives](../event/npc-break-natives.md#who-calls-them).

### _initAsMapObj and _isMapObj

STATIC. `_initAsMapObj` passes its two integers through `0x0075C7D0` to
`0x0058BF60`, the first as the selector and the second as the instance. This is
the routine behind s2c
[`0x00D8`](../net/map-object-binding-requests.md#0x00d8), so it has the same
rules. It does nothing when the element already has a binding, and it includes
the appearance write.

`_setReactionTriggerBox` (`0x006F23F0`) makes a binding through the same
helper when the element has none (`0x006F25E8`, `0x006F2602`). Its record and
arguments are in
[trigger box reactions](../event/trigger-box-reactions.md#reaction-record).

`_isMapObj` returns whether element `+0xB2C` is nonnull (`0x0075C800`).
INFERRED: it returns true for a binding whose layout did not resolve, because
the pointer is stored in that case too.

## What a run records

STATIC. `NpcBase +0x130` holds a tree keyed by the first four bytes of a
scheduler name. The constructor `0x006F3650` leaves it null. Each run native
creates it when null and inserts the key with a null value if the key is
absent. It does this after calling the run routine and without reading its
result.

A s2c `0x00D9` run does not pass through these natives and records no key.

## The wait

STATIC. `0x006E98E0` looks the key up in the tree.

- Key absent: it returns without yielding.
- Key present: it allocates an 8 byte `BgSchedulerResumeChecker` (vtable
  `0x00FD5654`), stores the pointer as the key's value and installs it on the
  thread through `0x00CD2860`.

The handler passes the tree pointer to the lookup `0x0071D420` with no null
test, and the lookup reads through it. INFERRED: a wait on an actor on which no
run native has run faults the client.

The poll `0x00716890` reads the byte at checker `+4`. A nonzero byte returns the
ready value from `0x01377ECC`, and zero returns the waiting value from
`0x0130CECC`. Neither the constructor `0x00716830` nor the handler writes that
byte before the install, and the allocator `0x009D1B35` is a `malloc` route. The
value it holds before the signal below is not established.

A second wait on the same key replaces the stored pointer (`0x006E99C5`).
INFERRED: the first checker is then never signalled.

## What completes it

STATIC. The completion starts on the scene side.

| Step | Locator | Effect |
| --- | --- | --- |
| Run | `0x008024C0`, record `0x28` kind `0x7F` | Starts the named scheduler and sets byte `+0x2C` of its entry |
| Poll | `0x008020B0` | For a set entry whose scheduler state (virtual `+0x50`) is 4, posts record `0x28` kind `0x83` with the entry name and clears the byte |
| Listener | `0x0059D4D0`, `0x0059CB30` | Passes the name to slot 10 of each listener on that binding handle |
| Map object | `0x00794680` | `MapObjectForChara` slot 10 forwards to its element |
| Lua actor | `0x00588B00`, `0x00574EB0` | Calls virtual `+0xA0` on a held object |
| Actor | `0x0075D980` (`LuaActorImpl` slot 40), `0x008A3BF0` | Calls the signal routine on the actor |
| Signal | `0x006EDAA0` | Looks the key up, writes 1 to a stored checker's byte `+4` and erases the key |

INFERRED: the object called at virtual `+0xA0` is the `LuaActorImpl`, and
state 4 is the finished state. The poll also requires the entry's
node type to be 7 and its scheduler virtual `+0x30` to return false, and neither
test is named here.

Kind `0x80` (`0x00802576`) and the routine `0x008023A0` clear byte `+0x2C`
without posting a completion.

### A later run can cancel the completion

STATIC. Before it starts a scheduler, the `0x7F` arm takes the member's group
from `0x00801270` and calls `0x00802210` (`0x0080250B`). That routine resets
every member of the group that has a manipulator and clears its byte `+0x2C`.
The arm then sets the byte for the member it starts. The [group
rule](transmission-tower-rendering.md#repeated-manual-requests) reads a
TimeLine byte with a fallback on the name, and members that yield zero share
one group.

INFERRED: when a run of a different name in the same group starts on the bound
object, from any script or from s2c `0x00D9`, the awaited run posts no
completion. A thread waiting on it stays parked until a later run of that name
finishes.

The `NpcBase` destructor `0x006F37A0` frees the tree without writing any stored
checker.

## Consequences for a script

INFERRED from the sections above.

- Once a completion has been delivered the key is erased, so a wait that starts
  after it returns at once.
- The completion is matched by name, not by run. Any finish of that name on the
  binding releases the wait, including a run started by `0x00D9` or by another
  actor bound to it.
- A run records its key even when the actor has no binding, the layout did not
  resolve or the object has no scheduler of that name. Such a run produces no
  completion for a waiter.
- `_runBgScheduler` with a true second argument records a key whose fourth byte
  is `0x01` and posts
  [record `0x29`](../net/map-object-binding-requests.md#0x00d9), not a `0x28`
  run. A wait on the plain name looks up a different key.

No server message carries the completion, which the client's scene produces.
The run needs a binding with a layout that resolves and carries the name. A
server can supply that binding with s2c `0x00D8` or with the
[trigger box](../event/push-condition-containment.md#trigger-box) message
`0x0175`, and a script can make it with `_initAsMapObj` or
`_setReactionTriggerBox`. A s2c `0x00D9` run can also complete or cancel a
wait.

## Not established

- The checker byte's value in a running client before the signal, and so
  whether a thread can resume before the completion.
- Whether a looping scheduler ever reaches state 4.
- What releases the thread when its actor is removed while it waits.
- Whether retail ever invoked any of the three.
- Any live behavior.
