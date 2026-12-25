# `ffxivupdater.exe` argument envelope and patch apply steps

The input is retail 1.23b `ffxivupdater.exe`, 640344 bytes, PE32 image base
`0x00400000`, SHA-256
`2e83ae594382e49ec0d41748b6a000e5cd06b8f750bd33fbd7542a7c44b5d836`. Its
sections start at `.text` `0x00401000`, `.rdata` `0x0046B000` and `.data`
`0x0047E000`. Every address on this page is a VA in that file unless another
executable is named.

Capstone 5.0.7 decoded the x86-32 instructions after each VA was mapped to a
file offset through the PE section table. Cross references come from raw
4-byte pointer scans over all sections and `E8`/`E9` rel32 scans over `.text`.
The results are static. No client program was executed and no patch file was
applied. An absence result is a lower bound for those scan methods.

## What the page covers

The page follows the updater from `WinMain` to process exit: the command line
envelope, the settings it carries, the files read and written, the patch
container as the reader consumes it, the version file update, the end codes
and the relaunch. [sqpack.md](sqpack.md) places the ZiPatch unpacker in this
executable. [ingame-patch-version-check.md](../net/ingame-patch-version-check.md)
covers the separate patch phase inside `ffxivgame.exe`.
[pe-layout.md](pe-layout.md) lists the executable's PE identity and imports.

## Static evidence

### Startup and exit code

`WinMain` `0x004096B5` forwards `lpCmdLine` and `nShowCmd` to `0x0040954E`
(call at `0x004096E3`). That function assigns the whole command line to the
wide string global `0x00483704`. It does no argument splitting and reads no
switches. Its only epilogue is `xor eax, eax` at `0x00409656` and `ret 8` at
`0x0040967A`. The two startup failures throw, and the catch funclet
`0x0040967D` resumes at `0x0040963C`, which falls into the same `xor`.
`WinMain` returns that value (`0x004096E8`). The process exit code is 0 on
every path. `nShowCmd` is used only for `ShowWindow` at `0x00409614`.

### Instance mutexes

| Mutex name (UTF-16) | Created at | When it already exists |
| --- | --- | --- |
| `0D4BC2D8-B245-4e3a-BC65-566BE27B31A7` | `0x00408DCE` in `0x00408DC8`, handle at `0x00483700` | The handle is closed and `0x00408DC8` returns 0 before the command line is decoded. No dialog is created. |
| `9886CF73-9024-494e-831C-6EC221E8A8DB` | Timer state 0 at `0x00402288`, handle at dialog `+0x238` | The handle is closed, string resource `0xCB` is put on the status control and the attempt repeats on the next timer tick. |

Teardown releases and closes the second mutex (`0x004026BF`, `0x004026C7`).

### Argument envelope

`0x00408E8D` narrows the wide command line, constructs a codec object with
`0x0042DCB0` and calls the decoder `0x0042E760` at `0x00408EFC`. A decoder
result of 0 makes startup fail.

The decoder reads the text as follows.

| Step | Observation |
| --- | --- |
| Length | The input must be longer than 8 characters (`cmp eax, 8` at `0x0042E7DE`). |
| Marker | The literal `sqex` (`0x0046C79C`) is searched for at `0x0042E7EB`. Without it the decoder returns 0 (`0x0042E8B1`). |
| Version | The 4 characters after the marker are parsed as decimal by `0x0042D590`. |
| Terminator | The literal `////` (`0x0046C774`) is searched for at `0x0042E85B`. |
| Check character | When the version equals 2 (`cmp eax, 2` at `0x0042E86D`), the character before the terminator is stored at codec `+0x84`. The default there is `0x21`. |
| Payload | The text from marker `+8` to the terminator is base64 decoded by `0x00434780` (call at `0x0042E964`). The alphabet is `A-Z a-z 0-9 - _`. |
| Cipher | The decoded bytes are Blowfish decrypted (key setup `0x00435040`, decrypt `0x00435000`, P-array constant `0x243F6A88` at `0x0047F7B0`, S-box constant `0xD1310BA6` at `0x0047F7F8`). |
| Parse | The plaintext goes to `0x0042DDE0` (call at `0x0042E9E5`). |

