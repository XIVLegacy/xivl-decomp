# Boot version check and patch list

Retail 1.23b `ffxivboot.exe` is the program that runs the patch version check
before the game starts. It reads `boot.ver` and `game.ver`, sends one `GET` per
repository to `ver01.ffxiv.com:54996`, and reads the answer as either "no
patches" or a signed multipart patch list. With no patches for both
repositories it starts `ffxivlogin.exe`. With patches it downloads them and
starts a copy of `ffxivupdater.exe`.

The same checker code is linked into `ffxivgame.exe`. That copy is described in
[ingame-patch-version-check.md](ingame-patch-version-check.md). This page
covers the launcher side: the mode switch, the files read, the exact request,
the accepted response shapes, the signature check and the two follow-up
programs.

## Input and method

The input is `ffxivboot.exe`, 12961112 bytes, PE32 image base `0x00400000`,
SHA-256 `6a18533d4c3b296ccdedd84c81a3eb99ae5ddb47c3416de60e3414983783efef`
([install binaries](../resource/pe-layout.md)). Addresses are VAs in that
image, not in `ffxivgame.exe`.

Capstone 5.0.7 decoded the x86-32 instructions. Each VA was mapped to a file
offset through the PE section table. Strings, pointer tables, jump tables, the
import table and the resource directory were read from the file bytes.
Absence claims come from raw string scans, direct-call scans and displacement
scans over `.text`. They are static lower bounds.

Every result here is static. The program was not run and no traffic was
captured. Each paragraph is marked as an observation, an inference or an
unknown.

## Static evidence

### Mode and bound routines

Observation. The startup routine `0x00403290` pushes 4, 8 and 1 at
`0x004037D1..0x004037D5` and calls the integer setter `0x00444F10` at
`0x004037E0`. That sets `SystemConfig` integer group 1, key 8 to 4. The
registry builder registers the name `gamemode` (`0x00D65B20`) for group 1, key
8 at `0x004AEAE8..0x004AEB09` with a pushed default of 2.

Observation. At `0x004037E5..0x004037E8` startup calls `0x004ADE70`, which
stores its byte argument at config `+0x30`. The argument register was zeroed at
`0x004032EA`, so config byte `+0x30` becomes 0. The config constructor stores 1
there (`0x004AE137`).

Observation. Config byte `+0x31` is set to 1 only by `0x004ADE20`. Startup
calls it at `0x00403421` when `0x00404CF0` finds a `latest.txt` file in a
directory startup supplies.

Observation. Startup binds two function objects.

| Object | Vtable | Bound routine | Role on this page |
| --- | --- | --- | --- |
| `0x0104F438` | `0x00D2CDE0` | `0x00401FA0` (`0x004032DD..0x00403339`) | Called when every repository reports no patches |
| `0x0104F440` | `0x00D2CDEC` | `0x00402660` (`0x00403339..0x00403387`) | Called after a patch download |

### Repositories and version files

Observation. `0x004B3680` reads config byte `+0x31` through `0x004ADE10`
(`0x004B3750`) and builds two repository objects of `0x338` bytes with
`0x004B0AE0(config, name, listName, verName)`. They are pushed in this order.

| Order | Name pointer, byte `+0x31` zero | Name pointer, byte `+0x31` nonzero | List file | Version file | Call |
| ---: | --- | --- | --- | --- | --- |
| 1 | `[0x00FBC370]` `ffxiv/win32/release/boot` | `[0x00FBC378]` `ffxiv/win32/latest/boot` | `downloaded_boot_patch.list` | `boot.ver` | `0x004B3797..0x004B37A9` |
| 2 | `[0x00FBC374]` `ffxiv/win32/release/game` | `[0x00FBC37C]` `ffxiv/win32/latest/game` | `downloaded_game_patch.list` | `game.ver` | `0x004B3829..0x004B383F` |

Observation. The repository constructor fills these fields.

| Offset | Content |
| --- | --- |
| `+0x00` | Repository name |
| `+0x54` | Version text, filled by the reader below |
| `+0x188` | Store directory, a copy of config `+0xF0`. Startup sets that to a base directory plus `\downloads` (`0x00403547..0x00403562`) |
| `+0x1DC` | Install directory, string config group 6, key 2, `platform_install_path` |
| `+0x230` | `[+0x188]` + `/` + list file name |
| `+0x284` | `[+0x188]` + `/patch_store` |
| `+0x2D8` | `[+0x1DC]` + `/` + version file name |

