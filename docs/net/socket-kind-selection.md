# 1.23b socket kind selection and the net_debug_front_protocol key

Retail 1.23b `ffxivgame.exe` selects the transport of its lobby, zone and chat
links through a socket kind number. The executable SHA-256 is
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Its
PE32 image base is `0x00400000`. All addresses are VAs.

The observations come from static analysis with the Ghidra 12.1.4 decompiler
and disassembly listing. Disputed instructions were decoded again with Capstone
from the hash-checked image, and absolute pointers and `E8`/`E9` call targets
were found by scanning the whole file. The results are static. They were not
checked in a running client.

## What this page covers

- The config key that holds the protocol string, and where the client copies
  it.
- How the string becomes a socket kind for the zone and chat links.
- What each socket kind constructs and which Winsock socket type it opens.
- Which static paths can change the key.

The zone link setup that consumes the kind is in
[zone-link-keepalive.md](zone-link-keepalive.md). The dial routine arguments
are in [lobby-game-login-handoff.md](lobby-game-login-handoff.md). The RUDP2
segment classes are in [wire-protocol.md](wire-protocol.md) and
[../arr-debug-comparison.md](../arr-debug-comparison.md).

## Static evidence

### String literals

A raw little-endian pointer scan of the whole file finds exactly one absolute
reference to each literal below. Each reference is a 5-byte `push imm32`.
Register-relative or computed references are outside this scan.

| Literal | VA | Referencing push | Containing code |
| --- | --- | --- | --- |
| `TCP` | `0x00F901AC` | `0x004B9BCD` | SystemConfig constructor `0x004B8640` |
| `TCP` | `0x00F9172C` | `0x004E0EEA` | NetworkModule constructor `0x004E0DC0` |
| `TCP` | `0x00F91760` | `0x004E16CC` | `0x004E1600`, zone half |
| `RUDP` | `0x00F91764` | `0x004E171F` | `0x004E1600`, zone half |
| `RUDP2` | `0x00F9176C` | `0x004E176E` | `0x004E1600`, zone half |
| `TCP` | `0x00F917E8` | `0x004E1C52` | `0x004E1600`, chat half |
| `RUDP` | `0x00F917EC` | `0x004E1CAD` | `0x004E1600`, chat half |
| `RUDP2` | `0x00F917F4` | `0x004E1D06` | `0x004E1600`, chat half |
| `TCP` | `0x01112850` | `0x00D3C338` | Other Sqex code, not a socket kind site |

`RUDP` and `RUDP2` are referenced only inside `0x004E1600`.

### The config key

The SystemConfig constructor `0x004B8640` registers the name
`net_debug_front_protocol` (`0x00F901B0`) with the default `TCP`
(`0x00F901AC`) at group 4 key 8. The call to the string registrar
`0x00443D50` is at `0x004B9C09`. The registrar sets the entry type to 2, writes
the name at entry `+0x04` and the value at entry `+0x68`.

Neighbouring group 4 registrations in the same constructor:

| Key | Name | Registered value |
| ---: | --- | --- |
| 5 | `net_debug_lobby_retry_interval` | not read here |
| 6 | `net_debug_front_port` | int registrar `0x00443CF0` at `0x004B9B48` with arguments (0, `0xD6D0`, `0xD6D0`) |
| 7 | `net_debug_front_host` | string `rap-0004`, call at `0x004B9BA0` |
| 8 | `net_debug_front_protocol` | string `TCP` |
| 9 | `net_debug_auto_login` | string `disable` |
| 10 | `net_debug_ticket` | string `00000` |

### Copy into NetworkModule

The NetworkModule constructor `0x004E0DC0` builds a temporary string from
`TCP` at `0x004E0EEA`. At `0x004E0F01` through `0x004E0F08` it pushes that
temporary, key 8 and group 4, and calls the string getter `0x00443E70` on the
config pointer in `edi`. `edi` is the constructor's second stack argument,
loaded at `0x004E0E16`. At `0x004E0F0E` through `0x004E0F14` the result is
copied into NetworkModule `+0xD8` through `0x00447200`.

