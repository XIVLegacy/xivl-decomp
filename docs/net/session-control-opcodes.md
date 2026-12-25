# Session control opcodes

This page records what the client does with Map clientbound `0x0002`,
`0x0004`, `0x000E` and `0x0011`, and what it puts in Map serverbound `0x0004`
and `0x0006`. It follows one record from the dequeue wrapper through both
receivers. None of the four clientbound arms reads an application byte. Other
low session opcodes are owned by the pages under
[Related opcodes](#related-opcodes).

## Input and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Rows were read with `ghidra disasm` on Ghidra 12.1.4 and
zword instruction listings. Decompiled views were used to find routines and
branches. Jump tables, vtable cells and RTTI locators were read from the PE
sections. The scans named below ran over the raw `.text` bytes. The retail bytes
come from `xivl-captures:derived/payload_samples.json`. The results are static.
Nothing here was checked in a running client.

Tiers: STATIC is read from instructions or data. INFERRED is a role or result
that the bytes do not state. UNKNOWN was not traced.

W is the receiver of the dispatcher `0x004DC690`, the
[element container](low-opcode-pair-staging.md#vector-owner). N is the
NetworkModule that runs the receive loop `0x004E20A0`. M is the game message,
whose u16 opcode is at M `+0x02` and whose application starts at M `+0x10`.

## Path of a record

STATIC. The loop dequeues through the
[wrapper](network-dispatch-paths.md#the-dispatch-wrapper---fun_00dae520)
`0x00DAE520`. The wrapper returns early when the dequeue `0x00DB1960`
(`0x00DAE54B`) yields nothing. It installs the callback vtable `0x01128B4C`
(`0x00DAE55D`) and calls `0x00DBFD10` (`0x00DAE574`).

STATIC. `0x00DBFD10` loads the opcode (`0x00DBFD1B`), subtracts 1
(`0x00DBFD1F`), bounds it at `0x1F5` (`0x00DBFD22`) and indexes the byte table
`0x00DC1274` and then the dword table `0x00DC0F5C` (`0x00DBFD2E`,
`0x00DBFD35`). Each of the three case bodies below pushes M `+0x10`, the record
holder and the routine's first stack argument, and calls one callback slot. No
size field is read in the three bodies.

| Opcode | Byte table value | Case body | Callback slot | Cell | Target |
| --- | --- | --- | --- | --- | --- |
| `0x0004` | 3 | `0x00DBFD7B` | 5, `+0x14` (`0x00DBFD81`) | `0x01128B60` | `0x00DB8520` |
| `0x000E` | 13 | `0x00DBFE4D` | 15, `+0x3C` (`0x00DBFE53`) | `0x01128B88` | `0x00DB85C0` |
| `0x0011` | 16 | `0x00DBFE8C` | 18, `+0x48` (`0x00DBFE92`) | `0x01128B94` | `0x00DB85F0` |

STATIC. Each of the three targets is the single instruction `ret 0xC`. On this
path the callback does nothing for the three opcodes.

STATIC. After the call the wrapper has one opcode compare, `cmp word [M+2],2`
at `0x00DAE587`. On equality `0x00DAE58E` writes 3 to connection `+0x8C`.
Nothing there is compared with 4, `0x0E` or `0x11`.

STATIC. The zone manager pump `0x00DB7E50..0x00DB7FAF` and the
[parser](stream-record-parser-pair.md) `0x00DAF5B0..0x00DAF820` do not compare a
game opcode with 4, `0x0E` or `0x11`. The parser switches on the transport
segment type word, not on the opcode at M `+0x02`. This covers those two bodies
only. Their callees were not read end to end.

## Two receivers per record

STATIC. The loop calls the dispatcher at `0x004E221D` and then switches on the
same opcode at `0x004E2233..0x004E224A`, without testing what the dispatcher
did. The loop's switch subtracts 1, bounds the result at `0x10` and indexes the
byte table `0x004E2654` and the dword table `0x004E2644`.

| Opcode | Dispatcher arm in `0x004DC690` | Loop arm in `0x004E20A0` |
| --- | --- | --- |
| `0x0002` | `0x004DCC2C` | `0x004E22BF` |
| `0x0004` | `0x004DCD4C` | default `0x004E237D`, which only releases the record |
| `0x000E` | `0x004DCC65` | `0x004E2311` |
| `0x0011` | `0x004DCC92` | `0x004E2311`, shared |

The dispatcher selects its arm from the opcode minus 2 (`0x004DC734`) through
the byte table `0x004DD414` and the dword table `0x004DD3D0` (`0x004DC742`).

### Dispatcher gate

STATIC. Two tests sit before the dispatcher's switch and before its call of
`0x004CE190` (`0x004DC715`).

| Test | Site | When true |
| --- | --- | --- |
| byte W `+0x54B` nonzero | `0x004DC6D5` | `cmp word [M+2],4` (`0x004DC6DF`), and any other opcode exits at `0x004DC6E4` |
| `0x00575740` on W `+0x510` nonzero | `0x004DC6F2` | the same compare and exit (`0x004DC6FB`, `0x004DC700`) |

Opcode `0x0004` is the one opcode that passes a closed gate. The loop's switch
is not behind the gate. A `0x000E` or `0x0011` record that meets a closed gate
skips its dispatcher arm and still runs the loop arm `0x004E2311`.
[Rapture walk gate state](rapture-walk-gate-state.md#gate-in-the-step) owns the
writers of both tests.

### No application read

STATIC. The arms `0x004DCD4C`, `0x004DCC65` and `0x004DCC92` and the loop arm
`0x004E2311` read neither the record size nor any byte at M `+0x10` or beyond.
The `0x000E` and `0x0011` arms use only the receiver register and constants.
The `0x0004` arm zeroes the message register at `0x004DCD6A` before any further
use. `0x004CE190` switches on the opcode minus `0x1C3` (`0x004CE198`) and does
nothing for these three. The reads on the path are header reads: the opcode at
M `+0x02`, the dword at M `+0x08` (`0x004E218D`) and the holder dword `+0x14`
(`0x004E21E8`). The client applies no application size check to `0x0004`,
`0x000E` or `0x0011`. The absence is over the listed ranges. The callees of the
arms do not receive the message pointer.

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
bytes. Both pass the [send key](#send-key) `{0, 0}`.

| Application offset | Type | Value |
| --- | --- | --- |
| `+0x00` | u32 | 0 |
| `+0x04` | u32 | language dword |

| Sender | Trigger | Source of the language dword |
| --- | --- | --- |
| Loop arm in `0x004E20A0` | received `0x0002` | N `+0x230` |
| `0x004E0290` | its one caller, `0x004B37F0` (`0x004B3812`) | the dword that the second argument of `0x004B37F0` points to |

Both send only while N `+0x234` and its `+0x70` are nonzero.

STATIC. The NetworkModule constructor `0x004E0DC0` stores at N `+0x230` the
result of `0x004B68A0` on its second argument (`0x004E1018..0x004E1023`). The
initializer `0x004B2DF0` passes the startup options object there
(`0x004B36CB..0x004B36CF`). `0x004B68A0` returns the dword at `+0x20` of that
object. It is the
[language dword](../resource/sqwt-form-locale-resolution.md#the-language-token):
0 `ja`, 1 `en`, 2 `de`, 3 `fr`, 4 `chs`.

### The second sender and its owner

STATIC. `0x004B37F0` has no `E8` or `E9` rel32 reference in `.text` and one
data reference, the cell `0x00F8CC34`. That cell is slot 1 of the vtable
`0x00F8CC30`. The locator at `0x00F8CC2C` is `0x01140B1C`, which names
`.?AVRapture@Application@@` at offset 0 with the bases
`.?AVExcelLanguageEvent@Excel@Component@@` at displacement 0 and
`.?AVIRapture@Application@@` at displacement 4. `0x004B37F0` is the
`Application::Rapture` override of slot 1 of `ExcelLanguageEvent`.

STATIC. Two other classes carry an `ExcelLanguageEvent` subobject with their
own slot 1.

| Class, by its locator | Locator | Subobject offset | Vtable | Slot 1 |
| --- | --- | --- | --- | --- |
| `.?AVRapture@Application@@` | `0x01140B1C` | 0 | `0x00F8CC30` | `0x004B37F0` |
| `.?AVCompletionModule@Completion@Component@@` | `0x0119C6B0` | 8 | `0x01108E20` | `0x00C9C540` |
| `.?AVLocalize@0Text@Component@@` | `0x0119D36C` | 0 | `0x0110CC28` | `0x00CB8AE0` |

STATIC. `0x004B37F0` ends in `ret 8` (`0x004B381A`). It never reads its first
stack argument. The second (`0x004B37F1`) is a pointer to a dword. `0x004B3800`
passes that pointer to `0x00D34DC0`, which returns the dword at `0x0130E7A0`
when the value is 3, the dword at `0x0130E7A4` when it is 1 or 2, and the dword
at `0x0130E7A8` otherwise. The file values of those three cells are
`0x0111066C`, `0x01110670` and `0x01110651`. The result goes to slot `+0x0C` of
the object at `+0x58` (`0x004B3808..0x004B380C`). Then `0x004B380E..0x004B3812`
call `0x004E0290` with the NetworkModule at `+0x64` and the same pointer.

STATIC. `0x004E0290` reads the dword (`0x004E02B9`) and, when N `+0x234` and
its `+0x70` are nonnull, builds opcode 6 with size `0x18`, application dword 0
zero and dword 1 the value, and calls `0x00DAE010`
(`0x004E02BB..0x004E02EC`).

STATIC. `0x00C983E0` is the code in cell `0x01108C14`, slot 5 of the vtable
`0x01108C00`. It has no rel32 reference. It loads the dword its argument points
to and returns when that equals the dword at its `+0x14`
(`0x00C983E1..0x00C983ED`). Otherwise it stores the value at `+0x14`
(`0x00C983F8`) and walks the deque at `+0x18`. For each element it loads the
vtable slot `+0x04` (`0x00C98465..0x00C98467`) and calls it at `0x00C9846F`
with the address of its `+0x14` and the caller's pointer.

INFERRED. `0x00C983E0` is the language setter of
`Component::Excel::ExcelModule`, and it is the virtual caller of `0x004B37F0`.
The slot index and the argument shape match. No instruction that places the
`Application::Rapture` object in that deque was found. The dword is the
language id. `0x004B37F0` applies a language change and reports it with
serverbound `0x0006`.

## Clientbound 0x0004

STATIC. The arm `0x004DCD4C` is a toggle on byte W `+0x54B`. It is the one
opcode that passes the dispatcher gate. INFERRED: a sender uses it in pairs.

STATIC. The reset `0x004DAF00` sets the same byte at `0x004DAF99` and clears it
at `0x004DB567`. A linear decode of `0x004DAF00..0x004DB5AF` shows one `ret`,
at `0x004DB5AE`, and the only branch into the tail is `je 0x004DB567` at
`0x004DB516`. The byte is clear again when that routine returns. A rel32 scan
finds five calls of `0x004DAF00`: `0x004DCC73`, `0x004DCCA0`, `0x004DB5D5`,
`0x004DB657` and `0x004DB676`.
[Logout and title return](logout-and-title-return.md#reset-0x004daf00) owns the
body.

### First record, byte clear

STATIC, in order:

1. Sets the byte (`0x004DCD6C`).
2. Walks the element registry at W `+0x17804`. Keys `0xC0000024`, `0xC0000007`
   and `0xC0000005` are skipped. Another key is queued when the holder at
   element `+0x80` is nonzero and `0x004D87F0` on the element returns true, or
   else when `0x004DE190` finds the key in the map at W `+0x4AC`.
3. Calls the [music module reset](../resource/client-music-initiators.md#module-reset)
   `0x004B7340` (`0x004DCE7B`).
4. Calls `0x00578230` on the route state at W `+0x510` (`0x004DCE82`), which
   releases the script engine and the objects held with it.
5. Looks up each queued key through `0x004D9910` and calls slot 0 with 1 on
   each element found (`0x004DCED5..0x004DCF0F`).
6. Calls `0x004D9980(0xC0000000)` (`0x004DCF11`, `0x004DCF18`), the
   [social state reset](friend-and-blacklist-replies.md#state-lifetime).
7. Calls `0x0057A3C0` on the route state (`0x004DCF35`), which builds a new
   script engine.
8. Calls `0x00575390` with the holder of each element left in the registry that
   has one (`0x004DCF54..0x004DCFB2`). That calls slot `+0x18` of the holder's
   implementation.

INFERRED: the record discards the client's actors and script runtime while the
link stays up.

### Second record, byte set

STATIC. The arm pushes 1 (`0x004DCD55`), clears the byte (`0x004DCD59`) and
calls `0x004D8080` (`0x004DCD60`). It does nothing else.

STATIC. `0x004D8080` returns 1 at once when the pointer at W `+0x17838` is
nonzero (`0x004D80B2..0x004D80BE`). It returns 0 when the NetworkModule pointer
at W `+0x174EC` is zero (`0x004D80C0`). Otherwise it fills a string through
`0x00454C80` and falls back to the literal `client` at `0x00F90DA8`
(`0x004D80EB`). It then tests its argument byte (`0x004D80F9`).

| Argument | Call | Effect on N |
| --- | --- | --- |
| nonzero | `0x004DFAD0` (`0x004D810B`) | copies the string to N `+0x254` (`0x004DFADE`), writes 4 to N `+0x250` (`0x004DFAE5`), calls `0x004DF550` |
| zero | `0x004DFAA0` (`0x004D811D`) | writes 0 to N `+0x250` (`0x004DFAA3`), calls `0x004DF550`, copies the string only when that returns nonzero |

STATIC. A rel32 scan of `.text` finds one call of `0x004D8080`, at
`0x004DCD60`, one call of `0x004DFAD0`, at `0x004D810B`, and one call of
`0x004DFAA0`, at `0x004D811D`. No jump targets any of the three. INFERRED:
because the one caller passes 1, no static direct caller selects the zero
branch. INFERRED: `0x00454C80` reads the environment variable `USERNAME`.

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

### Whether the pointer is null at the second record

STATIC. A scan of `.text` for the displacement dword `0x00017838` gives 14
hits. Four are stores.

| Store | Value | Context |
| --- | --- | --- |
| `0x004D92DE` | zero, from `eax` cleared at `0x004D92D5` | routine `0x004D92D0` |
| `0x004D9A52` | zero | `0x004D9980`, id equal to `0xC0000000` |
| `0x004D9A6C` | return of `0x004D9910(id)` | `0x004D9980`, any other id |
| `0x004DC259` | `ebx` | the constructor run that also stores `0xC0000000` at `+0x1783C` |

The other ten hits are reads or compares. `0x004D9A6C` is the one store whose
source is not a zero or a constructor register.

STATIC. A rel32 scan finds 11 calls of `0x004D9980` and no jump:
`0x004DA2CC`, `0x004DA34A`, `0x004DA3CA`, `0x004DAD70`, `0x004DAF8C`,
`0x004DCA72`, `0x004DCC41`, `0x004DCC6C`, `0x004DCC99`, `0x004DCD2D` and
`0x004DCF18`. The call at `0x004DCC41`, in the `0x0002` arm, pushes a variable,
the source key. The other calls push `0xC0000000`. The pushes at `0x004DAF85`,
`0x004DCC65`, `0x004DCC92` and `0x004DCF11` were read from instructions. No data
cell holds `0x004D9980`.

INFERRED. While byte W `+0x54B` stays set from the first record to the second,
the gate drops the `0x0002` record that would reach `0x004D9A6C`. The pointer
then stays null, and the second record reaches the N `+0x250 = 4` write when W
`+0x174EC` is nonnull. Limits of that reading:

- `0x004D9980` returns without touching `+0x17838` when the id already equals
  W `+0x1783C` (`0x004D99AC`, `0x004D99B2`). The setter `0x004D7440` writes
  `0xC0000000` to `+0x1783C` (`0x004D7444`) without clearing `+0x17838`. A
  stale pointer is not excluded on that path.
- Both scans cover direct calls and encoded displacements. A store through a
  differently based pointer, or an indirect call, would not match.

## Clientbound 0x000E and 0x0011

STATIC. The two dispatcher arms differ in one constant. Neither sends a
record.

| Step | `0x000E` | `0x0011` |
| --- | --- | --- |
| Arm | `0x004DCC65` | `0x004DCC92` |
| `0x004D9980(0xC0000000)` | `0x004DCC6C` | `0x004DCC99` |
| Reset `0x004DAF00` | `0x004DCC73` | `0x004DCCA0` |
| Requested phase, when W `+0x4BC` is not null | `0x0B` (`0x004DCC86`) | `0x0C` (`0x004DCCB3`) |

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

### Loop arm and serverbound 0x0004

STATIC. The loop arm `0x004E2311`, shared by both opcodes, runs these steps.

1. Writes 1 to byte N `+0x3B0` (`0x004E231E`), with no condition.
2. Builds a descriptor: opcode 4 (`0x004E2325`), size `0x18` (`0x004E232C`),
   descriptor `+0x18` zero (`0x004E2337`). The arm does not write descriptor
   `+0x1C`.
3. When N `+0x234` and its `+0x70` are nonnull (`0x004E233E`, `0x004E2345`),
   calls the send routine `0x00DAE010` at `0x004E235E` with the descriptor and
   the [send key](#send-key) `{4, 0}` (`0x004E2347`, `0x004E235A`).
4. Loads N `+0x234` again and, when its `+0x70` is nonnull, calls the channel
   tick `0x00DAE3B0` (`0x004E2367..0x004E2374`). This second load has no null
   test on N `+0x234`.

STATIC. `0x00DAE010` reads the state dword at connection `+0x8C`
(`0x00DAE038`). In state 3 it builds the packet through `0x00DC1C60` and copies
the size minus `0x10` bytes from descriptor `+0x18` to M `+0x10`
(`0x00DAE0A9..0x00DAE0B8`). In states 1 and 2 it accepts only opcode 2
(`0x00DAE103`). In any other state it returns without sending.

| Application offset | Type | Value in serverbound `0x0004` |
| --- | --- | --- |
| `+0x00` | u32 | 0 |
| `+0x04` | u32 | not written by the arm, so whatever the stack slot held |

STATIC. On the next pass the test at `0x004E2122` sees N `+0x3B0 == 1` and
calls `0x004E14B0` and `0x004DF4F0` (`0x004E212D`, `0x004E2134`) instead of
receiving. [Zone tick cases](zone-tick-cases.md#cases-0x0e-and-0x11) and
[logout and title return](logout-and-title-return.md#module-teardown-0x004e14b0-and-0x004df4f0)
own those bodies.

Because the loop arm has no gate, a record that arrives between a `0x0004` pair
still ends the link, while its dispatcher arm does not run.

## Send key

STATIC. The second argument of `0x00DAE010` points to two dwords. The state 3
path passes it to `0x00DC1C60` (`0x00DAE06B..0x00DAE07D`), which copies the two
dwords to packet `+0x14` and `+0x18` (`0x00DC1CCC..0x00DC1CD4`). `0x00DB06A0`
copies them to the outgoing buffer at `+0x0C` and `+0x10`
(`0x00DB06C1..0x00DB06D2`). `0x00DAF280` tests the dword at buffer `+0x0C`
against zero (`0x00DAF299`) and skips its search when it is zero. Otherwise the
predicate `0x00DAEC20` matches a queued entry whose `+0x0C` is nonzero and
equals the new first dword and whose `+0x10` equals the new second dword
(`0x00DAEC37..0x00DAEC4B`).
[Stream buffer and node helpers](stream-buffer-and-node-helpers.md#node-walk-and-repeated-call-site)
records the walk around that predicate.

| Site | Record | Key |
| --- | --- | --- |
| `0x004E230A` | serverbound `0x0006`, loop arm | `{0, 0}` (`0x004E2302`, `0x004E2306`) |
| `0x004E02EC` | serverbound `0x0006`, `0x004E0290` | `{0, 0}` |
| `0x004E235E` | serverbound `0x0004` | `{4, 0}` |

INFERRED. The pair is a replace key for the send queue. A record with the key
`{4, 0}` replaces a message that is still queued with the same key. A record
with `{0, 0}` is a plain append. The erase calls after the match and the
segment header writer were not read, so the field names and any other use of
the second dword are UNKNOWN.

## Consequences for a server or client implementation

These follow from the STATIC rows above.

- A sender can give s2c `0x0004`, `0x000E` and `0x0011` any application
  content. The client reads none of it and checks no application size.
- One s2c `0x000E` or `0x0011` is enough to end the zone link on the client.
  The loop arm runs even when the dispatcher gate is closed.
- The client queues c2s `0x0004` in reply to `0x000E` or `0x0011` only while
  the zone connection state is 3. A receiver must not rely on the second
  application dword of that record.
- The dispatcher arms of `0x000E` and `0x0011` send nothing themselves. The
  records the reset queues before c2s `0x0004` are on
  [logout and title return](logout-and-title-return.md#what-the-target-clear-sends-on-this-path).
- c2s `0x0006` has two senders with the same layout. A receiver cannot tell
  the reply to s2c `0x0002` from the report of `0x004B37F0` by the bytes.
- A client implementation that receives the first s2c `0x0004` must keep
  accepting `0x0004` while it drops every other opcode in its dispatcher.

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

- The application sizes a retail server used for s2c `0x0004`, `0x000E` and
  `0x0011`. The client reads none of the application and checks no size.
- The situations in which a retail server sent the `0x0004` pair.
- Whether an indirect path stores to W `+0x17838` between the two `0x0004`
  records. The store census above is a static lower bound.
- The call site that registers `Application::Rapture` in the listener deque of
  the `ExcelModule`. Slot 7 of the vtable `0x01108C00`, `0x00C98900` in cell
  `0x01108C1C`, has no rel32 reference and one data pointer, its cell. Whether
  it is the inserter was not read here.
- The call site that invokes slot 5, `0x00C983E0`, at run time. It also has no
  rel32 reference and one data pointer. The situation in which the client
  sends c2s `0x0006` through `0x004E0290` therefore stays open.
- Which of the three `ExcelLanguageEvent` listeners are registered at a given
  time.
- The identity of the object at `+0x58` of `Application::Rapture` and the
  meaning of the three cells that `0x00D34DC0` selects from.
- The value of the second application dword of c2s `0x0004` on the wire.
- Whether c2s `0x0004` reaches the wire before the teardown on the next pass.
- What a server must answer to the second serverbound `0x0002`.
