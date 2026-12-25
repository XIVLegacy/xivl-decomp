# Login window host contract

`ffxivlogin.exe` hosts a web browser control, loads a fixed login URL, reads
the session from one element of the loaded document, and passes it on either
as a window message or as the launch argument of a new process. This page
gives the launch argument it accepts, the URLs, the browser host, the element
and attributes it reads, and both exit paths.

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivlogin.exe`, 403296 bytes,
SHA-256 `5ebcda2e6b2ce3911dbff67f361a27720162dac15aff01cefce814ce4e46a67a`,
PE32 image base `0x00400000`. Addresses are VAs in this image, not in
`ffxivgame.exe`. File offsets are marked as such.

Capstone 5.0.7 decoded the x86-32 instructions from direct PE reads. Data
tables, resources and string literals were read from the file through the PE
section table. Absence claims come from byte scans of the whole file and from
relative-call scans of `.text`, and are static lower bounds. Statements are
read from instructions or data unless marked INFERRED or UNKNOWN. No program
ran for this page.

The game client's side of the same argument format is in
[lobby-launch-argument.md](lobby-launch-argument.md). The PE identity of the
file is in [pe-layout.md](../resource/pe-layout.md).

## What the page covers

- [Start conditions](#start-conditions) and the [launch argument](#launch-argument)
- The [obfuscated string table](#string-table) that holds the URLs and key names
- The [browser host](#browser-host), [User-Agent](#user-agent) and
  [navigation](#navigation)
- The [hand-off element](#hand-off-element) the page must contain
- The two [exit paths](#exit-paths)

## Static evidence

### Start conditions

The application start routine is `0x00402340`. It is slot `+0x50` of the
application vtable `0x004471C4`.

| Step | Observation | Site |
| --- | --- | --- |
| 1 | The argument count `[0x00456D28]` below 2 shows text row 31 and returns | `0x004023AB..0x00402444` |
| 2 | `CreateMutexA(NULL, TRUE, "FFXIVLOGIN")`. A nonzero `GetLastError` returns with no message | `0x00402479` |
| 3 | The first argument goes to the parser `0x004055B0`. A zero result shows row 32 | `0x004024D5` |
| 4 | `[0x00454A30] < 1` and `[0x00454A24] == 0` shows row 32. The list must carry `EXE_PATH` or a nonzero `HWND` | `0x00402576..0x004025EC` |
| 5 | Only when `HWND` is 0, it polls the helper `0x00405570` with `Sleep(100)` for at most `0x2710` ms. Timeout shows row 33 | |
| 6 | The dialog runs. The `FFXIVLOGIN` mutex is closed right after it returns | `0x0040267A..0x0040268A` |

The helper `0x00405570` calls
`CreateMutexA(NULL, FALSE, "9886CF73-9024-494e-831C-6EC221E8A8DB")` and tests
`GetLastError` against `0xB7`. The poll ends when that mutex no longer exists.

The message boxes before the dialog pick their language column from the
primary language id of `GetSystemDefaultLangID`: `0x11` gives column 0,
`0x0C` gives 3, `0x07` gives 4, anything else gives 1.

The routine returns 0 on every path (`0x00402804`).

### Launch argument

The codec constructor `0x00406640` stores three strings.

| String | VA | Use |
| --- | --- | --- |
| `/a8h4mc9gf.x` | `0x004477E0` | 12-byte static key (`push 0xC` at `0x004066E1`) |
| `sqex0001` | `0x004477F0` | prefix, object `+0x48` |
| `sqex0002` | `0x004477FC` | prefix, object `+0x64` |

The decoder `0x00406EC0` behaves as follows.

- The argument must be longer than 8 characters (`0x00406F44`).
- It finds the first `sqex`, then searches for the full strings `sqex0001` and
  `sqex0002`. The mode starts at 1 and becomes 2 when the `sqex0002` position
  equals the `sqex` position (`0x00406F95..0x00406FB6`).
- If neither full prefix sits at the first `sqex`, the decode fails
  (`cmp eax,-1` at `0x00407020`). No digits are parsed. Any other suffix is
  rejected.
- In mode 2 the byte before `////` (`0x00445D44`) is the check character,
  stored at object `+0xC0` (`0x00406FFA..0x00406FFD`).
