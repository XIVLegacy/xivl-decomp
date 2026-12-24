# Logout teardown, return to the lobby and return to the title

This page records what the client does after s2c `0x000E` or `0x0011`, how
BootupManager mode 1 returns to the lobby, and when a lobby error returns to
the title screen.
[Session control opcodes](session-control-opcodes.md) owns the two receive
arms and [zone tick cases](zone-tick-cases.md) owns the loop arm.

## Binary and method

Retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Disassembly is llvm-objdump 23 with Intel syntax. zword
supplied decompiled views, used to find branches and field offsets. Table
cells and RTTI names were read from the mapped PE. No client ran.

STATIC is read from instructions or data. INFERRED is a role or result that
the bytes do not state. UNKNOWN was not traced.

B is the BootupManager. S is B `+0x34`, its update receiver. N is the
NetworkModule. W is the RaptureElementContainer. A is the object returned by
`0x004D75D0`, the pointer at W `+0x1785C`.

## BootupManager command numbers

STATIC. `0x006AE490(n)` and `0x006AE530(n, data, size)` queue command n on B.
The update takes a command into S `+0x44` and jumps through the table at
`0x006B25EC` by n - 1 (`0x006B0683..0x006B0692`). The substate is S
`+0x1B78`. An arm ends a command at `0x006B2593..0x006B259F`.

| n | Arm | What the arm does |
| ---: | --- | --- |
| `0x01` | `0x006B0699` | builds the boot forms, waits for them and 1500 ms |
| `0x15` | `0x006B118F` | `0x004D7070(1)`, the loading screen show |
| `0x16` | `0x006B11B1` | `0x004D70B0(1)`, the loading screen hide |
| `0x18` | `0x006B11F0` | calls slot `+0x28` of the phase in its data |
| `0x19` | `0x006B1224` | hides the form in its data |
| `0x1B` | `0x006B1274` | submits the session string to the lobby, when byte S `+0x1BAC` is set |
| `0x23` | `0x006B161A` | service login, then stores the account id at A `+0x20` |
| `0x25` | `0x006B1680` | lobby dial and session submit, gated as below |

The names `0x004D7070` and `0x004D70B0` are tied to the loading screen in
[zone arrival and loading release](../actor/zone-arrival-and-loading-release.md).

## Logout: one s2c 0x000E or 0x0011 record