Observation. A raw scan of the image finds no `patch.ver` string, narrow or
UTF-16LE.

Observation. `0x004B0880` opens the path at repository `+0x2D8` in mode `rt`
(`0x00D663E8`) through `0x0044E0E0` (`0x004B08C7..0x004B08E4`). An open failure
records `0x9C41` (`0x004B08ED`). It reads one line into a `0x2000` byte buffer
through the CRT routine `0x00909DC0` (`0x004B0926..0x004B092C`) and assigns it
to the string at repository `+0x54` (`0x004B0940`). This function does not trim
the line. An empty text records `0x9C42` (`0x004B094E..0x004B0956`).

Observation. The `boot.ver` and `game.ver` of the analysed install are 15
bytes each with no newline: `2010.09.18.0000` and `2012.09.19.0001`.

### Request

Observation. The patch control constructor copies two compiled-in pointers:
`[0x00FBC36C]`, `ver01.ffxiv.com`, into control `+0x2198` (`0x004B35A4`) and
`[0x00FBC368]`, `54996`, into control `+0x21EC` (`0x004B35C1`). It builds the
session settings with the agent text `FINAL FANTASY XIV Patch Client`
(`0x00D664CC`) and an empty proxy string (`0x004B3572..0x004B3587`). No config
override of the host or port was found in `0x004B1000..0x004B5000`.

Observation. `0x004B17F0` reads the version file (`0x004B1837`) and calls
`0x0077A780(host, port, repository name, version text, store directory, key
object at config +0x388)` at `0x004B18DE..0x004B1918`. A failure records
`0x9C40`. Success moves the control to state 2.

Observation. `0x0077B4E0` appends these pieces in order
(`0x0077B5A2..0x0077B600`).

| Order | Piece | Source |
| ---: | --- | --- |
| 1 | `http://` | `0x00E08EBC` |
| 2 | host | checker `+0x48` |
| 3 | `:` | `0x00D41E24` |
| 4 | port | checker `+0x64` |
| 5 | `/patch/vercheck/` | `0x00E08EA8` |
| 6 | repository name | checker `+0x80` |
| 7 | `/` | `0x00D41E28` |
| 8 | version text | checker `+0xD4` |

Observation. The verb is `HEAD` (`0x00E08EA0`) when checker byte `+0x148` is
nonzero and `GET` (`0x00E08E9C`) otherwise (`0x0077B622..0x0077B634`). The only
direct caller of the routine that fills that byte, `0x0077A780`, pushes 0 for
it (`0x0077A78F`).

Observation. The WinHTTP calls and their arguments are these.

| Call | Arguments | Site |
| --- | --- | --- |
| `WinHttpOpen` | agent, access type 1, null proxy, null bypass, flags `0x10000000`. A nonempty proxy string selects access type 3 instead | `0x00BE3F95..0x00BE3F9F` |
| `WinHttpConnect` | session, host, port as `atoi` of the port text truncated to 16 bits, 0 | `0x00BE3D56..0x00BE3D5D` |
| `WinHttpOpenRequest` | verb, path, null version, null referrer, null accept types, flags. The flags are `0x00800000` only when the scheme pointer equals the address of the literal `https` (`0x00EC8260`), else 0 | `0x00BED2C1..0x00BED2C8` |
| `WinHttpSendRequest` | null headers, header length 0, null optional data, lengths 0 and 0, context | `0x00BECE40..0x00BECE4D` |

Observation. The image names twelve WinHTTP functions: `WinHttpOpen`,
`WinHttpConnect`, `WinHttpOpenRequest`, `WinHttpSendRequest`,
`WinHttpReceiveResponse`, `WinHttpQueryHeaders`, `WinHttpQueryDataAvailable`,
`WinHttpReadData`, `WinHttpWriteData`, `WinHttpSetOption`,
`WinHttpSetStatusCallback` and `WinHttpCloseHandle`. `WinHttpAddRequestHeaders`
is absent. The client code adds no request header and sends no body.

### Raw header parsing

Observation. `0x00BEC100` calls `WinHttpQueryHeaders` with info level `0x16`,
the raw header text with CR LF line ends, once for the size
(`0x00BEC137..0x00BEC146`) and once for the data (`0x00BEC192..0x00BEC1A7`).
The consumer at `0x00BEC9FD` converts the text to narrow characters, then runs
the client's own parsers on it.