The getter returns entry `+0x68`, where the entry address is
`[config+8] + ((group << 5) + (key & 0x1F)) * 0xBC`. The pushed `TCP` is the
getter's fallback argument. The same constructor reads int (4,6) into `+0x80`
and string (4,7) with fallback `rap-0004` into `+0x84`.

The config pointer is the SystemConfig object built by `0x004B8640`:

- The Main constructor builds Rapture at Main `+0x30` (call to `0x004B3B50` at
  `0x0040178E`) and SystemConfig at Main `+0x3A0` (`lea` at `0x00401793`, call
  at `0x0040179D`). `0x0040179D` is the only caller of `0x004B8640`.
- Main init `0x00402B30` sets `esi` to Main `+0x3A0` at `0x00402C01`. At
  `0x00403537` through `0x0040354B` it calls slot 0 of the vtable at
  Main `+0x34` with (Main `+0x14`, `esi`, Main `+0x8D8`).
- Rapture writes vtable `0x00F8CC1C` at its `+0x04` (`0x004B3B9C`). Slot 0 is
  `0x004B2DF0`. It loads `esi` from its second argument at `0x004B2E2B` and
  pushes it at `0x004B36CB` as the second argument of `0x004E0DC0`. The call at
  `0x004B36CF` is the only caller of the NetworkModule constructor.
- A linear decode shows no write to `esi` in `0x00402C07` through `0x00403546`
  or in `0x004B2E32` through `0x004B36CB`. This assumes the callees preserve
  `esi` and the virtual call resolves to the only Rapture vtable.

A scan of the NetworkModule code range for a `disp32` of `0xD8` finds two
reads of `+0xD8`, at `0x004E16A8` and `0x004E1C2E`. Both are in `0x004E1600`.
The constructor copy at `0x004E0F14` is the only store found. A read or write
through a differently based pointer would not be seen by this scan.

### String to kind

`0x004E1600` builds the zone settings with `0x00DB7A30` (call at `0x004E1687`)
and the chat settings with `0x00DB25F0` (call at `0x004E1C0D`). Both builders
set settings `+0x58` to 0, at `0x00DB7A66` and `0x00DB2626`. The chat builder
also sets `+0x54` to `0xBFF9`, `+0x5C` to `0x1388` and `+0x5E` to `0x3E8`.

Each half tests the first byte of the NetworkModule `+0xD8` string
(`0x004E16B6` zone, `0x004E1C3C` chat). An empty string skips the comparisons.
Otherwise temporaries built by `0x00447260` from `TCP`, `RUDP` and `RUDP2` are
compared in that order by `0x00446250`. A zero result stores the kind into
settings `+0x58`.

| Literal matched | Kind | Zone store (`[esp+0x1C8]`) | Chat store (`[esp+0x28C]`) |
| --- | ---: | --- | --- |
| `TCP` | 0 | `0x004E1708` | `0x004E1C97` |
| `RUDP` | 2 | `0x004E175B` | `0x004E1CF2` |
| `RUDP2` | 3 | `0x004E17AA` | `0x004E1D4B` |

The zone comparison calls are at `0x004E16E9`, `0x004E173C` and `0x004E178B`.
An empty or unmatched string stores nothing, so the kind stays 0. Neither half
stores 1.

`0x00446250` takes n as the smaller of the two length fields at `+0x08` and
calls `0x00445B70` with both buffers and n. `0x00445B70` is a byte loop. It
returns the signed difference at the first mismatch and 0 at a NUL or after n
bytes. It does no case folding. The `+0x08` field counts the terminator, since
`0x00447260` sets it to 1 for an empty string. The match is therefore exact
and case-sensitive. `RUDP2` does not match `RUDP`.

### Settings to socket

| Link | Path from `0x004E1600` | Copy of `+0x58` | Read in ConsumerConnection constructor | Push to `0x00D36800` |
| --- | --- | --- | --- | --- |
| Zone | `0x004E187D` -> `0x004E0C70` -> `0x00DB7B40` -> `0x00DB7AA0` | `0x00DB7ABE`, `0x00DB7AC1` | `0x00DB76F0` at `0x00DB7747` | call at `0x00DB7755` |
| Chat | `0x004E1E1E` -> `0x004E0D40` -> `0x00DB2710` -> `0x00DB2660` | `0x00DB267E`, `0x00DB2681` | `0x00DB22E0` at `0x00DB233D` | call at `0x00DB234B` |

