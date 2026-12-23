# Movement and target input

This page joins player input to the movement and target behaviour it causes,
states which inputs put a record on the wire and records the paths that stop
auto-run. No client ran and nothing here is a live observation.

## Input and method

The executable is retail 1.23b `ffxivgame.exe`, build `2012.09.19.0001`,
15996808 bytes, image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs. Capstone x86-32 decoded file bytes. Direct callers come from a scan of
the code section for `E8` and `E9` `rel32` targets. Indirect calls are not
covered by that scan.

Tiers are those of
[evidence and claims](../ai_agents/evidence-and-claims.md). STATIC is read from
the instructions, INFERRED is a role the bytes do not state and UNPROVED was
looked for and not settled.

## Which inputs send a record

The rows link to the page that owns each fact and its tier.

| Input | Record sent by the input | Owner |
| --- | --- | --- |
| Held movement keys or stick | None at the key. The paced position report `0x00CA` carries position, heading and move state | [Position report](../actor/position-report-cadence.md), [movement command origin](player-movement-command-origin.md) |
| Walk toggle | None at the key. The toggle is not a field of `0x00CA`, and only the resulting move state is reported | [Second byte](../actor/position-report-cadence.md#second-byte) |
| Auto-run | None at the key. The auto-run arm calls movement helper and camera mode routines and no sender | [Auto-run](../actor/auto-run-latch.md#command-arms) |
| `Tab`, `T`, click, `Enter` on a target | `0x00CD` when the cursor target changes, `0x00CD` again on decide | [Send conditions](../net/target-command-handler.md#send-conditions) |
| Self, party, nearest and last attacker keys | The same select path, through script calls | [Target shortcuts](target-shortcut-routing.md) |
| `FaceTarget` | None named by the script, which calls `_turn` | `xivl-client-scripts:docs/desktop-target-shortcut-commands.md` |
| Lock-on key | `0x00CC` | [Lock senders](../net/target-lock-decide-senders.md#lock-builder-0x00561bb0) |
| Draw and sheathe (`F`) | `0x012D` with command 21001 or 21002. Captured requests are followed by `0x0134` with state byte 2 or 0. Reading it as the reply is INFERRED | [Active Mode request](../net/target-lock-decide-senders.md#active-mode-request), `xivl-captures:studies/c2s-012d-event-start/README.md` |
| Ordinary emote | `0x012D` with command 24102, unless the target is an NPC whose emote condition consumes it | `xivl-client-scripts:docs/standard-emote-command-contract.md` |

## What can be targeted

The candidate tests are on the
[cycle and click pick](../net/target-cycle-and-pick.md#candidate-tests) page:
the actor is drawn, it is within the cursor distance (50 for the shipped
cursors, measured in 3D), its native and script predicate accepts, and for the cycle and
nearest walks its screen box touches the screen. The cycle steps by screen x
with ties to the lowest identity. It does not order by distance. A target that
moves past the cursor distance is released by the
[distance release](../net/target-lock-decide-senders.md#the-distance-release),
which also clears a lock held on that target.

## Walk toggle command

STATIC. The `CharaElement` listener `0x00589490` compares the command
descriptor with `0x013392B8` at `0x00589606`. The initializer at `0x00F0D4F9`
to `0x00F0D519` builds that descriptor from
`RaptureCommands.ChangeMoveCharacterMode`. The arm posts actor command `0x21`,
which flips the walk byte `C+0x168`
([command arms](../actor/auto-run-latch.md#command-arms)).

- When the object that `0x004D7300` returns for the element is nonnull and its
  dword at `+0x94` is 10 or 11, the arm posts `0x21` at `0x0058963A` without
  the controlled element test. The meaning of those two values is UNPROVED.
- Otherwise it posts `0x21` only when `0x005852C0` finds that this element is
  the one `0x004D86B0` returns (`0x00589653` to `0x0058967D`).

Auto-run takes only the second form (`0x0058966E` to `0x0058967D`, command
`0x20`).

## What stops auto-run besides input

Actor command `0x22` sets the latch and clears the auto-run flag. A scan of
the direct callers of the post routine `0x004D7980` for a pushed `0x22` found
five sites (STATIC). A sender that computes the number is not covered.

| Site | Routine | When |
| --- | --- | --- |
| `0x0054B4A6` | `0x0054B440`, `RaptureUserControl` slot 1 | Every add to the player control lock count |
| `0x004DA2A3` | `0x004DA280` | Link loss path |
| `0x004DA321` | `0x004DA300` | Link loss path |
| `0x004DA3A1` | `0x004DA380` | [Link loss](../net/zone-link-loss-error.md), and two calls from the script `ErrorHandler` routines |

The fifth site, `0x0059EE20` in `0x0059ED50`, posts number `0x22` with a
`0x3C` byte record that carries the number of a new
`Application::Main::Element::Map::FindMapInfo` object (STATIC). Command numbers
belong to their receiver. Reading this one as a map request and not actor
command `0x22` is INFERRED.

This list covers command `0x22` only. The flag setter `0x007B04A0` is also
called with 0 by the `0x20` arm and by the
[release path](../actor/auto-run-latch.md#per-frame-update). The routine
`0x0065BED0` jumps to it with its own argument, and the direct caller scan and
a search for its address as a pointer found no reference to `0x0065BED0`.
Writers of the flag bit that bypass `0x007B04A0` were not scanned.

The three `0x004DA2xx` routines post to the element registered under the
identity at `+0x1783C` of the container (STATIC). Naming the first two link
loss paths follows
[friend and blacklist replies](../net/friend-and-blacklist-replies.md), and is
INFERRED here.

### Player control lock

STATIC. `0x0054B440` runs behind `_lockPlayerControl`
(`xivl-client-structs:docs/tutorial-control-native-contract.md`, "Control
counters"). When it finds the `CharaElement` it posts `0x22`, then calls slot 2
of the `RaptureCommands.MoveCharacter` and `ShiftMoveCharacter` command objects
with an argument built from 0 and 0 (`0x0054B4ED` to `0x0054B5BA`). It adds 1
to the count at `0x0054B5DD` in every case. The unlock `0x0054B600` only
subtracts 1.

INFERRED. A script lock of player control therefore ends auto-run and replaces
the held movement value with zero. The unlock does not resume auto-run. A key
that stays held takes effect again only when its input path next delivers a
value.

UNPROVED: whether movement or auto-run input that arrives during the lock is
discarded. The count's
[command registrations](../net/s2c-0193-native-state.md#raptureusercontrol-groups)
were not traced for this page.

## Jump

STATIC. The image holds no `jump`, `Jump` or `JUMP` byte string, in single byte
or UTF-16LE form. No `RaptureCommands` name literal is a jump command.

INFERRED. The client has no jump input. A vertical position change comes from
the [ground and fall rules](../actor/local-actor-collision-and-fall.md) or from
an action or event motion. A sheet bound `UILuaCommands` name handled only by
script was not searched for this claim, and neither were ability names in data
sheets.

## Emote and movement

UNPROVED: whether moving ends a playing emote, and what would end it.

- Gesture schedulers use effect queue class 5, or 12 to 17 by category
  ([classes](../actor/chara-scheduler-release.md#classes-and-replacement)). The
  [known lane ending callers](../actor/chara-scheduler-release.md#other-force-ends)
  end none of these classes.
- The selector `0x00661270`, the displacement update `0x00665220`, the helper
  `0x007AFD90` and the listener `0x00589490` contain no direct call or jump to
  `0x00844C40`, `0x00844EF0`, `0x0065AF10`, `0x0065B030`, `0x0065C360`,
  `0x0065C470` or `0x00665140` (STATIC). Their callees and virtual calls were
  not walked.
- A scheduler can leave a block on a condition. The
  [condition records](../actor/chara-scheduler-release.md#when-a-scheduler-ends)
  of the emote schedulers were not read, so a movement condition in data is not
  excluded.

Senders of a record dedicated to cancelling an emote were not searched for.

## Consumer implications

These are INFERRED from the facts above and from the linked pages.

- Take movement from `0x00CA` alone. Do not wait for a walk, auto-run or jump
  record.
- Treat a target or lock record as a report of a client choice. Validate the
  actor and the distance, since the client filter is not authoritative.
- A scripted control lock needs no separate auto-run stop. This does not
  establish that the client ignores movement input during the lock.

## Open items

- The emote end rule named above.
- The dword at `+0x94` that admits the walk toggle for values 10 and 11.
- Indirect or computed senders of actor command `0x22`.
- Input handling while the player control lock count is above 0.