| Step | Routine | Failure code |
| --- | --- | --- |
| Converted text is empty | `0x00BEC9FD` | `0x2715` |
| Status line | `0x00BEE650` | `0x2716` |
| Header block, from just past the first CR LF | `0x00BEE140` | `0x2717` |
| Listener vtable slot 1 | `0x00BECA98..0x00BECAA3` | set by the listener |

Observation. The status line parser needs the form
`<proto>/<major>.<minor> SP <code> SP <reason> CR LF`. Every delimiter must be
found before the line end, so the space after the code is required. The reason
may be empty.

Observation. The header block must end in CR LF CR LF. Each line is a name up
to `:`, then spaces and tabs are skipped, then the value runs to CR. The pairs
go into a `std::map`. The by-name lookup `0x00BEDC70` uses a bytewise string
compare (`0x0044A060` to `0x00448610`), so names are case sensitive and exact.
The indexed lookup `0x00BEDD70` uses the name table at `0x0103EE10`, where
index `0x17` is `Content-Location` and index `0x1A` is `Content-Type`.

### Response headers

Observation. The header callback `0x0077A320` stores the status code at
checker `+0x21CC` (`0x0077A385..0x0077A38F`). For 200 and 204 it requires four
headers by exact name. A missing one throws `0x4FE0` (`0x0077A415`). Only
presence is checked. For any other status it reads no header and returns 1.

| Header | Stored at | Processing |
| --- | --- | --- |
| `X-Latest-Version` | checker `+0x21E0` | Kept as text |
| `X-Protocol` | checker `+0x21FC` | `0x0077C5B0`: the text after the `.` delimiter, or the whole value when that is empty, is lowercased (`0x0077C620`). `torrent` gives 0, `http` gives 1, anything else -1 |
| `X-Patch-Module` | checker `+0x2200` | `0x0077DA10`: case-sensitive whole-string compare. `ZiPatch` 0, `RTPatch` 1, `VcdPatch` 2, anything else -1 |
| `X-Info-Url` | checker `+0x2204` | Kept as text |

Observation. A -1 result from either mapper raises no error in the header
callback.

Observation. The `X-` header names in the image are `X-Latest-Version`,
`X-Protocol`, `X-Patch-Module`, `X-Info-Url`, `X-Signature` and
`X-Patch-Length`. A raw scan finds no `X-Repository` string.

Observation. For status 204 the callback returns 1 with no body setup.

Observation. For status 200 with the `HEAD` byte clear (`0x0077A4BD`) the
callback adds these requirements.

| Requirement | Detail | Failure |
| --- | --- | --- |
| `Content-Location` present and not empty | Body file path = store directory (checker `+0xF0`) + `/` + value, kept at checker `+0x14C` | `0x4FE0` |
| Parent directory of that path | Created when missing | `0x4FE9` |
| Body file | Opened `wb` | `0x4FDC` |
| `Content-Type` present | The compare with `multipart/mixed` runs only on the path where the header is absent, so that text is not enforced when the header exists | |
| `Content-Type` holds `boundary` | The token starts at the first character after that word that is not a space, `=` or tab. It runs to CR LF or the end of the value. The stored delimiter is `--` + token at checker `+0x21B0` (`0x0077A6B3..0x0077A6EB`) | |

Observation. The token code strips no quotes and does not stop at `;`.

Observation. The data callback `0x00779840` writes each received chunk to the
body file. A short write throws `0x4FDD`.

### Completion by status

Observation. The completion routine `0x0077C2E0` branches on checker `+0x21CC`
at `0x0077C370`.

| Status | Action | Site |
| ---: | --- | --- |
| 200 | With the `HEAD` byte clear: list parser `0x0077BCF0` (false throws `0x4FE4`), then signature check `0x00779E30` (false throws `0x4FEC`) | `0x0077C37D` |
| 204 | Nothing extra | `0x0077C382` |
| 410 | Throws `0x4FEA` | `0x0077C389`, `0x0077C39B` |
| other | `0x0044BB10(0x4FDF, status)` records the status value through `0x0044B480` and throws `0x4FDF` through `0x0044B510`. The call at `0x0044BB55` is followed by `int3` and does not return | `0x0077C38B..0x0077C391` |