In both paths the copied settings sit at manager `+0x84`. `0x00DB76F0` is
called from `0x00DB7CDD` and `0x00DB79EE`. `0x00DB22E0` is called from
`0x00DB28AD`.

The lobby ConsumerConnection constructor `0x00DA1060` (vtable `0x011276E8`,
`Application::Network::LobbyProtoChannel::ServiceConsumerConnectionManager::ConsumerConnection`)
passes a constant. It clears `ebx` at `0x00DA10A3`, pushes it at `0x00DA10BC`
and calls `0x00D36800` at `0x00DA10C4`. It then calls the factory at
`0x00DA112E`.

`0x00D36800` is the `Sqex::Socket::Socket` wrapper constructor. It installs
vtable `0x01110730` and stores its kind argument at `+0x04`. It has ten `E8`
call sites.

| Call site | Kind passed | Context |
| --- | --- | --- |
| `0x00DB7755` | settings `+0x58` | zone ConsumerConnection constructor |
| `0x00DB234B` | settings `+0x58` | chat ConsumerConnection constructor |
| `0x00DA10C4` | 0 | lobby ConsumerConnection constructor |
| `0x008E75F6`, `0x008ED8C1`, `0x00D443D7` | 0 | other callers |
| `0x00D52B0C` | 1 | push at `0x00D52B0A`, in `0x00D52AE0` |
| `0x00D455BE` | 1 | push at `0x00D455BA`, RUDPImpl constructor |
| `0x00D49C55` | 2 | inside RUDPSocket code |
| `0x00D45848` | 3 | inside RUDPImpl code |

Two further raw byte matches, at `0x00487DB9` and `0x00521D80`, are operand
overlaps and not calls. No store to `[reg+4]` other than the constructor's
exists in the wrapper method range `0x00D35D00` through `0x00D36D20`.

### Factory

`0x00D36960` switches on wrapper `+0x04` through the table at `0x00D36AFC`,
which holds `0x00D36997`, `0x00D36997`, `0x00D369E2` and `0x00D36A2A`.

| Kind | Allocation | Constructor | Class and vtable | Holder |
| ---: | ---: | --- | --- | --- |
| 0, 1 | `0xD8` | `0x00D43FF0` | `Sqex::Socket::SocketImpl`, `0x0111332C` | wrapper `+0x08` |
| 2 | `0xFA0` | `0x00D48DC0` | `Sqex::Socket::RUDPSocket`, `0x011134DC` | wrapper `+0x10` |
| 3 | `0x200` | `0x00D45510` with (wrapper, 0, 0), pushes at `0x00D36A5B` through `0x00D36A62` | `Sqex::Socket::RUDP2::RUDPImpl`, `0x01113378` | wrapper `+0x18` |

Each arm resets the other two holders through `0x00D36C90`. A kind above 3
builds nothing, and the function returns -1 when all holders are null.

### What the kinds open

`0x00D43550` calls `0x00D42D90` with the kind. `0x00D42D90` stores the kind at
`+0x08`, computes a type of (kind != 0) + 1 at `0x00D42D9C` through
`0x00D42DB2`, and calls the import at IAT `0x00F3E5CC` (WS2_32 ordinal 23) with
(2, type, 0) at `0x00D42DB7`. The handle is stored at `+0x04`. `0x00D42DB7` is
the only reference to that IAT slot in the file.

- Type 1 then calls WS2_32 ordinal 21 with (s, 6, 1, pointer to 1, 4) at
  `0x00D42E3F` through `0x00D42E4B`. The adjacent error string is
  `Error: TCP_NODELAY Fail.`.
- Type 2 then calls `WSAIoctl` (imported by name, IAT `0x00F3E5DC`) with code
  `0x9800000C` and a zero input dword at `0x00D42DCA` through `0x00D42DEC`.
  The adjacent error string is `Error: WSAIoctl(SIO_UDP_CONNRESET) `.

`0x00D43550` then stores 5 when the kind is 1, and 1 otherwise, to `+0x98`.

