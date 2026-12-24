# Session control opcodes

This page records what the client does with Map clientbound `0x0002`,
`0x0004`, `0x000E` and `0x0011`, and what it puts in Map serverbound `0x0006`.
None of the four clientbound arms reads an application byte. Other low session
opcodes are owned by the pages under [Related opcodes](#related-opcodes).

## Input and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Rows were read with `ghidra disasm` on Ghidra 12.1.4 and
zword instruction listings. Decompiled views were used to find routines and
branches. The retail bytes come from `xivl-captures:derived/payload_samples.json`.

Tiers: STATIC is read from instructions or data. INFERRED is a role or result
that the bytes do not state. UNKNOWN was not traced.

W is the receiver of the dispatcher `0x004DC690`, the
[element container](low-opcode-pair-staging.md#vector-owner). N is the
NetworkModule that runs the receive loop `0x004E20A0`.

## Two receivers per record

STATIC. The loop calls the dispatcher at `0x004E221D` and then switches on the
same opcode at `0x004E2233..0x004E224A`, whatever the dispatcher did. Opcodes
`0x0002`, `0x000E` and `0x0011` have an arm in both. The dispatcher
[gate](rapture-walk-gate-state.md#gate-in-the-step) drops every opcode except
`0x0004`, and it does not reach the loop's switch.

## Clientbound 0x0002

STATIC. The dispatcher arm `0x004DCC2C..0x004DCC60` uses one input, the source
key K that the loop passes with the record.

1. `0x004D90C0(8, K)` creates the element of type 8 for K.
2. `0x004D9980(K)` stores K as the
   [current id](state-id-transition-helper.md).
3. `0x004DC5D0(K)` creates the `RaptureLogModule` at W `+0x660` with K, or,
   when one exists, calls its virtual slots `+0x08` with K and `+0x04`.
4. When step 1 returned an element, `0x004D7660` stores it at container
   `+0x17834`, calls slot `+0x28` with 0 on the previous element and with 1 on
   the new one, and posts a scene packet with selector `0x0F`.

[Self player](../actor/actor-instantiation-and-self-player.md#self-player) owns
what the current id means for later actor records.

STATIC. The loop arm sends Map serverbound `0x0006`.

## Serverbound 0x0006

STATIC. Both senders build a record of size `0x18`, so the application is 8
bytes.

| Application offset | Type | Value |
| --- | --- | --- |
| `+0x00` | u32 | 0 |
| `+0x04` | u32 | language dword |

| Sender | Trigger | Source of the language dword |
| --- | --- | --- |
| Loop arm in `0x004E20A0` | received `0x0002` | N `+0x230` |
| `0x004E0290` | its one caller, `0x004B37F0` | the dword that the second argument of `0x004B37F0` points to |

Both send only while N `+0x234` and its `+0x70` are nonzero.

STATIC. The NetworkModule constructor `0x004E0DC0` stores at N `+0x230` the
result of `0x004B68A0` on its second argument (`0x004E1018..0x004E1023`). The
initializer `0x004B2DF0` passes the startup options object there
(`0x004B36CB..0x004B36CF`). `0x004B68A0` returns the dword at `+0x20` of that
object. It is the
[language dword](../resource/sqwt-form-locale-resolution.md#the-language-token):
0 `ja`, 1 `en`, 2 `de`, 3 `fr`, 4 `chs`.

STATIC. `0x004B37F0` is slot 1 of the vtable `0x00F8CC30`, class
`Application::Rapture`. It selects an object by the value through `0x00D34DC0`,
passes it to slot `+0x0C` of the object at `+0x58`, and then calls `0x004E0290`
with the NetworkModule at `+0x64`. INFERRED: it applies a language change and
reports it. The caller of that slot is UNKNOWN.

## Clientbound 0x0004

STATIC. The arm `0x004DCD4C` is a toggle on byte W `+0x54B`. It is the one
opcode that passes the dispatcher gate. INFERRED: a sender uses it in pairs.
[Zone link loss](zone-link-loss-error.md#button-handler-and-the-screen-after-it)
records that `0x004DAF00` also sets the byte.

### First record, byte clear

STATIC, in order:

1. Sets the byte.
2. Walks the element registry at W `+0x17804`. Keys `0xC0000024`, `0xC0000007`
   and `0xC0000005` are skipped. Another key is queued when the holder at
   element `+0x80` is nonzero and `0x004D87F0` on the element returns true, or
   else when `0x004DE190` finds the key in the map at W `+0x4AC`.
3. Calls the [music module reset](../resource/client-music-initiators.md#module-reset)
   `0x004B7340` (`0x004DCE7B`).
4. Calls `0x00578230` on the route state at W `+0x510`, which releases the
   script engine and the objects held with it.
5. Looks up each queued key through `0x004D9910` and calls slot 0 with 1 on
   each element found (`0x004DCED5..0x004DCF0F`).
6. Calls `0x004D9980(0xC0000000)`
   ([social state reset](friend-and-blacklist-replies.md#state-lifetime)).
7. Calls `0x0057A3C0` on the route state, which builds a new script engine.
8. Calls `0x00575390` with the holder of each element left in the registry that
   has one (`0x004DCF54..0x004DCFB2`). That calls slot `+0x18` of the holder's
   implementation.

INFERRED: the record discards the client's actors and script runtime while the
link stays up.

### Second record, byte set

STATIC. The arm clears the byte and calls `0x004D8080(1)`, and does nothing
else. `0x004D8080` acts only when the pointer at W `+0x17838` is null and the
NetworkModule pointer at W `+0x174EC` is not. It reads the environment variable
`USERNAME`, uses `client` when that lookup fails, copies the string to N
`+0x254` and sets the state N `+0x250` to 4 (`0x004DFAD0`).

STATIC. State 4 of the module tick `0x004E30A0` sends Map serverbound `0x0002`
(size `0x28`, `0x004E3910`) once N `+0x234` is nonzero, N `+0x238` is zero or
`0x004E11F0` returns nonzero, and the send call succeeds. It then writes state 5.
Application `+0x00` is zero, `+0x04..+0x13` are 16 bytes from the string buffer,
and `+0x14..+0x17` are not written by the builder. The one captured serverbound `0x0002`, at login,
holds zero in `+0x04..+0x13`. The string is still empty at login because only
the `0x0004` path writes it
([initial login](session-reload-handshake.md#initial-login)).

INFERRED: the second record makes the client announce itself on the zone link
again, so a sender can expect serverbound `0x0002` after the pair when the
pointer condition holds. The [reload handshake](session-reload-handshake.md)
follows the state after that send.

## Clientbound 0x000E and 0x0011

STATIC. The two dispatcher arms differ in one constant.

| Step | `0x000E` | `0x0011` |
| --- | --- | --- |
| Arm | `0x004DCC65` | `0x004DCC92` |
| `0x004D9980(0xC0000000)` | yes | yes |
| Reset `0x004DAF00` | yes | yes |
| Requested phase, when W `+0x4BC` is not null | `0x0B` | `0x0C` |

`0x00565AA0(n)` leaves the controller unchanged when its `+0x94` or `+0x98`
already holds n. [Zone link loss](zone-link-loss-error.md#button-handler-and-the-screen-after-it)
owns the reset and the phase factory.

STATIC. Both phases build the `BootupManager`, phase `0x0B` with mode 1 and
phase `0x0C` with mode 2. Mode 1 calls `0x004E1EB0` and posts error 15001 with
1010 when it returns 0 (`0x006B3B34..0x006B3B49`). Mode 2 requests phase `0x18`
(`0x006B3B58`). Phase `0x18` builds `PhaseExit`, whose constructor `0x006A5E40`
sets byte W `+0x504`. That byte makes the
[container step](rapture-walk-gate-state.md#byte-0x504) return 0.

INFERRED: `0x000E` is logout, which leaves the zone and connects to the lobby
again. `0x0011` is quit, which leaves the zone and ends the client. The teardown
order is on [logout and title return](logout-and-title-return.md). The
[logout return](lobby-logout-return.md#where-the-return-lands) traces mode 1 to
character selection.

STATIC. The loop arm, shared by both, sends Map serverbound `0x0004` and tears
the link down on the next pass
([Cases 0x0E and 0x11](zone-tick-cases.md#cases-0x0e-and-0x11)). Because the
loop arm has no gate, a record that arrives between a `0x0004` pair still ends
the link, while its dispatcher arm does not run.

## Retail observations

`login.pcapng` holds one record of each of these, and no other capture sample
holds any of them.

| Record | Application bytes |
| --- | --- |
| s2c `0x0002` | 16 bytes: zero except u32 `0x029B2941` at `+0x08`, equal to the record's source actor |
| c2s `0x0006` | 8 bytes: u32 0, u32 1 |
| c2s `0x0002` | 24 bytes: zero through `+0x13`, then `ec 25 29 6f` |

The client arm for `0x0002` does not read the value at `+0x08`. No capture
sample holds s2c `0x0004`, `0x000E` or `0x0011`, or c2s `0x0004`.

## Related opcodes

| Record | Page |
| --- | --- |
| s2c `0x0005` | [zone initialization inputs](../actor/zone-initialization-inputs.md#received-numeric-and-string-inputs), [repeated SetMap](seam-layout-staging.md#static-repeated-setmap) |
| s2c `0x000C` | [music packet control](music-control-runtime.md#wire-fields) |
| s2c `0x000D` | [weather transition runtime](weather-transition-runtime.md#packet-fields-and-publication) |
| s2c `0x0010` | [ambient Garlean fleet](../resource/ambient-garlean-fleet.md), meteor selector |
| c2s `0x0003` | [Map serverbound 0x0003 emitter](map-0003-emitter.md) |
| c2s `0x0004` | [zone tick cases](zone-tick-cases.md#cases-0x0e-and-0x11) |
| c2s `0x0007` | [arrival records on the wire](seam-layout-staging.md#static-arrival-records-on-the-wire) |

## Not established

- The application sizes of s2c `0x0004`, `0x000E` and `0x0011`.
- The situations in which a retail server sent the `0x0004` pair.
- Whether a path outside the dispatcher sets W `+0x17838` again between the two
  `0x0004` records. Step 6 of the first leaves it null: `0x004D9980` stores zero
  there at `0x004D9A52`, or returns early because the current id is already
  `0xC0000000`.
- The caller of `0x004B37F0`.
- What a server must answer to the second serverbound `0x0002`.