Earlier transfer failures throw `0x4FE5` or `0x4FE7`. The success tail moves
the checker state from 5 to 6 and returns 1.

### Patch list body

Observation. `0x0077BCF0` reopens the saved body `rb` and reads it whole. A
short read throws `0x4FDE`. It then walks the parts.

- The file must begin with the stored delimiter. No preamble is accepted.
- Each part is the delimiter, CR LF, a header block parsed by `0x00BEE140`
  (which needs CR LF CR LF), then data.
- The data runs to the next occurrence of the delimiter. No CR LF is stripped,
  so a CR LF placed before the delimiter is part of the data.
- A delimiter followed by `--` ends the walk.
- A framing failure throws `0x4FE3`.

Observation. Part headers are used as follows.

| Part header | Use | Failure |
| --- | --- | --- |
| `Content-Location` (index `0x17`) | A part without it is skipped. Otherwise the data is written `wb` to store directory + `/` + value | `0x4FE1` open, `0x4FE2` short write |
| `X-Patch-Length` | Required when `0x0077C5B0` of the `Content-Location` gives 0 or 1, which is an extension of `torrent` or `http`. Parsed base 10 to 64 bits (`0x0090E853`) | `0x4FE0` when missing |
| `X-Signature` | Required for the same parts. Kept as text | `0x4FE0` when missing |

Each such part appends an entry of path, length and signature text to a vector
at checker `+0x21D0` with a stride of `0xF0` bytes.

### Signature check

Observation. `0x00779E30` is called only from the completion routine at
`0x0077C3C3`. It returns success without checking when the key object pointer
at checker `+0x144` is null or when there are no entries. For each entry it
does three things.

1. It decodes the signature text at entry `+0x60` through `0x00453B70` and
   `0x004537E0`. The decoder accepts letters, digits, `-`, `_`, `+` and `/`
   and stops at `=`.
2. It computes a 20-byte digest of the entry's saved part file with
   `0x0044EA40`, which opens the file `rb` and reads `0x800` bytes at a time.
   An open failure records `0x4FEB`. The digest init `0x00454060`, called at
   `0x0044EA90`, loads `67452301`, `EFCDAB89`, `98BADCFE`, `10325476` and
   `C3D2E1F0`.
3. It calls `0x004547B0(key, digest, 0x14, signature, length)` through the
   thunk `0x00BEDBC0` (`0x00779F21..0x00779F35`). That routine returns 0 when
   the final verify is positive, `0x28A6` when the final verify returns 0 and
   `0x28A5` on a missing key or a setup failure. Any nonzero result fails the
   check.

Observation. The file that is digested is the saved `.torrent` or `.http`
part, not a patch payload.

Observation. The method structure used by `0x004547B0` is at `0x00D41288` and
begins with the dwords 4, 8 and 16.

Observation. Startup loads resource type `BINARY`, id `0x6F`, through
`0x00405A10` (`0x00403597..0x0040359A`) and hands it to the object at config
`+0x388` through `0x004B0780` (`0x0040365A`). Resource `BINARY/111` is 792
bytes at VA `0x0108F2F0` with SHA-256
`4a267fe8f1125746718a8d2dac2a8972513920b2db414a7b84ed1473064ee243`. Parsed as
DER it is an X.509 certificate.

| Field | Value |
| --- | --- |
| Serial | 1 |
| Signature algorithm | sha1WithRSAEncryption |
| Issuer | CN=ca.square-enix.com |
| Subject | C=JP, ST=Tokyo, O=SQUARE ENIX CO., LTD., OU=SQEX, CN=ssl.square-enix.com |
| Validity | 2010-02-05 09:40:57 to 2029-10-23 09:40:57 GMT |
| Public key | RSA 1024-bit, exponent 65537 |

### Result and dispatch

Observation. The getter `0x0077BA60` fills the repository result at repository
`+0xA8`.

| Result offset | Content |
| --- | --- |
| `+0x00` | Protocol value |
| `+0x08` | 64-bit sum of the entry lengths |
| `+0x10` | Patch module value |
| `+0x14` | `X-Info-Url` text |
| `+0x68` | `X-Latest-Version` text |
| `+0xBC` | Entry vector |

