# In-game patch phase and version check

`ffxivgame.exe` holds a bootup patch phase with its own HTTP version check
against `ver01.ffxiv.com:54996`. The startup path requests the phase only when
the `SystemConfig` integer `gamemode` is 4. Its registered default is 2, and no
launch argument or writer that sets 4 was found. The check is a `GET` with no
added headers or body. A `204` with four `X-` headers is the answer with no
patches. When both repositories answer that way, the static bytes raise error
`0x9C54` and do not reach the done state.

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
it. Decompiled views were used to follow branches. Relative calls and jumps
were also searched in the raw `.text` bytes. Class names are the RTTI names in
[`config/ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json).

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
`0x006A7FEE`, `0x006A82A9` and `0x006A960F` pass a variable. `UNKNOWN`: the
values those three pass.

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
are `T`, `SESSION_ID` and `SERVER_UTC`, none of which names a mode. A scan of
the relative calls of the integer setter `0x00443DD0` found no literal group 2,
key 8. `UNKNOWN`: whether the shared config parser `0x004448E0` or a computed
setter call changes the value in a session.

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

STATIC. When the checker holds a key object (`+0x144`), `0x00901C10` then
digests each entry file into 20 bytes and checks it against the entry signature
with that object (`0x0045B4C0`). INFERRED: the
digest is SHA-1. `UNKNOWN`: the signature encoding and the key.

## Torrent step

STATIC. When the patch list has entries, the control runs a disk space check
(`0x00877200`) and then `0x008797C0`. With protocol 0 it runs UPnP port mapping
(state 3) and a torrent download (`0x00877D60`, state 4), then applies the
files (state 6). With another protocol `0x008797C0` moves straight to state 3
(`0x00879825`, `0x00879BD4`), `0x00877CB0` returns 0 instead of a downloader,
and `0x00877D60` reads a vtable through that null pointer (`0x00877FDB`).

INFERRED. This image faults on a patch list unless `X-Protocol` gives 0. A
server that reports no patches needs none of this.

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

The phase is separate from lobby row 13101, which asks for a relaunch after a
[lobby version reply](lobby-reply-error-classification.md#dialog-result-destinations).

## Open

- Whether anything sets `gamemode` to 4, and which program ran this mode.
- The values of the three variable phase requests.
- The writer and reader of the `<version file>.updating` marker that resumes
  an interrupted apply (`0x00876360`, `0x00876420`, `0x00876640`). The
  marker handling in `ffxivupdater.exe` is in
  [updater-apply-steps.md](../resource/updater-apply-steps.md).
- The signature format and key, and the request headers WinHTTP adds.
- What a 54996 server returned on retail. No capture was read.

The `ffxivboot.exe` copy of this check, which sets `gamemode` to 4 and holds
the signature key, is described in
[boot-version-check-and-patch-list.md](boot-version-check-and-patch-list.md).
