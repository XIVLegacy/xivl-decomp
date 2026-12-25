# In-game patch phase and version check

`ffxivgame.exe` holds a bootup patch phase with its own HTTP version check
against `ver01.ffxiv.com:54996`. The startup path requests the phase only when
the `SystemConfig` integer `gamemode` is 4. Its registered default is 2, and no
launch argument or writer that sets 4 was found. The check is a `GET` with no
added headers or body. A `204` with four `X-` headers is the answer with no
patches. When both repositories answer that way, the static bytes raise error
`0x9C54` and do not reach the done state. The image holds the code that
verifies a patch entry signature but no loaded key for it, and it holds the
`.updating` marker helpers without a referenced startup probe.

Each fact carries a tier. `STATIC` is read from the cited instructions or
data. `INFERRED` is a role, name or run-time result that the bytes do not
state. `UNKNOWN` was not traced. No client was executed and no traffic was
captured.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Disassembly and xrefs came from ghidra-cli over an analyzed
Ghidra project of that executable and from capstone over bytes read through
it. Decompiled views from the Ghidra 12.1.4 decompiler were used to follow
branches, and each cited instruction was read in the disassembly listing or in
capstone output over the file bytes. Relative calls and jumps were also
searched in the raw `.text` bytes, and absolute dword references in the whole
file. A statement that a routine has no caller rests on those two scans. It is
a static lower bound, since a computed transfer would not be seen. Class names
are the RTTI names in
[`config/ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json). The results
are static and were not checked in a running client.

## When the phase runs

STATIC. The [phase factory](../resource/bootup-phase-owners.md#phase-factory)
`0x0055E010` builds `PhasePatchManager` for argument 13. Its case `0x0055E2C3`
calls the constructor `0x006A88C0` at `0x0055E2E7`. That constructor builds
`PatchPhaseBackground` (`0x00875D90`) and `PatchPhase` (`0x0087C3A0`). The
`PatchPhase` constructor builds a `PatchPhaseControl` (`0x00879530`).

STATIC. `0x004D9260` calls `0x004D9110` with 0. For `gamemode` 2 to 8 that
routine calls `0x004D7EA0` (`0x004D9238`) and passes a nonzero return to the
phase request routine `0x00565AA0` (`0x004D9248`). `0x004D7EA0` reads group 2,
key 8 through `0x00443E40` (`0x004D7F42`) and returns a phase by its value.

| `gamemode` | Returned phase | Return site |
| ---: | ---: | --- |
| 4 | 13, the patch phase | `0x004D803A` |
| 6 | 14 | `0x004D800F` |
| 7 | 20 | `0x004D7FE4` |
| 2, 3, 5, 8 | 4, the [logo phase](../resource/bootup-phase-owners.md#phase-factory) | `0x004D7FB9` |

The last row may also request phase 1 or 2 at `0x004D7F90` before it returns.

STATIC. No direct call of `0x00565AA0` pushes a literal 13. The calls at
`0x006A7FEE`, `0x006A82A9` and `0x006A960F` pass a variable.
[Variable phase requests](#variable-phase-requests) traces them. None was seen
to pass 13.

INFERRED. `0x004D9260` runs at container startup, so `gamemode` 4 starts the
client in the patch phase and the default does not. Values 4 to 6 also select
the [`boot` sqwt root](../resource/sqwt-form-locale-resolution.md#the-sqwt-root),
and `0x004D9110` skips several elements for them, which fits a patcher mode of
the same program.

STATIC. Factory argument 8 also builds a `PhasePsnWaiting` that preloads
argument 13 ([preload queue](../resource/bootup-phase-owners.md#preload-queue)).
No request of phase 8 with a literal argument was found.

STATIC. `PatchPhase` slot 4 (`0x0087AC60`) ends by calling `0x0087AA60`. That
routine acts when the control state at `+0x48` is 0 or 8. It builds the two
repositories and, through `0x00879370`, moves the state to 1. The next tick
starts the check for the first repository.

## Variable phase requests

STATIC. `0x006A7FE0` is slot 3 of vtable `0x00FD1AA0`,
`Application::Main::Element::System::Phase::PhaseDemo`. It requests the phase
stored at `this+8` (`0x006A7FEE`). The constructor `0x006A7B40` stores that
dword from its second argument (`0x006A7B9B`). Its two callers are in the
phase factory.

| Factory argument | Call | Value stored at `+8` | Factory case that the value selects |
| ---: | --- | ---: | --- |
| 18 | `0x0055E376` | 16 (`0x0055E371`) | Case 16 calls `0x006A8650`, which stores the `PhaseInstall` vtable `0x00FD1E8C` |
| 22 | `0x0055E405` | 10 (`0x0055E400`) | Case 10 calls the `BootupManager` constructor `0x006B3210` |

STATIC. `0x006A8250`, slot 2 of the same vtable, calls `0x00ABD040`
(`0x006A827A`), `0x00ABD0C0` and `0x00ABD1C0`. It makes the request at
`0x006A82A9` with the same `this+8` value (`0x006A829B`) unless all three
return nonzero. Each helper takes the critical section at `0x01365B60`,
returns 0 when the pointer at `0x01365B58` is null and otherwise calls virtual
slot 6, 7 or 9 of that object. The pointer is the media player singleton that
[the registered media query](../resource/scene-frame-rate-setting.md#registered-media-query)
identifies from the assertion strings beside its writer `0x00ABD7DA`.

INFERRED. A demo phase leaves for its stored phase when one of the three
media player predicates is false. `UNKNOWN`: the names and roles of slots 6, 7
and 9.

STATIC. `0x006A9600(this, phase)` forwards its argument to the request
routine (`0x006A960F`). Its two callers are in `0x006B0220`, slot 2 of the
`BootupManager` vtable `0x00FD25E0`, which dispatches a queued command id
through the jump table at `0x006B25EC`.

| Command | Call | Phase passed |
| ---: | --- | --- |
| `0x39` | `0x006B2574` | Literal 21 (`0x006B2570`). Factory case 21 calls `0x006A6770`, which stores the `PhaseGame` vtable `0x00FD12CC` |
| `0x1F` | `0x006B148D` | The first dword of the command payload (`0x006B1482..0x006B148A`) |

STATIC. The list insert helper `0x006B43D0` has four callers, one in each of
the enqueue routines `0x006AE490`, `0x006AE530`, `0x006AE600` and `0x006AE6D0`.
No absolute dword in the file points at any of the four. Every relative call
of them passes a literal command id, and none passes `0x1F`. The single caller
of `0x006AE6D0` (`0x0088656C`) passes `0x0F`.

`UNKNOWN`: where command `0x1F` is queued and which phase its payload names. A
command id computed on a path not read here is not excluded.

INFERRED. Phase 13 is requested only through `gamemode` 4. This is a static
lower bound that rests on the command `0x1F` gap above.

## Arguments and config values

STATIC. The host and port are pointers in the image, not config reads:
`0x012D4F10` points to `ver01.ffxiv.com` (`0x0105042C`) and `0x012D4F0C` to
`54996` (`0x01050424`). The control constructor copies them to `+0x219C` and
`+0x21F0` (`0x0087969A..0x008796C5`).

STATIC. `0x0087A2F0` picks the repository names by byte `+0x31` of the config
object. Zero selects `ffxiv/win32/release/boot` and
`ffxiv/win32/release/game`. Nonzero selects `ffxiv/win32/latest/boot` and
`ffxiv/win32/latest/game`. The config constructor stores 0 (`0x004B86A7`). The
startup routine calls `0x004B6920`, which stores 1, when a `latest.txt` file is
beside the running executable
([the (LATEST) suffix](../resource/title-version-labels.md#the-latest-suffix)).

STATIC. `gamemode` is registered in the `SystemConfig` store at `0x004B937B`
as an integer from 0 to 8 with default 2
([startup rate notes](../resource/scene-frame-rate-setting.md)). The
[launch argument keys](lobby-launch-argument.md#keys-read) that `WinMain` reads
are `T`, `SESSION_ID` and `SERVER_UTC`, none of which names a mode.

STATIC. The record value at `+0x60` is written at six sites: the registrar
(`0x00443D32`), the reset `0x00443DA0` (`0x00443DC3`), the integer setter
`0x00443DD0` (`0x00443DEF`) and the three parsers by name (`0x0044435C`,
`0x00444606`, `0x00444B4A`). The setter has 66 relative calls and one tail
jump (`0x004F690D`).

| Setter sites | Group and key | Receiver |
| --- | --- | --- |
| Sites with a constant group | Groups 0, 1, 3, 5, 6 and 9, never 2 | Not needed |
| `0x00500C38`, `0x00504AD8`, `0x005084E9`, `0x00508527`, `0x00508729`, `0x00508772`, `0x00529037`, `0x0052DDBD` | From the 28-row table at `0x00F94D88`, which has no (2,8) row | `0x004D73C0`, the `GameConfig` at container `+0x17430` |
| `0x0075C99D` and the tail jump `0x004F690D` | Variable | `0x004D73C0` (`0x0075C985`, `0x004F6906`), the `GameConfig` |
| `0x004B6E7F`, `0x004B6E91`, `0x004B6EA3`, `0x004B6EB5` in `0x004B6E60` | Group `id >> 3`, keys `(id & 7) * 4` plus 0 to 3 | `[this+0xC]` of the caller `0x0066F240` |

STATIC. `0x004B6E60` is called only from `0x0066F2C5` and `0x0066F2DB` in
`0x0066F240`, the
[window position writer](../resource/window-position-persistence.md#writer).
That routine passes `[this+0xC]` as the receiver and `[this+0x10]` as the id.
The store at `0x0066EEAF` fills `+0xC` from `0x004D73D0`, which returns
container `+0x174C8`, the `UserConfig` store. Id 18 would give group 2, key 8,
but on that store and not on `SystemConfig`. `UNKNOWN`: whether another store
to `+0xC` exists. Only the one at `0x0066EEAF` was read.

INFERRED. No code in `ffxivgame.exe` sets `gamemode` to 4, so the request at
`0x004D9248` is not reached with phase 13 from this image's own state. The
reach of the parsers by name and of the reset is the one that
[socket kind selection](socket-kind-selection.md#who-can-change-key-48)
records for the same store. The `ffxivboot.exe` side of the mode is in
[boot-version-check-and-patch-list.md](boot-version-check-and-patch-list.md).

INFERRED. A client started by a launcher with session arguments keeps
`gamemode` 2 and makes no request to `ver01.ffxiv.com`. No skip switch apart
from `gamemode` was found on the startup path.

STATIC. The same registry defines `patch_info_url`, `patch_debug_install_dir`,
`patch_debug_use_test_cert`, `patch_debug_repository_boot`,
`patch_debug_repository_game`, `patch_news` and `patch_is_seeder_mode`. No read
of the two repository keys was found in the patch phase code, which takes its
names from the image as above.

## Request

STATIC. `0x00876FA0` creates a `VersionCheckImpl` (`0x00902FE0`) and starts it
through `0x009027C0` with the host, port, repository name, current version,
patch directory and the key object at config `+0x4D8`. The send routine
`0x00903420` formats this URL:

```text
http://ver01.ffxiv.com:54996/patch/vercheck/<repository>/<version>
```

So without `latest.txt` the two requests are these, in this order.

```text
GET /patch/vercheck/ffxiv/win32/release/boot/<boot.ver text>
GET /patch/vercheck/ffxiv/win32/release/game/<game.ver text>
```

STATIC. The verb is `GET` (`0x01067008`). Byte `+0x148` of the checker would
select `HEAD` (`0x0106721C`), and `0x009027C0` passes 0.

STATIC. `0x00876920` opens the repository's version file in `rt` mode and
reads one line with `0x009D26C2`, the CRT `fgets`, into a `0x2000` byte buffer.
A newline is kept, and no trim was seen between that buffer and the URL. A file
that does not open raises `0x9C41` and an empty text raises `0x9C42`. INFERRED:
the files are the `boot.ver` and `game.ver` of the install directory, which
`0x004BAFC0`
[also reads](../resource/title-version-labels.md#version-files).

STATIC. The checker sends through WinHTTP. `0x00D3CC10` calls
`WinHttpOpen` with the user agent `FINAL FANTASY XIV Patch Client`
(`0x010504F4`) and, because the proxy string is empty, access type 1, no
proxy. `0x00D40080` calls `WinHttpOpenRequest` with a null version, referrer
and accept list, and sets the secure flag only for the scheme `https`.
`0x00903420` calls `0x00D3FCD0` with no header string and no body. The import
table holds no `WinHttpAddRequestHeaders`.
The client object, its secure flag compare and its error codes are on
[sqex-http-client.md](sqex-http-client.md).

INFERRED. The request is HTTP without TLS, and it carries only the headers
WinHTTP adds by itself. `UNKNOWN`: that header list and the HTTP version on the
wire.

## Response

STATIC. The header callback `0x00902100` accepts status 200 and 204. For both
it requires four headers. A missing one raises `0x4FE0`.

| Header | Use |
| --- | --- |
| `X-Latest-Version` | Kept as text |
| `X-Protocol` | `0x009047B0`: the text after the last `.`, or the whole value without one, is lowercased. Equal to `torrent` gives 0, equal to `http` gives 1, else -1 |
| `X-Patch-Module` | `0x00905A60`: `ZiPatch` 0, `RTPatch` 1, `VcdPatch` 2, else -1 |
| `X-Info-Url` | Kept as text |

STATIC. After the transfer `0x00904600` raises `0x4FEA` for status 410
(`0x19A`) and `0x4FDF`, with the status, for any other status than 200 and 204.

### No patches

STATIC. A 204 parses no body. The result getter `0x00903B60` returns 1 when
the patch list has entries, 2 when it is empty and 3 after an error. State 2
(`0x0087A1A0`, table `0x0087A2E0`) takes value 2 to `0x008778F0`, which moves
to the next repository, reads its version and starts its check.

A 204 with the four headers above is therefore the smallest answer that moves
the control from the boot repository to the game repository (INFERRED that any
header values pass, since no comparison of them was found on this path).

STATIC. When the last repository has been passed, `0x008778F0` calls the
function object at `0x01351404`. Its initializer `0x00F1D3E0` binds
`0x00875EB0`, which returns false. On false the routine raises `0x9C54`
(`0x0087797D`). On true it moves to state 8. The xrefs to `0x01351404` are the
initializer, this read and the teardown `0x00F341B0`.

INFERRED. In this image the all-current result ends in the error dialog, not
in a continued boot.

STATIC. State 8 reaches `0x00875C70` (table `0x0087C2AC`), which sets byte
`+0x504` through `0x004D71F0`, the
[latch that stops the container updates](rapture-walk-gate-state.md#byte-0x504).

INFERRED. Even a finished patch phase ends the client rather than continuing
to the title screen. No server answer read here lets boot continue through
this phase.

### Patch list

STATIC. For status 200 the header callback also requires a nonempty
`Content-Location` and a `Content-Type` that holds `boundary`. The boundary is
`--` plus the text from 8 bytes past that word, after any space, `=` or tab,
up to CR LF. The body is written to the patch directory under the
`Content-Location` value, and each chunk must be written whole (`0x4FDD`).

STATIC. `0x00903DF0` reads that file back and walks its parts. Each part is
the boundary, CR LF, a header block and the data up to the next boundary. The
walk ends at a boundary followed by `--`.

| Part header | Use |
| --- | --- |
| `Content-Location` | File name under the patch directory. A part without it is skipped. The data is written to that file (`0x4FE1`, `0x4FE2`) |
| `X-Patch-Length` | Decimal length of a patch entry |
| `X-Signature` | Signature of a patch entry |

Only parts whose path gives 0 or 1 in the `X-Protocol` test (`0x009047B0`)
become patch entries. Each of those must carry both `X-Patch-Length` and
`X-Signature` (`0x4FE0`). A body that does not follow the framing raises
`0x4FE3`.

### Signature check

STATIC. The completion routine `0x00904600` is slot 2 of vtable `0x010671F8`,
`Component::Patch::VersionCheckImpl`. For status 200 a nonzero byte `+0x148`
skips the body checks (`0x00904695`). Otherwise the splitter `0x00903DF0` runs
(`0x009046A0`, false raises `0x4FE4`) and then `0x00901C10` (`0x009046B2`,
false raises `0x4FEC` at `0x009046BB`). Status 204 runs neither.

STATIC. `0x00901C10` returns 1 without a check when the key pointer at
`+0x144` is null (`0x00901C4F`) or the entry vector at `+0x21D0`, stride
`0xF0`, is empty. For each entry it does three things.

1. It decodes the `X-Signature` text (`0x01067240`), kept at entry `+0x60`,
   through `0x0045A920` and `0x0045A590`.
2. It digests the entry file into 20 bytes with `0x00454560`. False raises
   `0x4FEB` and the routine returns 0.
3. It calls `0x0045B4C0(key, digest, 0x14, signature, length)` through the
   thunk `0x00D40C30`. A nonzero result is raised as the error code
   (`0x00901D7D`) and the routine returns 0.

STATIC. The decoder `0x0045A590` accepts a byte that passes the CRT character
test with mask `0x107`, or that is `-`, `_`, `+` or `/`. It stops at `=`, at
any other byte or at the end of the length. Letters map through the 52-byte
table at `0x01267238` to 0 to 51 and digits through the table at `0x0126726C`
to 52 to 61. `-` and `+` give 62. `_` and `/` give 63. Four accepted
characters emit three bytes, and a partial last group is filled with zero and
decoded (`0x0045A735`). Padding is not validated. The same routine decodes the
[lobby appearance string](lobby-character-appearance-string.md).

STATIC. The digest routine `0x00454560` opens the entry file in `rb` mode
(`0x00F676EC`) and reads up to `0x800` bytes at a time. An open failure
returns 0. Its context initializer `0x0045AD20` (`0x004545B0`) stores
`0x67452301`, `0xEFCDAB89`, `0x98BADCFE`, `0x10325476` and `0xC3D2E1F0`.

STATIC. `0x0045B4C0` takes its method from `0x0045D650` (`0x0045B53B`), which
returns the structure at `0x00F68970`. That structure begins with the dwords
4, 8, `0x10` and 0. Its init pointer `0x004744D0` leads to `0x0048AA90`, which
loads only the first four words above. Its block size is `0x40` and its
context size `0x60`. The string `.\crypto\evp\p_sign.c` follows it.

| Result of `0x0045B4C0` | Condition |
| --- | --- |
| 0 | The final verify `0x0045D490` returns a positive value |
| `0x28A6` | The final verify returns 0 (`0x0045B58B..0x0045B59B`) |
| `0x28A5` | The preset (`0x0045B4CD`). Kept when the holder at key `+4` is null (`0x0045B503`), when `0x00458A60` returns 0 because the holder is empty, when the key size is not positive, when the setup `0x0045CF20` or the update `0x0045D0D0` does not return 1, or when the final verify is negative |

INFERRED. The signature text is base64 in either the standard or the URL-safe
alphabet, also mixed, with or without padding. The file digest is SHA-1. The
method structure is an EVP-style MD5 descriptor, so the verify runs over the
MD5 of the 20-byte file digest. The padding and DigestInfo handling inside the
final verify were not read. The same shapes are recorded for `ffxivboot.exe` in
[its signature check](boot-version-check-and-patch-list.md#signature-check).

### Key object

STATIC. `0x00876FA0` calls `0x004B6C50` (`0x00877063`), which returns the
address of config `+0x4D8`, and passes it to `0x009027C0` (`0x0087709C`).
`0x00901FA0` stores it at checker `+0x144` (`0x00902077`) and stores 0 in byte
`+0x148` (`0x0090207D`). The pointer is the address of a member, so it is
never null.

STATIC. The object at config `+0x4D8` has vtable `0x00F6738C`,
`Sqex::Crypt::Cert`.

| Step | Routine | Callers |
| --- | --- | --- |
| Construct | `0x0044C710` allocates a 4-byte holder and clears its pointer (`0x004589A0`) | `0x004B8778` in the `SystemConfig` constructor |
| Destroy | `0x0044C7F0` | `0x00403A56`, slot 0 `0x0044C870` and an unwind jump at `0x00E58ECF` |
| Load | Slot 1 `0x0044C790` calls `0x004589E0(data, length)`, which frees any earlier object and parses with the item at `0x00F67B30`, whose name is `X509` (`0x00F67968`) | On this object only `0x004BB3BD` in `0x004BB380`, which has no relative caller and no absolute dword |

STATIC. The resource directory holds `BINARY` ids 110 to 114. Each begins with
`PEX` and a NUL, and none holds the bytes `30 82` of a DER sequence header.
`0x00441720` loads them (`0x004417DE`) and checks that tag (`0x0044185B`). A
search of the whole file finds no PEM header, no copy of the 792-byte
`ffxivboot.exe` certificate or of its first 32 bytes, and none of the strings
`ssl.square-enix.com`, `ca.square-enix.com` and `netadm@square-enix.com` in
ASCII or UTF-16. The DER certificates in the file all lie in the Authenticode
security directory at file offset `0xF40000`, outside the mapped image.

INFERRED. Nothing in this image loads a certificate into the key object, so
its holder stays empty. A 200 answer that yields at least one `torrent` or
`http` entry then fails with `0x28A5` in `0x00901C10` and `0x4FEC` in the
completion routine. A 204, or a 200 list with no such part, never reaches the
verify. No run confirmed this. A compressed or obfuscated certificate is not
excluded, and the `PEX` resources were not decompressed.

## Torrent step

STATIC. When the patch list has entries, the control runs a disk space check
(`0x00877200`) and then `0x008797C0`. With protocol 0 it runs UPnP port mapping
(state 3) and a torrent download (`0x00877D60`, state 4), then applies the
files (state 6). With another protocol `0x008797C0` moves straight to state 3
(`0x00879825`, `0x00879BD4`), `0x00877CB0` returns 0 instead of a downloader,
and `0x00877D60` reads a vtable through that null pointer (`0x00877FDB`).

INFERRED. This image faults on a patch list unless `X-Protocol` gives 0. A
server that reports no patches needs none of this.

## Marker file

STATIC. `0x00876360(source, out)` appends `.updating` (`0x010506DC`, through
the pointer at `0x012D4F34`, read only at `0x0087638E`) to a copy of the
source string with no separator. Its three callers are the helpers below. Each
is called with repository `+0x2D8`, which the repository constructor
`0x00879C30` fills with the directory, `/` and the version file name
(`0x00879E41..0x00879E7E`).

| Helper | Behaviour |
| --- | --- |
| Create `0x00876420` | Tests the marker path with `0x004531C0`, a `GetFileAttributesW` test that is true for an existing file that is not a directory. An existing marker returns 0. Otherwise it opens the path in `wb` mode (`0x01050700`) through `0x00453C00`. An open failure returns 0. Success closes the stream with nothing written (`0x0087650C`) and returns 1. |
| Remove `0x00876540` | An absent marker returns 0. Otherwise it calls `0x00454020(path, 1, 0)` (`0x008765C0`), which calls `DeleteFileW`, clears the read-only attribute when the file is still present and calls `DeleteFileW` once more. On failure the loop at `0x008765D2` returns 1 when the file is gone, returns 0 when its counter passes 10, and otherwise sleeps 100 ms and tries again. |
| Exists `0x00876640` | Reports whether the marker exists. |

The marker is an empty file. The helpers match the
[`ffxivupdater.exe` marker routines](../resource/updater-apply-steps.md#marker-file).

STATIC. The create helper has one caller, `0x008779DC` in the apply start
`0x008779A0`. That routine reads config byte `+0x30` through `0x004B6980`
(`0x008779A8`).

- Zero jumps to `0x00877BE9`, calls the function object at `0x0135140C` and
  does not touch the marker.
- Nonzero creates the marker for the current repository. When the create
  returns 0 the exists helper runs on the same path (`0x00877A0F`), and
  `0x9C4E` is raised (`0x00877A20`) only when the marker is also absent. An
  existing marker is accepted. The routine later calls `0x009071C0`
  (`0x00877B82`) and raises `0x9C4F` after it (`0x00877B94`).

`0x008779A0` is called from `0x00878168`, in the state 5 handler `0x00878050`
of jump table `0x0087C37C`, and from the resume branch at `0x0087BBA7`.

STATIC. The remove helper has one caller, `0x00878433` in the state 6 tick
`0x008781D0`. It is reached only with config byte `+0x30` nonzero
(`0x008781FC`), when the applier at `this+0x2244` is no longer busy, the
result query `0x00905920` returned true and its out byte is nonzero
(`0x00878385`). A 0 return raises `0x9C52` (`0x00878444`). Otherwise the
routine either calls the function object at `0x013513FC` and raises `0x9C53`
on false (`0x0087847C`), or moves to the next repository through `0x008778F0`.

STATIC. `0x004B6980` returns config byte `+0x30`. Its two callers are the two
sites above. The byte is written by the `SystemConfig` constructor, which
stores 1 (`0x004B86A3`), and by the setter `0x004B6970`, which has no relative
caller and no absolute dword.

STATIC. `0x0087A540(config)` builds the repositories with `0x0087A2F0`
(`0x0087A583`), calls the exists helper on the first repository's marker path
(`0x0087A5B3`), destroys the repositories and returns that byte. The first
repository is the boot one. Neither a relative call or jump nor an absolute
dword targets `0x0087A540`.

STATIC. Control byte `+0x54` is cleared by the constructor (`0x0087960F`) and
set to 1 only at `0x0087C026` in `0x0087BF10`. That routine requires control
state 0 or 8, rebuilds the repositories (`0x0087BFE0`), sets the byte and
calls `0x0087BB20` (`0x0087C031`). `0x0087BB20` reads the version file through
`0x00876920` and tests the byte (`0x0087BB4C`).

| Byte `+0x54` | Path in `0x0087BB20` |
| --- | --- |
| 0 | Calls `0x00D3CC10` and jumps to the version check start `0x00876FA0` |
| Nonzero | Makes no request. Reloads the saved patch list with `0x0087B880(repository +0x230, repository +0x178)` (`0x0087BB99`), which opens the list file in `rt` mode and parses its lines into the entry list. On success it calls the apply start (`0x0087BBA7`) and clears the byte (`0x0087BBAC`) |

No relative call or jump and no absolute dword targets `0x0087BF10`, and it is
in no cataloged vtable.

INFERRED. The marker names are `boot.ver.updating` and `game.ver.updating`
beside the version files. Byte `+0x30` stays 1 in this image, so the apply
start takes the branch that creates the marker, and a successful apply step
removes it. A marker left by an interrupted apply would select the resume path
that applies the saved list with no new version request. The probe
`0x0087A540` and the resume entry `0x0087BF10` are linked but unreferenced
here, so no startup path of this image was found to read the marker.

## Failure dialogs

STATIC. A raised error moves the control to state 7. The phase then shows a
dialog from `\system\bootup\patch\PatchDialog_Btn1Btn2.form` with a text id.
`0x0087BBC0` uses 11000 unless a routine queued another one. `UNKNOWN`: the
text of these ids.

| Text id | Queued by | Condition read |
| ---: | --- | --- |
| 11013 | `0x0087C080` | `0x00454880` returns 5, 6 or 12 before the check |
| 11014 | `0x008760A0` | Error `0x4FE4`, `0x4FE5` or `0x4FEC`, and any error that no other branch of this routine takes |
| 11018 | `0x008760A0` | Error `0x4FDC`, `0x4FDD`, `0x4FDE` or `0x4FE9` |
| 11023 | `0x008760A0` | Error `0x4FE7` |
| 11021 | `0x008760A0` | Error `0x2724` |
| 11024 | `0x008760A0` | Error `0x2723` |
| 11028 | `0x008760A0` | Error `0x4FEA`, the 410 answer |
| 11031 | `0x00877200` | The free space check fails |
| 11034, 11035 | `0x008779A0` | Apply step failures through the function object `0x0135140C`, taken when config byte `+0x30` is 0. The constructor stores 1 (`0x004B86A3`) |
| 11030, 11038, 11036, 11019, 11015 | `0x00876170` | Torrent step errors: `0x5012`, `0x5013`, `0x29D7`, the code list at `0x010508A4`, and any other |
| 11033, 11036, 11020, 11022, 11039 | `0x00876200` | Errors `0x504D`, `0x29D7`, `0x508A`, `0x502C` and one code range after the apply step |

Request errors of the checker itself are `0x4FD8` to `0x4FEC`. A start that
`0x009027C0` refuses raises `0x9C40`.

STATIC. These codes are raised by the routines traced in
[Signature check](#signature-check) and [Marker file](#marker-file).

| Code | Raised at | Condition |
| --- | --- | --- |
| `0x4FEB` | `0x00901C10` | The entry file digest fails |
| `0x28A5` | `0x00901D7D` | No key is loaded, or the verify setup fails |
| `0x28A6` | `0x00901D7D` | The final verify returns 0 |
| `0x4FEC` | `0x009046BB` | `0x00901C10` returned 0, after one of the three codes above |
| `0x9C4E` | `0x00877A20` | The marker could not be created and does not exist |
| `0x9C4F` | `0x00877B94` | After the call of `0x009071C0` in the apply start. The tested condition was not read |
| `0x9C52` | `0x00878444` | The marker could not be removed |
| `0x9C53` | `0x0087847C` | The function object at `0x013513FC` returned false |

The phase is separate from lobby row 13101, which asks for a relaunch after a
[lobby version reply](lobby-reply-error-classification.md#dialog-result-destinations).

## Consequences for a server or client implementation

These follow from the static reading only.

- A client started with session arguments keeps `gamemode` 2. No request to
  `ver01.ffxiv.com:54996` is expected from `ffxivgame.exe` itself, and nothing
  in the image was found to change that.
- If the phase did run, a 204 with the four `X-` headers is the only answer
  read here that avoids the signature check, the torrent step and the marker.
- A 200 patch list with a `torrent` or `http` part cannot pass in this image
  as read. The key object is never loaded, so the verify returns `0x28A5` and
  the phase shows the dialog for `0x4FEC`.
- A signed patch list for a client that does hold the key carries, per entry,
  an `X-Signature` part header in base64. The client compares it against the
  digest of the saved part file, not of a patch payload.
- A reimplemented patcher that wants the same on-disk contract writes an empty
  `<version file>.updating` before the apply and deletes it after a successful
  apply, with up to 11 delete attempts 100 ms apart.

## Open

- Which program ran `gamemode` 4 in this executable. The `ffxivboot.exe`
  side is in
  [boot-version-check-and-patch-list.md](boot-version-check-and-patch-list.md).
- The queue site and payload of BootupManager command `0x1F`.
- The roles of media player slots 6, 7 and 9.
- Whether a store to `WindowPositionConfig` `+0xC` other than `0x0066EEAF`
  exists.
- The condition tested before `0x9C4F`, and the padding and DigestInfo
  handling of the final verify.
- Whether a compressed or obfuscated certificate is in the image. The `PEX`
  resources were not decompressed.
- The request headers WinHTTP adds.
- What a 54996 server returned on retail. No capture was read.

The `ffxivboot.exe` copy of this check, which sets `gamemode` to 4 and holds
the signature key, is described in
[boot-version-check-and-patch-list.md](boot-version-check-and-patch-list.md).