Observation. Its out value is 0 when the checker is not ready, 1 with entries,
2 with no entries and 3 when checker `+0x2230` holds a stored error. The
handler `0x004B4120` calls it at `0x004B41B4` (false records `0x9C43`) and
dispatches through the jump table at `0x004B4260`.

| Value | Target | Action |
| ---: | --- | --- |
| 0 | `0x004B41FF` | Records `0x9C45` |
| 1 | `0x004B41DE` | `0x004B1A70` (failure records `0x9C5B`), then the download start `0x004B3CF0` |
| 2 | `0x004B41F4` | `0x004B1E30` |
| 3 | `0x004B420C` | Error handler `0x004B1570` |
| above 3 | | Records `0x9C46` |

Observation. No comparison of the local version text with `X-Latest-Version`
is on this path. The empty entry list alone selects value 2.

### No patches

Observation. `0x004B1E30` advances the repository iterator (`0x004B1E4E`).
When another repository remains it jumps to `0x004B17F0` for it. At the end it
calls vtable slot 1 of the function object at `0x0104F438`
(`0x004B1E83..0x004B1E8E`), which is `0x00401FA0`. A false return records
`0x9C54`. A true return jumps to `0x004B17B0`, which closes the HTTP session
(`0x00BE45B0`) and sets control state 8.

Observation. `0x00401FA0` takes its own module path with
`GetModuleFileNameW`. It builds module directory + `[0x00FB82E8]`
(`ffxivlogin.exe`) and module directory + `[0x00FB82E4]` (`ffxivgame.exe`). It
creates the directory at config `+0x1EC`, a base directory plus `\login`, with
`CreateDirectoryW`. A path longer than `0xF8` records `0x9C5D`. A failure
other than error `0xB7` records `0x9C5E`. It then adds four pairs through
`0x00449C60`, serialises them with `0x00449420` and calls `ShellExecuteExW`
(`0x00402473`) with `cbSize` `0x3C`, `nShow` 1, the `ffxivlogin.exe` path as
the file and the serialised string as the parameters.

| Key | Value |
| --- | --- |
| `CIS_DIR` | Config `+0x1EC` |
| `EXE_PATH` | The `ffxivgame.exe` path |
| `REGION` | `%d` of the dword at config `+0x24` |
| `LANG` | `%d` of `0x004B04B0` |

Observation. `0x004B04B0` maps the dword at config `+0x20` through the jump
table at `0x004B04E4`.

| Config `+0x20` | Result |
| ---: | --- |
| 0 | 0 |
| 1 | 1, or 2 when config `+0x24` is 3 |
| 2 | 4 |
| 3 | 3 |
| other | 1 |

### Patches listed

Observation. After the download, `0x004B2230` reads config byte `+0x30`
through `0x004ADE80` (`0x004B2238`). A nonzero byte takes the in-process apply
path (`0x0077F340` at `0x004B2384`, then state 6). A zero byte goes to
`0x004B23D8`. That path takes a flag from `0x004B1A20`, which is 1 when the
current repository is the second vector element and 0 otherwise. It then calls
vtable slot 1 of the function object at `0x0104F440` with the repository and
the flag (`0x004B23FD..0x004B2414`). That is `0x00402660`.

Observation. A true return jumps to `0x004B17B0` (session closed, state 8). A
false return shows message `0x2B1A` when the pending error is `0x9C5F` and
`0x2B1B` otherwise, and records `0x9C5A` when no error was pending.

Observation. `0x00402660(repository, isGame)` builds a destination path:
repository `+0x188` + `/` + `[0x00FB82E0]` (`ffxivupdater.exe`)
(`0x004026B1..0x00402729`). It opens module directory + `ffxivupdater.exe`
`rb` (`0x00402A05..0x00402A21`, failure records `0x9C55`) and copies it to the
destination with `0x0044E3D0` (`0x00402AA0..0x00402AAF`). The copy in the
store directory is the file passed to `ShellExecuteExW`
(`0x004030D8..0x00403115`, `cbSize` `0x3C`, `nShow` 1). The parameters are a
string serialised by `0x00449420` from these pairs.