The two arms are in [session control opcodes](session-control-opcodes.md#clientbound-0x000e-and-0x0011). STATIC: neither reads an
application byte, starts a timer or draws a countdown.

STATIC order inside one receive pass, when the dispatcher gate is open:

1. Dispatcher arm: `0x004D9980(0xC0000000)`. When the current id at W
   `+0x1783C` differs from `0xC0000000`, this stores zero at W `+0x17838`
   (`0x004D9A52`).
2. Dispatcher arm: reset `0x004DAF00`, below.
3. Dispatcher arm: requested phase `0x0B` (`0x000E`) or `0x0C` (`0x0011`),
   when W `+0x4BC` is not null.
4. Receive loop arm `0x004E2311`: N `+0x3B0 = 1`. When the zone channel
   exists it queues Map c2s `0x0004`. It then calls the channel tick
   `0x00DAE3B0`.
5. Next pass of the receive routine: the test at `0x004E2122` takes
   `0x004E14B0` and `0x004DF4F0`.

### Reset 0x004DAF00

STATIC, main steps in order:

| Site | Step |
| --- | --- |
| `0x004DAF47` | when W `+0x4C8` is nonzero, `0x00563C40(4)`, the cut stop request |
| `0x004DAF59`, `0x004DAF6C` | when W `+0x4C0` is nonzero: target unlock `0x00561BB0(0)`, then select null for a nonnegative cursor index |
| `0x004DAF8C` | `0x004D9980(0xC0000000)` again. It returns early when step 1 already stored that id |
| `0x004DAF99` | byte W `+0x54B = 1` |
| `0x004DAFA2` | `0x0059C8F0` on W `+0x4E0` when nonnull |
| `0x004DAFC5..0x004DB09D` | walks the element registry and appends selected keys to a list (`0x00813050` is the append). Keys `0xC0000024`, `0xC0000007`, `0xC0000005` are skipped |
| `0x004DB0B5` | `0x00578230` on W `+0x510`, releases the script engine |
| `0x004DB13A..0x004DB1B4` | for each listed key whose element casts to `RelativeElement`, calls `0x00533FC0(0)` |
| `0x004DB1FE..0x004DB271` | for each listed key, calls slot 0 with 1 on the element (destroy) |
| `0x004DB2C5..0x004DB452` | walks the registry again and lists keys. No later step in this body was seen to use that list |
| `0x004DB45D` | music module reset `0x004B7340` |
| `0x004DB48F..0x004DB4C1` | further calls on W `+0x17430` and `+0x175AC`, roles UNKNOWN |
| `0x004DB4E2` | `0x0057A3C0`, builds a new script engine |
| `0x004DB54F` | `0x00575390` for each remaining element with a holder |
| `0x004DB567` | byte W `+0x54B = 0` |

The reset sets byte `+0x54B` and clears it before it returns. The set is the
gate that [zone link loss](zone-link-loss-error.md) records.

### What the target clear sends on this path

STATIC. The unlock arm of `0x00561BB0` sends `0x00CC` with target
`0xC0000000` without testing whether a lock exists
(`0x00561CFE..0x00561D26`). The select `0x00562D30` sends `0x00CD` only when
the target changes and `0x004D7430` is true, which means W `+0x17838` is
nonzero (`0x00562E2E..0x00562E35`).

INFERRED. In the `0x000E` and `0x0011` arms, step 1 has already zeroed W
`+0x17838`, so the reset sends `0x00CC` and no `0x00CD`. It sends the `0x00CC`
with or without a held target, when W `+0x4C0` and the zone channel exist. It
is queued before c2s `0x0004`. The wire order was not observed. The link loss
dialog path `0x004DB5B0` does not call `0x004D9980` first. See
[target lock and decide senders](target-lock-decide-senders.md).

### Module teardown 0x004E14B0 and 0x004DF4F0

STATIC. `0x004E14B0` releases and nulls, in order: N `+0x240` (the lobby
client, after its child at `+0x390`), N `+0x244`, N `+0x23C` (after its child
at `+0x390`), N `+0x234` (the zone client, after its channel object at
`+0x70`), N `+0x238` (the chat client, after its channel object at `+0x70`).
It ends with `0x00CC3B80` on N `+0x0C`, which empties the container there.
The chat identity of `+0x238` is in [chat connection lifecycle](chat-connection-lifecycle.md).

STATIC. `0x004DF4F0` clears byte `+0x3B0`, stores 0 at `+0x250` and `+0x2A8`,
restamps `+0x340`, `+0x348` and `+0x350`, and calls `0x004D7440`.

STATIC. The dial `0x004E1EB0` also calls `0x004E14B0` and `0x004DF4F0`
(`0x004E1ECA..0x004E1ED1`) after its host and port tests.

UNKNOWN. The frame on which the phase controller applies the requested phase,
relative to step 5.

## Return to the lobby: BootupManager mode 1

STATIC. The constructor `0x006B3210` in mode 1 does, in order: requests music
`0x07FE001C` with 1.0 and 2000, queues `0x15`, calls `0x004D6F00(0)`, queues
`0x01`, calls the dial `0x004E1EB0` (`0x006B3A96..0x006B3B34`). Command `0x01`
in mode 1 does not request the TitlePhase (`0x006B0952`).

STATIC. Slot `+0x0C` of `RaptureLobbyCallback`, `0x0088E1B0`, sets byte B
`+0x1BE0`. When byte B `+0x1C25` is zero it queues `0x19` and calls
`0x0088E120`, which queues `0x1B, 0x35, 0x2B, 0x2C, 0x2D, 0x03, 0x04, 0x02,
0x06, 0x1D`. INFERRED: the slot reports the lobby connection.

STATIC. B `+0x1C25` is S `+0x1BF1`. The constructor clears it (`0x006B344A`).
Command `0x25`, the title route, sets it (`0x006B16B4`). Mode 1 queues no
`0x25` in its constructor. So in mode 1 the callback queues command `0x1B`,
which submits the session string at `0x0132CE84` without a test for empty
([lobby launch argument](lobby-launch-argument.md#session-id)).

STATIC. Slot `+0x14`, `0x0088E250`, receives a list of `0x48` byte records,
stores it and sets byte B `+0x1C24`. INFERRED: it is the service account list.
The stride and the leading u32 id match, and command `0x23` reaches the service
login request `0x00DA5A00`. With B `+0x1C25` zero:

| Condition | Queued |
| --- | --- |
| mode 1, A `+0x20/+0x24` nonzero and equal to a record id | `0x16`, `0x23` with that id, `0x2F` |
| exactly one record | `0x23` with its id, `0x2F`. `0x16` first only when A `+0x20/+0x24` is nonzero |
| several records and A `+0x20/+0x24` zero | `0x16`, `0x1E` with 4 and 0 |

When several records exist and a nonzero stored pair matches none, the match
index stays 0 and the first record is taken (`0x0088E2A4..0x0088E40C`).

STATIC. Command `0x23` stores the selected id at A `+0x20` and 0 at `+0x24`
(`0x006B166B..0x006B1678`). The TitlePhase arm of `0x006AF200` zeroes both
(`0x006AF354..0x006AF35B`).

INFERRED. A logout returns to the lobby without a title screen, submits the
same session string again and reselects the last service account without a
prompt. A server must accept the same session string a second time. Which
screen holds focus afterwards, and which character, is UNKNOWN. The answer
text for logout in [logout command contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/logout-command-contract.md) is
"Return to character screen."

## The server countdown

STATIC. The native `0x000E` route has no countdown. The countdown is the client
Lua method `LogoutCommand.eventCountDown`, which a server calls
([logout command contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/logout-command-contract.md)). That page infers from
its row text that the step is for a player in battle. UNKNOWN: whether and
when the retail server called it, and its order against `eventLogoutFade`. No
capture holds a logout.

## Return to the title

### Lobby reply errors

The row to phase table is in [lobby reply errors](lobby-reply-error-classification.md#dialog-result-destinations).
STATIC
for the TitlePhase arm `0x006B2793`:

1. Clears B `+0x78`, `+0x1BAC`, `+0x1BB0` and `+0x1C98`.
2. `0x006AC890` empties the command queue.
3. `0x006AA250` hides the 27 slots from B `+0x1C2C`, BootupBg and the other
   boot forms.
4. `0x006AF200(1, 0)`. Its arm `0x006AF34C` zeroes A `+0x20/+0x24`, queues
   `0x29` with 0..7 and 9 and then `0x2A` (through `0x006AECC0`), queues `0x3A`,
   builds the TitlePhase only when B `+0x1C30` is null, queues `0x18` for it
   with mode 0, and builds BootupBg when B `+0x1BA8` is null.

STATIC. TitlePhase slot `+0x28`, `0x008D5BF0`, stores the mode at `+0x21C` and
calls Show `0x006A4D60`. Show calls virtual slot `+0x18` when the form is
loaded (`0x006A4D67..0x006A4D94`). For TitlePhase that slot is `0x00886760`,
which:

- queues command `0x25` (`0x0088676C`)
- requests song `0x07FE001C` when the mode is neither 1 nor 2
- clears byte `+0x218`
- calls `0x00886290(1)` (`0x008867F5`), which passes 1 to setter
  `0x0093C480` on the title Buttons. INFERRED: it enables them

STATIC. Command `0x25` does not always dial (`0x006B1688..0x006B16A1`):

- When byte B `+0x1C24` is set (an account list was received), it clears B
  `+0x1C25` and ends. No dial and no session submit follow from it.
- When the session string is empty, it ends.
- Otherwise it sets B `+0x1C25` and dials.

The only direct stores to B `+0x1C24` found by displacement are the
constructor clear and the callback set (`0x006B3444`, `0x0088E34B`).

INFERRED. A rejection that arrives before the account list, such as one that
answers the session submit, returns to the title and then dials and submits
again. A server that keeps rejecting then produces the dialog again. A
rejection on the same BootupManager after the account list arrived returns to
the title without a new dial. What that title does with the open lobby link is
UNKNOWN.

### Error 15001

STATIC. `0x006B2710` returns for rows 15000 to 15002
(`0x006B27F7..0x006B2803`). It queues nothing and requests no phase. Before the
dialog, `0x006B2850` had selected phase `0x19`, which hides the loading screen
and runs the fade and leaves the forms as they are.

STATIC. Detail 1006 is raised by command `0x25` when the dial returns 0, and
the title slot above queues that command. Detail 1010 is raised in the mode 1
constructor, after `0x15` and `0x01` were queued.

INFERRED:

- Detail 1006: the title is already shown. After Ok the user is still on it.
  UNKNOWN: whether its Buttons act while the phase selector stays `0x19`.
- Detail 1010: queued command `0x15` shows the loading screen again after the
  dialog request. No lobby callback arrives to queue `0x16` or a phase. The
  client appears to stay there. This was not observed at run time.

STATIC. These dial refusals are local. `0x004E1EB0` returns 0 for an empty
host, a port of zero or less, or a dial already pending. It does not return 0
for a server reply.

## Open

- The retail countdown call order and condition.
- The frame order of the phase change against the module teardown.
- What the client shows after the account is selected in mode 1, and the
  character focus.
- A runtime check of the 1010 state and of a title return after the account
  list.
- The lobby operation that calls callback slot `+0x0C`.

## Reproduction

```text
llvm-objdump -d -M intel --start-address=0x4DCC65 --stop-address=0x4DCCBF ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x4DAF00 --stop-address=0x4DB5AC ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x561CFE --stop-address=0x561D2B ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x562E2B --stop-address=0x562E72 ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x4E14B0 --stop-address=0x4E15F2 ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x4DF4F0 --stop-address=0x4DF54B ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x6B3A89 --stop-address=0x6B3B6F ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x88E120 --stop-address=0x88E440 ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x6AF34C --stop-address=0x6AF4EB ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x6B161A --stop-address=0x6B171F ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x886760 --stop-address=0x886800 ffxivgame.exe
llvm-objdump -d -M intel --start-address=0x6B2793 --stop-address=0x6B2838 ffxivgame.exe
```

Read the command table at `0x006B25EC`, the selector table at `0x006B0098`,
the callback table at `0x01056A4C` and the TitlePhase table at `0x010533AC`.