The key comes from `0x0042D660`.

- Version 1 uses the 12-character literal `/a8h4mc9gf.x` (`0x0046C77C`).
- Any other version calls `GetTickCount` (`0x0042D67F`), clears the low 16
  bits (`0x0042D685`, `0x0042D688`) and prints the result with `%08x`
  (`0x0046C78C`) into codec `+0x85`. Those 8 characters are the key.
- Index `(tick >> 16) & 0xF` is mapped by `0x0042D4D0` through the dword
  table at `0x0047F630` (16-byte stride) into the alphabet at `0x0047F5F0`.
  The table values for index 0 through 15 are `1F 17 35 29 06 2D 1D 12 39 02
  00 0F 38 3F 15 0B`. The resulting check characters are
  `f X 1 p G t d S 5 C A P 4 _ V L`.
- If the stored check character is still `0x21` it is overwritten with the
  computed one (`0x0042D6EC`). If it differs, `0x10000` is subtracted from the
  tick value (`add dword ptr [esi + 0x7c], 0xffff0000` at `0x0042D6CA`) and
  the key is printed again. No second comparison follows.

### Plaintext grammar

The parser `0x0042DDE0` walks the plaintext with a two-value state, key or
value. A space (`cmp byte ptr [ebx], 0x20` at `0x0042DF18`) is a prefix for
the next character.

| Character after a space | Effect |
| --- | --- |
| `T` (`0x0042DFB0`) | Appends a space and `T` to the key. |
| `=` (`0x0042E00D`) | Switches to the value state. |
| `/` (`0x0042E03F`) | Stores the pending pair through `0x0042DD70`, clears both strings and switches to the key state. |
| Any other | In the key state appends the space and the character (`0x0042E07D`). In the value state appends the character alone (`0x0042E09A`). |

Any other character is appended to the key or the value by state. At the end
a pair with a non-empty key and value is stored (`0x0042E154`).

The producer `0x0042E250` first calls `0x0042E1E0`, which formats
`GetTickCount` with `%llu` (`0x0046C7A4`). For each map entry it appends
`0x20`, `0x2F`, the key, `0x20`, `0x3D` and the value (`0x0042E355`,
`0x0042E3C6`, `0x0042E45D`, `0x0042E4CE`). It then derives the key with
`0x0042D660`, encrypts (`0x00435040`, `0x00434FB0`), base64 encodes
(`0x00434170`), formats `sqex%04d` (`0x0046C7AC`) and appends `////`.

The tick comparison routine `0x0042D760` has no rel32 call or jump in `.text`
and no 4-byte pointer in any section.

### Settings

After a successful decode `0x00408E8D` looks up seven keys with `0x0042DB00`.
A missing key yields the empty default string (`0x0042DBC2`) and is not an
error.

| Key | Global | Assigned at | Dialog field |
| --- | --- | --- | --- |
| `Repository` | `0x004834B4` | `0x00408F5C` | `+0x48` |
| `InstallDir` | `0x00483508` | `0x00408FAA` | `+0x9C` |
| `PatchList` | `0x0048355C` | `0x00408FF8` | `+0xF0` |
| `VersionFile` | `0x004835B0` | `0x00409046` | `+0x144` |
| `StoreDir` | `0x00483604` | `0x00409094` | `+0x198` |
| `RebootModule` | `0x00483658` | `0x004090E2` | none |
| `RebootArgs` | `0x004836AC` | `0x00409130` | none |

The first five are passed to the dialog constructor `0x00401398`
(`0x004095CC` through `0x004095E9`).

A linear sweep of `.text` finds dialog field `+0x198` only in the constructor
(`0x00401431`) and the destructor (`0x0040150B`). The global `0x00483604`
appears only at `0x00408C83`, `0x004090BB` and `0x004095CC`. The global
`0x004834B4` appears only at `0x00408C45`, `0x00408F83` and `0x004095E0`.
`Repository` is also passed as the first argument of the installer start call
(`0x0040235F`, `0x00402363`).