| Key | Value |
| --- | --- |
| `InstallDir` | Repository `+0x1DC` |
| `Repository` | Repository name |
| `PatchList` | Repository `+0x230` |
| `VersionFile` | Repository `+0x2D8` |
| `StoreDir` | Repository `+0x284` |
| `RebootModule` | Boot repository: the full module path of `ffxivboot.exe`. Game repository: module directory + `ffxivlogin.exe` |
| `RebootArgs` | Boot repository: empty. Game repository: the format `%s "%s" %s "%s" %s %d %s %d` (`0x00D2CC5C`) filled with `CIS_DIR`, config `+0x1EC`, `EXE_PATH`, the `ffxivgame.exe` path, `REGION`, the dword at config `+0x24`, `LANG` and the `0x004B04B0` result, in plain text |

The repository test is at `0x004027EE`. A `ShellExecuteExW` failure with
`GetLastError` `0x4C7` records `0x9C5F`.

Observation. The `PatchList` file is written by `0x004B09A0`. It opens
repository `+0x230` in mode `wt` and writes one `%s\n` line for each `0xD0`
byte element of the vector at repository `+0x178`.

### Child process parameter string

Observation. The pair set constructor `0x00448E80` holds a string map, the
12-character string `/a8h4mc9gf.x` at `+0x0C`, a time key ` T` at `+0x60`
(`0x00448F0F..0x00448F1C`) and the version 2 at `+0xA8`. `0x004493B0` adds the
` T` entry with `%llu` of `GetTickCount()`.

Observation. `0x00449420` walks the map and builds the plain text as key,
space, `=`, value. A space and `/` precede every entry except the first
(`0x004494D1`, `0x00449525`, `0x00449596`, `0x0044962D`, `0x0044969E`).

Observation. The key routine `0x00448830` takes `GetTickCount()` with the low
16 bits cleared and formats it as `%08x`, eight characters. The check character
is the byte of the table at `0x00FB9BF8` selected by the dword at
`0x00FB9C38 + ((tick >> 16) & 0xF) * 16`. For index 0 to 15 that gives
`f X 1 p G t d S 5 C A P 4 _ V L`.

Observation. The plain text plus a NUL is encrypted by `0x00453E70` and
`0x00453DE0` and turned into text by `0x00453150`. The output is `sqex%04d` of
the version, the encoded text, the check character (written for version 2 or
above, `0x004498BB..0x004498CF`) and `////` (`0x00D3FF10`).

Observation. The table at `0x00FB9BF8` is the 64 characters `A-Z`, `a-z`,
`0-9`, `-`, `_`. The dwords at `0x00FB9F98` begin `243F6A88`, `85A308D3` and
those at `0x00FB9FE0` begin `D1310BA6`.

## Interpretation

Inference. `ffxivboot.exe` is the program that runs `gamemode` 4. That answers
the question the in-game page leaves open about which program ran this mode.
With config byte `+0x30` at 0, it hands patch application to an external
program instead of applying in its own process.