The RUDPImpl constructor `0x00D45510` returns with `ret 0xC`. Its first
argument goes to `+0x70`. The second is loaded at `0x00D45596` and compared
with zero at `0x00D4559A`. When it is zero the constructor allocates `0x28`
bytes and constructs a `Sqex::Socket::Socket` wrapper of kind 1 (push at
`0x00D455BA`, call at `0x00D455BE`). The created or passed pointer is stored
at `+0x74` (`0x00D455DC`). The third argument goes to `+0x78`.

The RUDPImpl constructor has two callers. The factory arm at `0x00D36A62`
passes (wrapper, 0, 0), so that object creates its own inner kind 1 socket.
`0x00D4598E`, in `0x00D45940` with sole caller `0x00D45ADF`, passes
(0, `[this+0x74]`, this), which shares the parent's inner socket.

The RUDPSocket constructor `0x00D48DC0` has three callers: the factory at
`0x00D36A0C`, the wrapper function `0x00D36B10` at `0x00D36BCF`, and RUDPSocket
code at `0x00D49C82`. It creates no inner wrapper. RUDPSocket code reaches
`0x00D4D600` from `0x00D48867`, `0x00D49703` and `0x00D4A83A`. `0x00D4D72D`
calls `0x00D52AE0`, which constructs a kind 1 socket.

No data pointer to either constructor exists in the file.

### Who can change key (4,8)

These are static lower bounds from `E8`/`E9` and absolute pointer scans.

The string setter `0x00443E00` has 15 call sites and no data pointer. None
passes (4,8).

| Call sites | Object | Group and key |
| --- | --- | --- |
| `0x0040321F`, `0x0040326D` | SystemConfig | (9,3) |
| `0x004B6A1F` | SystemConfig | (8,1) |
| `0x004D7E6A` | object at X `+0x17430` | (2,9) |
| `0x004DB48F`, `0x00681A4A` | object at X `+0x17430` | (2,8) |
| `0x00566B5E` | object at X `+0x17430` | (2,0x13) |
| `0x00566BFE` | object at X `+0x17430` | (2,0x12) |
| `0x004FC58E` | object at X `+0x17430` | group 5 |
| `0x00500C78` | object at X `+0x17430` | table-driven |
| `0x004F692D`, `0x0075CA2F`, `0x0075CA8D` | object at X `+0x17430` | variable |
| `0x004B50C0`, `0x004B50D2` | in `0x004B50B0`, which has no static caller | group 5 |

`0x004D73C0` returns `ecx+0x17430`. That object carries vtables `0x00F90A88`
and `0x00F90A98`, which the RTTI catalog names
`Application::Misc::GameConfig`. It is a separate config instance from
SystemConfig.

The lookup by name `0x00444090` walks count << 5 entries of `0xBC` bytes. It
has three callers.

| Caller | Input | Reached from |
| --- | --- | --- |
| `0x00444230` | vector of name and value strings | no `E8`/`E9` caller, no absolute pointer |
| `0x00444390` | text file opened with mode `rt`, `#` comments | no `E8`/`E9` caller, no absolute pointer |
| `0x004448E0` | in-memory text buffer | `0x004B7288` and `0x004B85C0` |

The text writer `0x00443ED0` also has no caller and no pointer. `0x004B7288`
is in `0x004B7250`, whose sole caller `0x004D9A4B` works on the GameConfig at
`+0x17430`. `0x004B85C0` is in `0x004B8540`, which has no direct caller.
`0x004B8540` is slot 1 of four vtables: `0x00F90A04` ResourceConfig,
`0x00F90A5C` UserConfig, `0x00F90A88` GameConfig and `0x0104C2E0`
`CharacterCreation::RegisterDataParam`. The SystemConfig vtable `0x00F90A50`
does not hold `0x004B8540`.

The inline offsets of entry (4,8) and its value, `0x63E0` and `0x6448`, do not
occur as immediates in `.text`.

## Interpretation

INFERRED. In a retail launch NetworkModule `+0xD8` holds `TCP`, taken from the
compiled-in registration default of SystemConfig (4,8). No command line
argument, config file key or setter call was found that reaches the entry. The
only writer found for the entry is the registrar call at `0x004B9C09`. Because
the value is `TCP`, the explicit `TCP` arm runs and stores kind 0 for both the
zone and chat links.