The `.data` strings `SERVER_UTC`, `SESSION_ID`, `LANG`, `REGION`, `EXE_PATH`,
`CIS_DIR`, `ffxivlogin.exe` and `ffxivgame.exe` in the table at `0x004821CC`
through `0x00482208` have no 4-byte pointer reference in the file.

### Strings in the other client programs

A raw byte search for exact ASCII and UTF-16LE matches gives these file
offsets in the same retail install.

| File | `ffxivupdater.exe` | `PatchList` | `VersionFile` | `StoreDir` | `RebootModule` | `RebootArgs` | `.updating` | GUID `9886CF73-...` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ffxivboot.exe` | `0x92CE24` | `0x92CE70` | `0x92CE7C` | `0x92CE88` | `0x92CE94` | `0x92CEA4` | `0x969798` | `0x92C948`, `0x92C998` (UTF-16) |
| `ffxivgame.exe` | `0xB54A58` | `0xB54AA4` | `0xB54AB0` | `0xB54ABC` | `0xB54AC8` | `0xB54AD8` | `0xC506DC` | `0xB54200`, `0xB54250` (UTF-16) |
| `ffxivconfig.exe` | `0x4EF3C` | `0x4EF88` | `0x4EF94` | `0x4EFA0` | `0x4EFAC` | `0x4EFBC` | absent | `0x4D840` (UTF-16) |
| `ffxivlogin.exe` | absent | absent | absent | absent | absent | absent | absent | `0x47774` (ASCII) |

### Pre-flight

The `WM_INITDIALOG` handler calls `0x0040157C` at `0x004025CF`. It checks in
this order.

| Order | Check | Failure code |
| ---: | --- | --- |
| 1 | `InstallDir` is an existing directory (`0x0042A1E0` at `0x004015C7`). | `0x9D08` |
| 2 | `InstallDir` + `\D4B26F17DFB64b428C87FBF51A0C7A2E` opens in mode `wb` (`0x0040166A`). The file is then closed and deleted at `0x004016BC` with the result unchecked. | `0x9D10` |
| 3 | `PatchList` exists (`0x004016CB`). | `0x9D09` |
| 4 | `0x004017BC` parses the list. The parser itself records `0x9D0B` when the list cannot be opened and `0x9D0C` when a patch file cannot be opened. | `0x9D0A` |
| 5 | `VersionFile` exists (`0x004016FA`). | `0x9D0D` |
| 6 | The marker file is created (`0x0040170B`) or already exists (`0x00401714`). | `0x9D0E` |

`Repository` and `StoreDir` are not checked. On success the handler starts
timer `0x14D` with a 100 ms period (`0x004025E1`). On failure `0x00401C47`
shows the error and ends with code `0x64`.

### Patch list

`0x004017BC` opens `PatchList` in mode `rt` and reads lines with
`0x00403961`. It trims trailing CR and LF. The first empty line or the end of
the file ends the list with success. Each line is the path of one patch file.
`0x00401328` opens that file in mode `rb` and reads its 64-bit size
(`0x004217D0`). `0x00401159` builds a `0xD0`-byte entry and appends it to the
vector at dialog `+0x1F0`.

| Entry offset | Content |
| --- | --- |
| `+0x00` | Path |
| `+0x58`, `+0x5C` | File size |
| `+0x60` | Version text |
| `+0x7C` | File name stem |

No hash, size or version field is read from the list file.

The version text is derived from the path. `0x0042B770` keeps the part after
the last character from the set at global `0x004824E8`. The static
initialiser `0x0046ADC0` builds that set from the literal at `0x0046C6DC`,
bytes `2F 5C`. `0x0042B7D0` then truncates at the last character from the set
at `0x00482540`, built at `0x0046ADF0` from the literal `.` at `0x0046C6E0`.
`0x00401159` stores the stem at entry `+0x7C`, copies it to entry `+0x60` and
erases one leading character with `0x004060A9(0, 1)` (`0x004011D1`).

### Marker file

`0x00406458` builds the marker path as the `VersionFile` path plus
`.updating` (`0x00474CE8`).

| Routine | Behaviour |
| --- | --- |
| `0x004064C2` | Returns false when the marker exists and leaves it untouched. Otherwise opens it in mode `wb`, closes it and returns whether the open succeeded. The new file is empty. |
| `0x0040660B` | Reports whether the marker exists. |
| `0x0040658B` | Returns false when the marker is absent. Otherwise it deletes the marker in a loop, sleeps 100 ms between attempts while the delete fails and the file still exists, and gives up after more than 10 attempts. Its only caller is the finish routine `0x00401774`. |

### Timer and worker start

The timer handler `0x004021AA` switches on dialog `+0x44`.

State 0 runs after the second mutex is owned. It allocates `0x2C` bytes,
constructs the installer with `0x00416040` and stores it at dialog `+0x1EC`.
It binds `0x004023CE` into installer `+0x20`. That callback copies a
`0x30`-byte check result block to dialog `+0x208`. It binds `0x004023E8` into
installer `+0x10` as the per-patch completion callback. The start call is
`0x004164A0(installer, &Repository, &patch vector, 0, &InstallDir, 1)` at
`0x0040234E` through `0x00402363`. A false return runs the failure routine
`0x00401C47`. A true return sets state 1 (`0x004023B9`).

State 1 runs on every tick. It reads progress with `0x00412EA0` and shows it
through `0x004019A0`. When `0x00412E60` reports that the worker is no longer
running, it queries `0x00413D50`. A true return with the flag set calls the
finish routine `0x00401774` with code 1 (`0x00402279`). Otherwise
`0x00401C47` runs. The dialog polls and does not wait on a thread handle or
an event.

The worker `0x00415580` reads installer `+0xB0` at `0x00415632`.

| Kind | Action |
| ---: | --- |
| 0 | Allocates `0x450` bytes, constructs the applier with `0x0041A510` (vtable `0x0046C4D4`) and runs its vtable slot 1 with `(1, 0)` at `0x00415926`. |
| 1 | Records error `0x502A` (`0x00415662`). |
| other | Records error `0x5028` (`0x00415641`). |

The dialog always passes kind 0 (`push 0` at `0x00402356`). The name mapper
`0x00414670` has no rel32 call or jump in `.text` and no 4-byte pointer in
any section.

### Applier entry

`0x00419390` checks in order that the target directory exists (`0x508D`),
that the patch file exists (`0x508E`), that `0x0042A870` can read the volume
allocation unit (`0x504B`) and that `0x0042A740` can read the free space
(`0x504C`).

In mode 1 it sets the byte at applier `+0x440` to 1 and runs the container
reader `0x0041D3E0` at `0x00419480`. That pass writes nothing. A failed pass
records `0x504E`. A required size above the free space records `0x504D`. The
text `APPLY CHECK RESULT` is logged and the owner callback is invoked
(`0x004195CC`). A veto records `0x504F`. Otherwise `+0x440` is cleared and
`0x0041D3E0` runs again at `0x004195E8` to apply. Mode 0 runs one apply pass
at `0x00419644`. The worker uses mode 1, so each patch file is read twice.

### Container reader

`0x0041D3E0` opens the patch file in mode `rb` (failure `0x509F`). It reads
as many bytes as the length of the string at `[0x0047F320]` = `0x0046C5D4`,
which holds the 12 bytes `91 5A 49 50 41 54 43 48 0D 0A 1A 0A`. A short read
records `0x5094` and a mismatch records `0x5095`. Failures are thrown through
`0x0041DDE0`. The catch funclets at `0x0041D7CF` and `0x0041D7E3` close the
file and return false.

Chunk framing is a `u32` size, a 4-byte tag, the body and a `u32` CRC.

- `0x0041B390` reads the 4 size bytes. A read of zero bytes records `0x50AE`,
  which the main loop treats as the end of the file. It resets the running
  CRC (`0x0041DA10`), reads the tag (failure `0x50A7`) and converts the size
  with `WS2_32` ordinal 14, `ntohl`, at `0x0041B471`.
- `0x0041B5C0` samples the running CRC (`0x0041DA20`), reads 4 more bytes
  (failure `0x50A2`), converts them with `ntohl` and compares (mismatch
  `0x50A3`).
- The CRC therefore covers the tag and the body. It excludes the size word
  and the trailer. It is a reflected CRC-32 with polynomial `0xEDB88320`
  (`0x00432332`, tables from `0x0046C870`).
- The helper `0x0041D9C0` reads bytes and seeks back.

The reader then consumes a fixed prefix.

| Tag | Reader | Failure | Body as consumed |
| --- | --- | --- | --- |
| `FHDR` | `0x0041B700` | `0x5096` | Required. A different tag records `0x50A4`. A body size above `0x14` records `0x50E8`. A smaller size is allowed and exactly that many bytes are read into a zeroed 20-byte structure (failure `0x50A5`). The CRC is checked (`0x50A1`). Only the dwords at body `+0x08`, `+0x0C` and `+0x10` pass through `ntohl` (`0x0041B87C` through `0x0041B89D`). The byte at body `+0x02` is the format version. A value of 0 or above 2 records `0x50D8`. `0x0041DB70` maps version 1 to `0x34` and version 2 to `0x3C`, stored at reader `+0x138` as the record header size. The callback at reader `+0x08` follows (-1 records `0x5097`). |
| `APFS` | `0x0041B960` | `0x50DF` | Optional, at most one. Detected by an 8-byte look-ahead. The body is `0x10` bytes read as two 64-bit big-endian values (`0x0041B180`, `0x0041B130`), stored at reader `+0x140` and `+0x148`. Four further bytes are read and not used. The CRC follows. The callback at reader `+0x28` receives the two values (-1 records `0x50DE`). |
| `APLY` | `0x0041BBF0` | `0x50AB` | Zero or more, detected by the same look-ahead. The body is a `u32` big-endian option id, a second `u32` that is discarded, then for id 1 or 2 a `u32` big-endian value (`0x0041B4E0`) and the CRC. Id 1 calls reader `+0x10` with `value != 0` (-1 records `0x509B`). Id 2 calls reader `+0x18` (-1 records `0x50AD`). Any other id returns to the look-ahead at `0x0041BD99` without consuming the value or the CRC. When the next tag is not `APLY` or the file ends, reader `+0x20` is called (-1 records `0x509C`). |

The main loop runs from `0x0041D546` to `0x0041D7CA`. Each iteration calls
`0x0041B390` (`0x0041D54C`). A failure with last error `0x50AE` clears the
error stack, closes the file and returns true (`0x0041D555` through
`0x0041D585`). Any other header failure throws `0x50AC`. The tag is compared
in this order.

| Tag | Pointer | Handler | Failure |
| --- | --- | --- | --- |
| `ETRY` | `[0x0047F330]` | `0x0041C0A0` | `0x509E` |
| `ADIR` | `[0x0047F334]` | `0x0041C3F0` | `0x50E0` |
| `DELD` | `[0x0047F338]` | `0x0041C540` | `0x50E1` |

A tag that matches none records `0x50A4` with the non-throwing setter
`0x0041E1D0` (`0x0041D7BD`) and jumps back to `0x0041D543`. The body is not
skipped, so the next 8 body bytes are read as a chunk header. The loop has no
terminator chunk. `FHDR`, `APFS` and `APLY` are not dispatched in the loop.
The end of the file at a chunk boundary is the only successful exit.

### `ETRY` body

`0x0041C0A0` consumes the body in this order.

1. `0x0041BF00` reads a `u32` big-endian path length. A length above
   `0x300000` records `0x50E2`. The path bytes follow, read in pieces of at
   most `0x800`.
2. A `u32` big-endian record count.
3. That many records. Each is a header of reader `+0x138` bytes read into a
   zeroed `0x3C` buffer, with the dwords at `+0x30`, `+0x34` and `+0x38`
   converted by `0x0041B260`, followed by header `+0x30` data bytes.
4. The chunk CRC. The remaining body count must be exactly 0 after the last
   record, or `0x50A8` is recorded.

The reader calls back into the applier. A callback returns 0 to continue, 1
to skip and -1 for an error.

| Reader slot | Arguments | When | -1 records | A return of 1 |
| --- | --- | --- | --- | --- |
| `+0x30` | path, count | After the count | `0x509A` | Skips the rest of the body with `0x0041DA70` |
| `+0x38` | header | Per record | `0x5099` | Skips that record's data |
| `+0x40` | buffer, length, remaining | Per data piece of at most `0x800` bytes | `0x5098` | |
| `+0x48` | path | After the CRC check (CRC failure `0x50A1`) | `0x509D` | |

### `ADIR` and `DELD` body

`0x0041C3F0` and `0x0041C540` have the same shape. Each reads a
length-prefixed path with `0x0041BF00`, then exactly 8 further body bytes
with `0x0041B490` that are not used. The body must then be fully consumed
(`0x50A8`). The CRC is checked (`0x50A1`). One callback follows with the
path. `ADIR` calls reader `+0x50` (-1 records `0x50E3`). `DELD` calls reader
`+0x58` (-1 records `0x50E4`). The applier implementations `0x00418FE0` and
`0x004191A0` log `%sADD DIRECTORY %s` and `%sDELETE DIRECTORY %s`.

### Record header

The applier's record header callback is `0x00417490`.

| Offset | Size | Observation |
| --- | --- | --- |
| `+0x00` | 1 | Operation code, compared with `0x41` `A`, `0x44` `D` and `0x4D` `M` at `0x00417530` through `0x00417542`. Any other value falls through to space accounting. |
| `+0x04` | 20 | SHA-1 compared with the current file hash at applier `+0x410` for `M` and `D` (`0x00417556`, `0x00417643`). |
| `+0x18` | 20 | SHA-1 of the result, copied to applier `+0x424` (`0x004174EB` through `0x00417515`). |
| `+0x2C` | 1 | Compression code, copied to applier `+0x3EC` (`0x004174D2`). |
| `+0x2D` | 1 | Copied to applier `+0x438` when non-zero (`0x0041751B` through `0x00417527`). |
| `+0x30` | 4 | Big-endian data length. Passed to `0x00416660` (`0x0041788C`). |
| `+0x38` | 4 | Big-endian. Passed to `0x00416660` (`0x0041788F`), which rounds against the volume allocation unit at applier `+0x444`. Present only in the `0x3C` header form. |

### File apply

The entry start callback `0x00419CF0` builds two temporary paths, the target
path plus `.tmp` and the target path plus `.tmp2`. It takes the SHA-1 of the
current file into applier `+0x410`.

For a record that will be written, `0x00417490` opens the `.tmp` file in
mode `wb` (`0x004178A7` through `0x004178BD`). The data callback `0x00417960`
writes each piece to `.tmp`. On the last piece it calls `0x00417060`, which
switches on the compression code.

| Code | Action | Failure |
| --- | --- | --- |
| `0x4E` `N` | Moves `.tmp` to `.tmp2`. | `0x507B` |
| `0x5A` `Z` | Inflates `.tmp` into `.tmp2` through a `0x1000` buffer with zlib 1.2.3, then deletes `.tmp`. | `0x507D` through `0x5085`, delete `0x5087` |
| other | None. | `0x507C` |

The SHA-1 of the result (`0x00429A50`, routine `0x00433930`) is compared with
the expected digest. A mismatch logs `ERROR` and throws `0x508B`. The size is
checked (`0x50E5`, `0x50E6`). The temporary file is moved onto the target
through `0x004296B0`, which calls `MoveFileExW`, with up to `0x14` retries
(failure `0x508A`).

The entry end callback `0x00417BF0` logs `Old file missing` and records
`0x508C` for an `M` record whose old file is absent. A hash mismatch logs
`Old file invalid hash` and records `0x508F` for `M` or `0x5093` for `D`. A
current hash equal to the target hash logs `Already newest version`.

### After each patch

The per-patch callback `0x004023E8` does no file work when its success flag
is 0. It then returns whether the last error equals `0x502C`. On success it
runs three steps in order.

1. `0x0040634F` reopens `PatchList` in mode `wt` and writes `%s\n` for every
   entry after the applied index.
2. `0x0040625E` opens `VersionFile` in mode `wb`. On failure it clears the
   read-only attribute with `0x00428700` and retries once. It writes the raw
   bytes of entry `+0x60` with no terminator and fails if the written count
   differs.
3. `0x00406418` deletes the patch files of entries 0 through the applied
   index that still exist. The delete result is ignored.

If step 1 or step 2 fails the callback returns false and the patch files are
kept. The marker file is not touched here.

### Finish

The finish routine `0x00401774` takes the end code in `eax`.

| Code | Source |
| --- | --- |
| 1 | Success path (`0x00402279`) |
| `0x64` | Failure routine `0x00401C47` (`0x00401C89`) |
| `WM_COMMAND` id | Confirmed cancel (`movzx` at `0x00402726`) |

The marker is removed with `0x0040658B` when the code is 1. It is also
removed when the code is `0x64` and the byte at dialog `+0x208` is 0
(`0x00401777` through `0x00401790`). That byte is the first byte of the check
result block copied by `0x004023CE`. If the removal returns false on the
success path, `0x9D0F` is recorded, the error is shown with `0x00401C9F` and
the code becomes `0x64` (`0x00401799` through `0x004017B1`). Because
`0x0040658B` returns false for an absent marker, a successful run whose
marker is already gone also ends with `0x64`. Any other code leaves the
marker in place. `0x0040273D` calls `DestroyWindow` and
`PostQuitMessage(code)`.

Cancel handling at `0x004026EA` pauses the worker (`0x00413D40(1)`), asks for
confirmation (`0x0040673F`) and stops the worker with `0x004143E0` only on
`IDYES` (6).

### Relaunch

After the message loop `0x0040BDC4` returns, `0x00409180` is called only when
the quit code equals 1 (`cmp eax, 1` at `0x00409622`, call at `0x00409627`).
It starts nothing when `RebootModule` is empty (`0x004091C7`) or is not an
existing file (`0x00428610` at `0x004091D5`).

Otherwise `0x00431470` splits `RebootArgs` with the delimiter set at
`0x004756EC`, bytes `22 20`. Consecutive tokens are taken as key and value
pairs and stored with `0x0042EA90` into a new codec. `0x0042E250` serialises
it. `ShellExecuteExW` is called at `0x004093E4` with a zeroed
`SHELLEXECUTEINFOW`.

| Field | Value |
| --- | --- |
| `cbSize` | `0x3C` |
| `lpVerb` | NULL |
| `lpFile` | `RebootModule` |
| `lpParameters` | The serialised string |
| `lpDirectory` | `0x0042B970(RebootModule)` |
| `nShow` | 1 |

On failure `GetLastError` goes to `0x0041E5E0`. No process handle is kept or
waited on.

## Interpretation

Each statement in this section is an inference.

- The first mutex is a single-instance guard. The second makes the updater
  wait until the other client programs that carry the same GUID have exited.
- The plaintext is a sequence of ` /` key ` =` value entries. Because
  `0x0042D760` is unreferenced, this build does not validate the tick entry
  that the producer adds.
- A version 2 sender derives the key from its own `GetTickCount` and sends
  the check character so that the receiver can tell whether the 16-bit tick
  window rolled over between the two calls. That requires both programs to
  run on the same machine and the same boot.
- `StoreDir` is carried but unused in this build. `Repository` is stored in
  the installer and is not read by the two dialog callbacks. Patch files are
  located by the full paths in `PatchList`. Access through a computed pointer
  is not excluded.
- The caller has already downloaded the patches. The list names local files
  in apply order.
- The version text is the patch file base name without its last extension
  and without its first character. A name of the form
  `D2012.09.19.0001.patch` would yield `2012.09.19.0001`. No retail patch
  file name was checked.
- The cancel end code is 2. The control fetched with `GetDlgItem(hwnd, 2)`
  at `0x004025B3` is the cancel control, and the handler passes the
  `WM_COMMAND` id through.
- Record header `+0x38` is the resulting file size used for space
  accounting. Record header `+0x2D` holds attribute bits applied after the
  move.
- The worker kind is the patch module selector that
  [ingame-patch-version-check.md](../net/ingame-patch-version-check.md)
  lists for `X-Patch-Module` in `ffxivgame.exe`, where `ZiPatch` is 0 and
  `RTPatch` is 1. The updater's own mapper was not read for its strings.
- The error codes `0x504D`, `0x508A` and `0x502C` that the `ffxivgame.exe`
  patch phase maps to dialog rows match codes this applier records. The two
  programs appear to share the installer component.

## Consequences for a server or client implementation

These follow from the observations above. They apply to a launcher or
patcher that starts the retail updater, and to a service that publishes patch
files for it.

- The exit code is always 0. A caller cannot learn the outcome from it. The
  observable results are the text of the version file, the shortened patch
  list, the presence of the `.updating` marker and whether `RebootModule` was
  started.
- The command line must be one `sqex` envelope. A version 1 envelope uses a
  fixed key and needs no check character. Any other version ties the key to
  `GetTickCount` on the machine that runs the updater.
- The patch list is plain text with one local path per line. An empty line
  ends it. Every listed file must be openable or pre-flight fails with
  `0x9D0A`.
- The version file must exist before the run. Its new content is taken from
  the patch file name, not from the patch content or the list.
- A patch file is valid for this reader only if it starts with the 12 magic
  bytes, then `FHDR` with version byte 1 or 2, and then contains only
  `ETRY`, `ADIR` and `DELD` chunks after the optional `APFS` and `APLY`
  chunks. Sizes and CRCs are big-endian. The CRC covers the tag and the body.
- Every `ETRY` record needs a correct SHA-1 of the result. `M` and `D`
  records also need the SHA-1 of the file being replaced or deleted.
- A caller that removes the marker itself before the updater finishes turns
  a successful apply into end code `0x64` with error `0x9D0F`.
- The updater applies the list in order and rewrites the list and the
  version file after each patch. An interrupted run leaves the version file
  at the last fully applied patch.
- `RebootModule` is started only after a fully successful run. Its arguments
  are re-encoded into a new envelope.

## Unknowns and limits

- Which program builds the argument string and starts `ffxivupdater.exe`.
  `ffxivboot.exe`, `ffxivgame.exe` and `ffxivconfig.exe` carry the strings.
  None was traced.
- The meaning of the `FHDR` word at `+0x00`, byte `+0x03`, dword `+0x04` and
  the dwords at `+0x0C` and `+0x10`.
- The meaning of the two `APFS` values and of the 8 trailing `ADIR` and
  `DELD` body bytes.
- Record header bytes `+0x01` through `+0x03`, `+0x2E`, `+0x2F` and the dword
  at `+0x34`.
- The key transform in `0x0042D800`, which the settings lookup passes each
  key through.
- The applier side of the `APFS` and `APLY` callbacks, the handling of
  earlier records in a multi-record `ETRY`, and the delete path for `D`
  records were not read to instruction level for this page.
- The Blowfish block handling and the decoder's tolerance for characters
  outside the alphabet were not read.
- No retail patch file or patch list was read. Field meanings come from the
  reader's instructions only.
- Every "no reference" statement is a lower bound for rel32 and 4-byte
  pointer scans. A computed call or pointer would not appear.