Inference. The directory tested for `latest.txt` is the module directory,
from the `GetModuleFileNameW` use in `0x00401990`. The version files are the
`boot.ver` and `game.ver` of the install directory, the same files
[the title labels read](../resource/title-version-labels.md#version-files).

Inference. The line reader `0x00909DC0` is `fgets`. A trailing newline in a
version file would be kept and would reach the URL.

Inference. The verb is always `GET`, since the single caller found passes 0
for the `HEAD` byte. The scheme is plain HTTP, since the URL is built from the
literal `http://`.

Inference. With the installed version files and no `latest.txt`, the two
requests are these, and the second is sent only after the first repository
reports no patches.

```text
GET http://ver01.ffxiv.com:54996/patch/vercheck/ffxiv/win32/release/boot/2010.09.18.0000
GET http://ver01.ffxiv.com:54996/patch/vercheck/ffxiv/win32/release/game/2012.09.19.0001
```

Inference. The delimiter search in `0x0077C5B0` is a reverse find, so the text
after the last `.` is what is compared.

Inference. Because the boundary token runs to the end of the `Content-Type`
value and keeps quotes, the `boundary` parameter must be unquoted and must be
the last parameter.

Inference. The digest is SHA-1, from its init constants and 20-byte output.
The structure at `0x00D41288` matches an OpenSSL `EVP_MD` for MD5 (type 4,
pkey type 8 `md5WithRSAEncryption`, size 16). `X-Signature` is then a base64
RSA PKCS#1 v1.5 signature, made with the MD5 method, over the 20-byte SHA-1
digest of the `.torrent` or `.http` part file. The verifying key is the public
key of the embedded certificate. Padding and `DigestInfo` details were not read
from instructions.

Inference. The cipher of the parameter string is Blowfish in ECB mode, from
the pi-digit constants, and the text encoding is base64 with the URL-safe
table. The string has the same envelope that
[`ffxivgame.exe` decodes](lobby-launch-argument.md#envelope). The plain text
has these shapes, with the key order taken from the byte order of a
`std::map`.

```text
 T =<tick> /CIS_DIR =<dir> /EXE_PATH =<path> /LANG =<n> /REGION =<n>
 T =<tick> /InstallDir =... /PatchList =... /RebootArgs =... /RebootModule =... /Repository =... /StoreDir =... /VersionFile =...
```

Inference. After a patch run the updater restarts the chain through
`RebootModule`. No second version check happens in the same `ffxivboot.exe`
process.

## Consequences for a server or client implementation

These follow from the observations above and carry their static limit.

- A server for this launcher listens for plain HTTP on the port the launcher
  is pointed at and answers `GET /patch/vercheck/<repository>/<version>`. The
  repository part holds three slashes, such as `ffxiv/win32/release/boot`. The
  version is the last path segment. The request has no body and no header set
  by the launcher code.
- The host and port are compiled in. Pointing an unmodified launcher elsewhere
  needs name resolution or a changed image.
- The smallest accepted answer is status 204 with the four headers
  `X-Latest-Version`, `X-Protocol`, `X-Patch-Module` and `X-Info-Url`, spelled
  with exactly that case, and no body. Their values are not validated on this
  path. The status line needs a space after the code.
- Up to date is decided by the server. The launcher does not compare versions.
  An answer of 204, or a 200 list with no torrent or http part, means no
  patch.
- Two 204 answers, boot then game, lead to the start of `ffxivlogin.exe`.
- A 200 answer needs a nonempty `Content-Location`, a `Content-Type` whose
  last parameter is an unquoted `boundary`, and a body that starts with
  `--<boundary>` and ends with `--<boundary>--`.
- Each `.torrent` or `.http` part of a 200 answer needs `X-Patch-Length` in
  decimal and an `X-Signature` that verifies against the embedded certificate.
  By the inference above, a server without the matching private key cannot
  serve a list with entries that passes unless the launcher's key resource is
  replaced or absent.
- Status 410 gives error `0x4FEA`. Any status other than 200, 204 and 410
  gives error `0x4FDF`. A redirect or a 404 is therefore an error unless
  WinHTTP resolves it first.
- A replacement launcher that starts `ffxivlogin.exe` or `ffxivupdater.exe`
  itself has to produce the `sqex0002` parameter string with the keys listed
  above.

## Unknowns and limits

- No consumer of the stored `X-Latest-Version` or `X-Info-Url` was found in
  `ffxivboot.exe`. The seven direct callers of the result accessor
  `0x004B0860` use only result `+0x00`, `+0x08` and `+0xBC`. Displacement
  scans for `0x21E0`, `0x21E4`, `0x2204` and `0x2208` hit the header callback,
  the checker constructor and destructor, unwind funclets and the getter, plus
  hits in other functions that were not all read. This is a static lower
  bound.
- No code was found that compares the latest version with the local text or
  writes it to `boot.ver` or `game.ver` on the launcher path. The only version
  file writer found is the in-process apply callback `0x004B1D20`, which calls
  `0x004C6F20` with repository `+0x2D8` and opens it `wb`. That path is not
  taken when config byte `+0x30` is 0. The launcher instead passes the path to
  `ffxivupdater.exe` as `VersionFile`.
- `ffxivupdater.exe` and `ffxivlogin.exe` were not analysed. What they do
  with the pairs, and who updates the version files, is open. The hand-off
  side of both programs is in
  [boot-login-game-handoff.md](boot-login-game-handoff.md).
- What control state 8 does after either program is started was not read
  here.
- The download step after `0x004B3CF0` was not followed.
- The headers WinHTTP itself puts on the wire, the HTTP version, redirect
  handling and any normalisation of the raw header text before the client's
  parsers see it are unknown without a live run.
- The cipher mode, the alphabet used inside the encoder `0x00453150` and the
  certificate parse inside the key object (`0x00446370`, `0x00451BF0`) were
  not read from instructions.
- What a retail server returned on port 54996 is unknown. No capture was
  read.