INFERRED. `net_debug_front_protocol` is a leftover debug setting. Its group 4
neighbours share the `net_debug_` prefix. Reading the arguments of the
`net_debug_front_port` registration as minimum 0, maximum 54992 and default
54992 is also an inference.

INFERRED. WS2_32 ordinals 23 and 21 are `socket` and `setsockopt` by the
standard ordinal table, which the adjacent error strings support. Kind 0 is
then a TCP stream socket with `TCP_NODELAY` set, and kind 1 is a UDP datagram
socket with `SIO_UDP_CONNRESET` applied.

INFERRED. Both RUDP kinds ride on a kind 1 UDP socket. `Sqex::Socket::RUDPSocket`
is a separate class outside the `RUDP2` namespace. Kind 2 is read as an earlier
reliable UDP implementation and kind 3 as a later redesign.

INFERRED. `Sqex::Socket::RUDP2::RUDPImpl` is not reachable in an unmodified
retail launch. Only the zone and chat ConsumerConnection constructors pass a
variable kind. Every other wrapper site passes constant 0 or 1, or passes 2 or
3 from inside RUDP code. Settings `+0x58` becomes 3 only at `0x004E17AA` and
`0x004E1D4B`, which need NetworkModule `+0xD8` to read `RUDP2`. The lobby link
passes constant 0 and never consults `+0xD8`.

INFERRED. Selecting RUDP2 would need the SystemConfig (4,8) entry to read
exactly `RUDP2` before the constructor copy at `0x004E0F08` through
`0x004E0F14`. No located retail input supplies that, so the binary or process
memory would have to change. The code suggests these points, none of which was
exercised:

- The default push at `0x004B9BCD` could name an existing `RUDP2` literal. The
  `TCP` literal at `0x00F901AC` has only 4 bytes before the next string at
  `0x00F901B0`.
- The immediates stored at `0x004E1708` and `0x004E1C97` are the kind for the
  `TCP` arm.
- The entry `+0x68` string could be written before the call at `0x004B36CF`.
- The uncalled loaders `0x00444230` and `0x00444390` could be wired to an
  input.

Changing only the `+0x58` defaults at `0x00DB7A66` and `0x00DB2626` would not
help while the `TCP` arm stores 0.

## Consequences for a server or client implementation

- A server for the unmodified retail client needs TCP listeners only, for the
  lobby, zone and chat links. This rests on the inference above that the key
  stays `TCP`.
- The client sets `TCP_NODELAY` on its own kind 0 sockets. Nothing here fixes
  what a server sets on its side.
- The zone and chat kinds come from the same string, so a modified client
  would switch both together. The lobby link stays on kind 0 in every case.
- A server that wanted to serve a modified client on kind 3 would have to
  speak the RUDP2 segment protocol over UDP for both zone and chat. That
  protocol is not described on this page.
- A client reimplementation can treat the protocol string as fixed to `TCP`
  and omit kinds 1 through 3 from the lobby, zone and chat links without
  losing retail behaviour reachable from the located inputs.

## Unknowns and limits

- All results are static. No client was run and no modification was tried.
- The claim that nothing rewrites entry (4,8) is a lower bound. Writes through
  a pointer returned by the getter `0x00443E70`, which has 27 callers, or
  through other computed indexing are not excluded.
- Main init `0x00402B30` holds a split command line vector. Its uses were not
  traced. The conclusion that no argument reaches a config object rests on the
  vector loader `0x00444230` having no caller.
- The wire behaviour of `Sqex::Socket::RUDPSocket` (kind 2) is unknown, as is
  whether its format is compatible with RUDP2.
- The pointer scans see absolute 32-bit references only. The `+0xD8` scan sees
  `disp32` accesses in the NetworkModule code range only.
- The purpose of the other constant kind 0 wrapper sites (`0x008E75F6`,
  `0x008ED8C1`, `0x00D443D7`) and of the `TCP` literal at `0x01112850` was not
  examined.
- The registered value of `net_debug_lobby_retry_interval` was not read.