- The key length passed to `0x00406920` is 8 in mode 2 (`0x00407003`) and
  `[object+0x24]` in mode 1 (`0x004070A2..0x004070AE`), which is the 12-byte
  static key.

The key routine `0x00406920` returns the static key for mode 1. For mode 2 it
formats `GetTickCount` with the low 16 bits cleared as `%08x`. It derives the
expected check character from tick bits 16 through 19, through 16 rows at
`0x00453C20` into the alphabet at `0x00453BE0`. The resulting sequence is:

```text
fX1pGtdS5CAP4_VL
```

When the stored character is `!` it stores the computed one. Otherwise, when
the supplied character differs, it subtracts `0x10000` from the tick once
(`0x004069A5..0x004069CD`). There is no second check.

The parser `0x004055B0` then calls the freshness gate `0x004074A0`, which
uses a `0xEA60` (60000 ms) window. A zero gate result makes the parser return
0.

INFERRED: the cipher is Blowfish and the payload encoding is URL-safe base64,
as in the [game client's decoder](lobby-launch-argument.md#payload-encoding-and-cipher).
The tables were not compared for this page.

### Keys read

After the gate, `0x004055B0` reads these keys by name. An absent or empty
value leaves the global untouched.

| Key | Row | Stored at | Accepted when | Site |
| --- | ---: | --- | --- | --- |
| `HWND` | 25 | `0x00454A24` | always, no range check | `0x004057BB` |
| `TEST_LOGIN` | 17 | `0x00454A28` | value `>= 0` | `0x00405856` |
| `REGION` | 18 | `0x00454A40` | value 1 through 3 | `0x004058F2..0x004058FB` |
| `LANG` | 19 | `0x00454A3C` | value `<= 4`, unsigned | `0x00405999` |
| `POS` | 20 | `0x00454A44`, `0x00454A48` | parsed with `%d,%d` by `0x00427BED` | |
| `CIS_DIR` | 21 | pointer `0x00454A34`, length `0x00454A38` | UTF-8 to wide, then `GetFullPathNameW` | |
| `EXE_PATH` | 22 | pointer `0x00454A2C`, length `0x00454A30` | same handling | |

`CIS_DIR` and `EXE_PATH` are stored scrambled in place by `0x00405E20`.
`POS` also sets `[0x00454A4C]` to `0x00454A44`. `SESSION_ID` and `SERVER_UTC`
are not read here.

The static initial values are `HWND` 0, `TEST_LOGIN` -1, `LANG` -1 and
`REGION` -1.

A raw pointer scan found no reader of `0x00454A40` (`REGION`) or `0x00454A34`
(`CIS_DIR`) other than these stores and cleanup. This is a static lower bound.

`HWND` is converted by `0x004278DD(value, NULL, 0)`. `TEST_LOGIN`, `REGION`
and `LANG` are converted by `0x00427B5B(value, NULL, 0)`. INFERRED: both are
CRT string-to-integer wrappers with base 0, so decimal, `0x` hex and
leading-0 octal are accepted. The exact CRT names are not proven. INFERRED:
`0x00427BED` is `sscanf`.

### String table

`0x00405ED0` decodes an obfuscated string. `0x00406010` is its sibling for a
narrow output buffer.

- Entry bytes 0 and 1 are a big-endian 16-bit seed `k` (`0x00405ED8`,
  `0x00405EE3`).
- Each step is `k = ror16(k, 1) - 0x22AF` (`0x00405EE9..0x00405EEC`).
- Bytes 2 and 3, each xored with the low byte of the next `k`, give a
  big-endian length that must be `<= 0x3FF` (`0x00405F10`).
- Each payload byte from `+4` is xored with the low byte of the next `k`
  (`0x00405F45..0x00405F5D`).
- The UTF-8 result goes through `MultiByteToWideChar(65001)` (`0x00405FA6`).

The table at `0x00453D20` holds `0x26` rows of 5 language columns. Each cell
is a 16-bit offset into the blob at `0x00453EA0`. The index is
`column + 5 * row` with the column in `[0x00457B44]`
(`0x00405029..0x00405041`, bound `cmp esi,0x25` at `0x0040501C`).

Rows 0 through 25 decode to the same text in all 5 columns.

| Row | Decoded text |
| ---: | --- |
| 0 | `http://account.square-enix.com/account/content/ffxivlogin` |
| 1 | `https://secure.square-enix.com/logintest/j/login.jsp` |
| 2 | `https://secure.square-enix.com/account/` |
| 3 | `about:blank` |
| 4 | `SQEXAuthor/%s(%s; %s; %02x%08x)` |
| 5 to 14 | `Windows NT 4.0`, `Windows XP`, `Windows 2000`, `Windows Server 2003`, `Windows Vista`, `Windows 7`, `Windows 95`, `Windows 98`, `Windows Me`, `Windows %d.%d` |
| 15 | `Software\Microsoft\Internet Explorer\International` |
| 16 | `AcceptLanguage` |
| 17 to 25 | `TEST_LOGIN`, `REGION`, `LANG`, `POS`, `CIS_DIR`, `EXE_PATH`, `SESSION_ID`, `SERVER_UTC`, `HWND` |
| 26 to 37 | window title, copyright line, button labels and error texts, one per language column |

The English column of the error rows used on this page reads:

| Row | Text |
| ---: | --- |
| 30 | `Error Code:` |
| 31 | `This program cannot be used by itself.` |
| 32 | `FINAL FANTASY XIV has not been properly launched.` |
| 33 | `Timed out while waiting for FINAL FANTASY XIV to shut down.` |
| 35 | `Failed to launch FINAL FANTASY XIV.` |

ASCII and UTF-16 scans of the file find no plain URL string. This is a static
lower bound.

### Interface language

The start routine calls `0x004031A0` only when `[0x00454A3C]` is negative,
which means no `LANG` key was accepted (`0x0040263F..0x0040264A`).

`0x004031A0` opens row 15 with `RegOpenKeyExW(0x80000001, key, 0, 0x20019)`
(`0x004032B4`), reads the value named by row 16 into a `0x80`-byte buffer and
requires type 1 (`0x004032E9`). It then compares by prefix, ignoring case.

| Prefix | Index | Site |
| --- | ---: | --- |
| `ja` | 0 | |
| `en` followed by `-gb` | 2 | `0x00403351..0x00403359` |
| `en` otherwise | 1 | |
| `fr` | 3 | |
| `de` | 4 | `0x004033CC` |
| anything else, or any registry failure | 0 | `0x00403419` |

Only the first tag in the value is examined. The index is passed to the
dialog constructor `0x00403DC0` and stored at dialog `+0x154`. The dialog
initialisation copies it to the string table column `0x00457B44`
(`0x00404228..0x0040422E`).

INFERRED: `0x80000001` is `HKEY_CURRENT_USER`, `0x20019` is `KEY_READ` and
type 1 is `REG_SZ`.

### Browser host

The dialog resource `RT_DIALOG` id 102 (file offset `0x5E6FC`, extended
template, 5 items) holds these controls.

| Control id | Kind |
| ---: | --- |
| `0x3E8` (1000) | window class given as the UTF-16 string `{8856F961-340A-11D0-A96B-00C04FD705A2}` (file offset `0x5E7B0`) |
| 2 | button `Cancel` |
| `0x3E9` (1001) | button `Refresh` |
| `0x3F0` | `SysAnimate32` |
| `0x3F2` | static text |

The data exchange routine `0x00404050` binds id `0x3E8` to the wrapper at
dialog `+0x78` and id `0x3F0` to dialog `+0xF0`. The dialog initialisation
`0x00404460` sizes the browser control to `0x310` by `0x1F4`
(`0x004044B8..0x004044D0`).

The same class id is stored as binary at `0x00446FB4`. Its only reference is
`0x00401F6F` in the wrapper routine `0x00401F50`, which has no direct caller.

The resource `RT_DLGINIT` id 102 (file offset `0x60680`, size `0xAA`) holds
one record for control `0x03E8`: message `0x0376`, length `0xA0`. The 160
data bytes contain no URL.

The event sink map at `0x00447280` has three entries for control `0x3E8`.

| DISPID | Handler |
| ---: | --- |
| `0xFA` (250) | `0x00404E20` |
| `0x103` (259) | `0x004047D0` |
| `0x111` (273) | `0x00404EC0` |

Application code calls the dispatch helper `0x00411CEA` at two sites only:
`0x00404F9F` with DISPID 500 and `0x00404794` with DISPID `0x69`. No browser
property is set through the wrapper.

The following were searched for and not found. All are static lower bounds.

- The little-endian interface ids of `IDocHostUIHandler`,
  `IDocHostUIHandler2`, `IDocHostShowUI`, `ICustomDoc`, `IOleCommandTarget`,
  `IServiceProvider`, `IInternetSecurityManager`, `IHTMLWindow2`,
  `IHTMLDocument3`, `IDispatchEx`, `IAxWinAmbientDispatch`, `IHttpNegotiate`
  and `DWebBrowserEvents2`, by byte scan of the whole file.
- The text `external`, `GetExternal`, `window.external` and `javascript`, in
  ASCII and UTF-16, ignoring case.
- The immediates `0xFFFFEA78`, `0xFFFFEA77` and `0xFFFFEA83` in `.text`,
  which are the ambient property ids -5512, -5513 and -5501.
- An application caller of the property-set helper `0x00411D11`. Only library
  code calls it.
- A method-name table or a custom URL scheme string.

The dialog vtable `0x004475FC` has application routines at slots `+0x04`,
`+0x08`, `+0x28`, `+0x3C`, `+0xF4`, `+0xF8`, `+0xFC`, `+0x100`, `+0x134`,
`+0x148`, `+0x150` and `+0x154`. None is a dispatch-map or control-site
override.

### User-Agent

`0x00404320` runs before the first navigation (call at `0x00404561`).

- It formats `%u.%u.%u` with 2, 0, 0 (`0x00404378..0x0040438A`).
- It picks a locale from the pointer table `0x00454C3C` by dialog `+0x154`.
  An index of 5 or more becomes 0. The entries are `ja-jp`, `en-us`, `en-gb`,
  `fr-fr`, `de-de`.
- It calls `0x004060B0`, which maps `GetVersionExW` to one of rows 5 through
  13 or to the fallback row 14, and formats row 4 with the version, the
  operating system name, the locale, a check byte and a 32-bit value
  (`0x0040636E`).
- It installs the result with `UrlMkSetSessionOption(0x10000001, str, len, 0)`
  (`0x0040440E`).

The 32-bit value is `h = rol32(h, 8) xor byte` over a 20-byte digest
(`0x004062AB..0x004062E5`). The check byte is the negated sum of the four
bytes of `h` (`0x004062E7..0x00406303`).

The digest routine `0x004020B0` starts from the words `67452301`, `EFCDAB89`,
`98BADCFE`, `10325476`, `C3D2E1F0`. Its input is, in order:

1. the output of `GetComputerNameExW` with type 1
2. for each `GetIfTable` row with type 6, a 6-byte physical address whose
   first byte is 0, and a description of at least `0x10` bytes: the 6 address
   bytes and the description (`0x00401FF0`)
3. the 2 bytes `v2` (`0x00447118`)

The header therefore has this shape:

```text
SQEXAuthor/2.0.0(<OS name>; <locale>; <2 hex digits><8 hex digits>)
```

### Navigation

`0x00404FD0` decodes the string table row in `ESI` and passes the string
unchanged to `0x00404EF0`. That routine calls the dispatch helper on the
wrapper at dialog `+0x78` with DISPID `0x1F4` (500) and five arguments: the
URL as a string, the integer `0x86`, and three null pointers. Nothing is
appended to the URL. It has no query string, and the region is not sent.

A relative-call scan of `.text` finds three callers.

| Call site | Row | Condition |
| --- | --- | --- |
| `0x0040456C` | 3, `about:blank` | dialog initialisation |
| `0x0040482E` | 1 when `[0x00454A28] > 0`, else 0 | first document completion (`0x00404820..0x0040482C`) |
| `0x00404C16` | 3, `about:blank` | after a hand-off read, only when `[0x00454A30] <= 0` and `[0x00454A24] == 0` |

Row 2 has no navigation caller.

The handler for DISPID 250, `0x00404E20`:

- When the URL argument is a string whose first 4 characters match `http`
  ignoring case (`0x00404E25..0x00404E49`), it copies the URL to dialog
  `+0x148`. If dialog `+0x144` is 0 it sets it to 1 and sends message `0x465`
  to the animation control (`0x00404E77..0x00404E9D`).
- On every path it ORs 2 into the flags argument (`0x00404EAB`) and writes 0
  to the cancel argument (`0x00404EB0`).
- It blocks no navigation. There is no URL allow list.

The handler for DISPID 273, `0x00404EC0`, calls
`ShellExecuteW(dialog window, "open", fifth argument, NULL, NULL, 5)` and
writes 1 to the cancel argument (`0x00404EC0..0x00404EDE`). There is no
scheme check.

The message map at `0x00447338` routes command id `0x3E9` to `0x00404730`
and id 2 to `0x004047C0`. `0x00404730` acts only when dialog `+0x144` is 0
and the saved URL at dialog `+0x148` is not empty
(`0x00404753..0x00404766`). It then calls the dispatch helper with DISPID
`0x69` (105) and the integer 3 (`0x00404768..0x00404794`).

The dialog message filter `0x004046C0` drops message `0x100` with key `0x0D`
when it is addressed to the browser window, and message `0x100` with key
`0x1B` for any window (`0x004046CE..0x004046FA`). The wrapper's own filter
`0x004050A0` drops messages `0x204` through `0x206`.

The window title is row 26 followed by ` ver.%u.%u.%u.%u` with 2, 0, 0,
`0x6A` (`0x0040424B..0x0040425A`). When `HWND` is nonzero it also appends
` [DevMode hWnd=0x%p]` (`0x0040425F..0x00404271`).

### Hand-off element

The handler for DISPID 259 is `0x004047D0`.

A counter at dialog `+0x164` is incremented on every call
(`0x0040480B..0x00404818`). When its old value was 0 the handler only starts
the navigation to row 0 or row 1 and returns.

On later calls the event URL must match `http` in its first 4 characters
under the case-folding compare `0x00426D87` (`0x00404859..0x00404876`). Both
`http` and `https` pass. `about:blank` does not. The handler then stops the
animation (message `0x465`, `0x0040487C..0x00404898`) and performs these
interface calls on the event's dispatch pointer.

| Step | Interface id queried | Slot called | Site |
| ---: | --- | --- | --- |
| 1 | `{D30C1661-CDAF-11D0-8A3E-00C04FC9E26E}` (`0x00447758`) | `+0x48` | `0x004048B3`, `0x004048F4` |
| 2 | `{332C4425-26CB-11D0-B483-00C04FD90119}` (`0x004454FC`) | `+0x20` | `0x00404913`, `0x00404930` |
| 3 | | `+0x30` with the string `x-sqexauth` (`0x00447470`) | `0x00404946`, `0x0040498F` |
| 4 | `{3050F21F-98B5-11CF-BB82-00AA00BDCE0B}` (`0x004454EC`) | `+0x24`, result must be `> 0` | `0x004049D9..0x004049DF` |
| 5 | | `+0x2C` with two integer 0 arguments | `0x00404A5F` |
| 6 | `{3050F1FF-98B5-11CF-BB82-00AA00BDCE0B}` (`0x004454DC`) | `+0x20`, four times, flag 0 | `0x00404A8C` |

The four calls of step 6 pass the wide literals `sid` (`0x00447488`), `lang`
(`0x00447490`), `region` (`0x0044749C`) and `utc` (`0x004474AC`).

Each result is used only when the call returned 0 and the result type word
is 8 (`0x00404ACF`, `0x00404B01`, `0x00404B33`, `0x00404B95`). Otherwise the
stored value keeps its earlier content.

| Attribute | Stored at | Conversion | Default |
| --- | --- | --- | --- |
| `sid` | wide string at `0x00457BF8` (application object `0x00457B50` `+0xA8`) | copied by `0x00405260` (`0x00404ADB`) | empty |
| `lang` | string at `0x00457BFC` (`+0xAC`) | copied (`0x00404B0D`) | empty |
| `region` | dword at `0x00457C00` (`+0xB0`) | `0x00427633`, base 10 | 1 (`0x0040225E`) |
| `utc` | 64-bit value at `0x00457C08` (`+0xB8`) | cut to the first 10 characters when longer (`cmp eax,0xA` at `0x00404BC2`, cut by `0x004050D0`), then `0x00427638`, base 10 | 0 |

No length, character set, range or checksum test is applied to `sid`,
`region` or `utc`.

After the reads:

- When `[0x00454A30] > 0` (`EXE_PATH` length) or `[0x00454A24] != 0`
  (`HWND`), the handler sets dialog `+0x168` to 1 and calls dialog vtable
  slot `+0x150` (`0x00404C2E..0x00404C44`). That slot is `0x00404710`, which
  ends the dialog with result 1.
- Otherwise it navigates to `about:blank` (`0x00404C16`) and the dialog stays
  open.

This completion runs whenever an `x-sqexauth` element was found and step 6
obtained its interface. It runs even when `sid` is missing or is not a
string.

### Exit paths

#### `HWND` mode, dialog result 1

Site `0x004026A2..0x004027AF`, taken when `[0x00454A24] != 0`.

- `n` is the character length of the `sid` string divided by 2, capped at
  `0x1C` (28) (`0x004026AA..0x004026C9`).
- Each output byte is `(hi << 4) | lo` from two consecutive characters
  through `0x004021C0`. That routine maps `0-9`, `A-F` and `a-f`, and returns
  0 for any other character (`0x00402754..0x0040278B`). An odd trailing
  character is dropped.
- It builds the 12-byte structure `0x53510001`, `n`, buffer pointer and calls
  `SendMessageW(HWND, 0x4A, 0, &structure)` (`0x004027AF`).

Only the `sid` is sent. `lang`, `region` and `utc` are not.

#### `HWND` mode, dialog result 2

Site `0x004027C9..0x004027EA`. The call is
`SendMessageW(HWND, 0x4A, 0, &structure)` with the structure `0x53510000`,
0, 0.

Result 2 with `HWND` 0, and any result other than 1 and 2, sends nothing and
launches nothing.

#### `EXE_PATH` mode, dialog result 1

`0x00402820` runs when the result is 1 and `HWND` is 0. A new codec object
receives four entries through `0x00407210`, which strips spaces from key and
value.

| Key | Row | Value |
| --- | ---: | --- |
| `SESSION_ID` | 23 | the `sid` string, narrowed |
| `LANG` | 19 | the page's `lang` string |
| `REGION` | 18 | `%d` of the page's `region` |
| `SERVER_UTC` | 24 | `%llu` of the page's `utc` |

These are the values the page supplied, not the `LANG` and `REGION` launch
arguments. `HWND`, `POS`, `TEST_LOGIN`, `CIS_DIR` and `EXE_PATH` are not
forwarded.

The encoder `0x00406A10`:

- First calls `0x00407B00`, which stores `GetTickCount` formatted with
  `%llu` under the key held at object `+0x9C`. The constructor builds that
  key from the characters `0x20` and `0x54` (`0x00406751`, `0x0040679E`), so
  the key is a space and `T`.
- Writes space and `/` before every entry except the first, and space and
  `=` between key and value (`0x00406B08`, `0x00406B74`, `0x00406BF7`,
  `0x00406C63`).
- Resets the check character to `0x21` and calls the key routine with mode 2
  and length 8 (`0x00406D08..0x00406D13`).
- Encrypts the plaintext and its terminator in whole 8-byte blocks,
  `(len + 1) >> 3` of them. Bytes past the last whole block stay unencrypted
  (`0x00406D54..0x00406D76`).
- Encodes with the table at `0x00453BA0`, which ends in `-` and `_`, and
  pads with `=`.
- Emits the prefix at object `+0x64` (`0x00406D86..0x00406DA3`), the encoded
  payload, the check character (`0x00406E3F..0x00406E52`) and `////`
  (`0x00406E57..0x00406E60`).

The emitted form is:

```text
sqex0002<encoded payload><check character>////
```

The command line is the descrambled `EXE_PATH` (`0x00405DD0`), one space,
then the encoded argument widened (`0x00402DAE..0x00402E01`). The path is not
quoted. The call is
`CreateProcessW(NULL, cmdline, NULL, NULL, FALSE, 0x20, NULL, NULL, &si, &pi)`
with a startup structure of size `0x44` and all other fields zero
(`0x00402E09..0x00402EA3`). On success both handles are closed and the
routine does not wait.

On failure it takes `GetLastError`, decodes row 35 and row 30 and calls
`FormatMessageW`.

#### Process result

The caller of the start routine at `0x0043D4BA` takes the process return
value from application vtable slot `+0x68` (`0x0043D4D2`). That slot holds
the library routine `0x004148F5`, with no application override. The
application has no exit code that depends on the outcome.

The import names contain no `CreateFileMapping`, `OpenFileMapping`,
`MapViewOfFile` or `CreatePipe`. `GetStdHandle`, `WriteFile` and
`WriteConsole` are referenced only from library code, none from
`0x00401000..0x0040AE00`. These are static lower bounds.

## Interpretation

Every statement in this section is INFERRED.

- The control class id is `CLSID_WebBrowser`. The control is created by the
  MFC control container from the dialog template and attached by data
  exchange. `CoCreateInstance` is not among the import names.
- Message `0x0376` is the MFC load-from-stream message, and the 160-byte
  stream is the resource editor's default persistence for the control. With
  no ambient override, no host interface and no `put_Silent` found, script
  error dialogs and security zone behaviour are the control defaults. The
  stream was not compared with a reference.
- DISPID 500 is `Navigate2`. The flags `0x86` are `navNoHistory`,
  `navNoReadFromCache` and `navEnforceRestricted`. The three nulls are the
  target frame, post data and headers.
- DISPIDs 250, 259 and 273 are `BeforeNavigate2`, `DocumentComplete` and
  `NewWindow3`. The fifth argument of the last is the URL, so links that
  would open a new window open in the system default handler.
- DISPID 105 with 3 is `Refresh2` with a complete refresh.
- Message `0x465` is the animation control's play message. Messages `0x204`
  through `0x206` are the right mouse button messages, so the browser context
  menu is suppressed. Keys `0x0D` and `0x1B` are Enter and Escape.
- The hand-off steps are `IWebBrowser2::get_Document`,
  `IHTMLDocument2::get_all`, `IHTMLElementCollection::tags`, `get_length`,
  `item`, and `IHTMLElement::getAttribute`. Result type 8 is a string. The
  hand-off is the first `x-sqexauth` element in the document, read when the
  document completes.
- `0x00427633` is a wide decimal string-to-long and `0x00427638` is its
  64-bit form. The 10-character cut turns a 13-digit millisecond time into
  seconds.
- The digest is SHA-1 and option `0x10000001` is the urlmon User-Agent
  option, which applies to the whole process. The interface language reaches
  the web host only through this header.
- Message `0x4A` is `WM_COPYDATA`. The structure is `dwData`, `cbData`,
  `lpData`. `0x53510001` carries the session bytes and `0x53510000` is a
  cancel notice. Result 2 comes from the Cancel button (id 2 to `0x004047C0`
  to vtable slot `+0x154`, `0x00404720`). The receiver is the game client,
  whose handler for `0x53510001` is described under
  [session id](lobby-launch-argument.md#session-id).
- Creation flag `0x20` is `NORMAL_PRIORITY_CLASS`.
- `[0x00456D28]` is the CRT argument count. `0x0043D4BA` is in the MFC entry
  routine and `0x004148F5` is the default exit routine that returns the
  `wParam` of the thread's last pumped message. The paths that only show a
  message box exit with 0.
- The plaintext order is the tick entry first, then the other entries,
  because the list is an ordered map and its key begins with a space.

## Consequences for a server or client implementation

These follow from the observations above.

- A compatible login page must be served over `http` or `https`. At document
  completion its first `x-sqexauth` element must carry the result as
  attributes:

  ```text
  <x-sqexauth sid="..." lang="..." region="1" utc="1234567890"></x-sqexauth>
  ```

- `region` and `utc` are decimal text. `utc` is cut to 10 characters.
  Missing attributes fall back to region 1, utc 0 and empty strings.
- A page that contains the element ends the dialog even without `sid`. A
  page that must not complete the login, such as a form or an error page,
  must not contain the element.
- In `HWND` mode the `sid` is consumed as hexadecimal text. At most 56
  characters are used, giving 28 bytes. A `sid` that is not hexadecimal
  arrives as zero nibbles.
- In `EXE_PATH` mode the `sid` text is forwarded as `SESSION_ID` with spaces
  removed. The game client keeps at most 56 bytes of it.
- The login URL is fixed in the string table. The executable accepts no URL,
  host or query parameter from its launch argument. `TEST_LOGIN` above 0
  selects row 1 and is the only selector.
- The request carries no language or region parameter. A server can read the
  interface language only from the `SQEXAuthor` User-Agent locale.
- A program that starts this executable must pass one argument with the
  literal prefix `sqex0001` or `sqex0002`, a tick inside the 60000 ms window,
  and either `EXE_PATH` or a nonzero `HWND`. The numeric modes that
  `ffxivgame.exe` accepts for its own argument do not apply here.
- `EXE_PATH` is placed unquoted at the start of the new command line, so a
  path with spaces is split by the usual `CreateProcessW` rules.
- The launching program cannot learn the outcome from the exit code, standard
  output or shared memory. It learns it from `WM_COPYDATA` in `HWND` mode, or
  not at all in `EXE_PATH` mode.

## Unknowns and limits

- The numeric exit code on the dialog paths. It comes from the same library
  mechanism for both results and cannot be fixed statically.
- The layout of the failure message shown after `FormatMessageW`, past
  `0x0040305E`.
- MFC's built-in control-site code was not audited routine by routine. An
  interface id assembled at run time would not appear in the byte scans.
- The purpose of the `REGION` and `CIS_DIR` launch keys. No reader was found.
- What the retail web host returned, including the real form of `sid`,
  `lang` and `utc`. No page content is in the executable.
- Which program emitted the `sqex0001` form and which passed `EXE_PATH`.
- All observations are static. No control was created, no page was loaded
  and no process was launched for this page.
