# Sqex::Http client in the game executable

Retail 1.23b `ffxivgame.exe` holds one HTTP client, the `Sqex::Http` classes
over WinHTTP. The executable is 15996808 bytes, its SHA-256 is
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, and its
PE32 image base is `0x00400000`. All addresses are VAs.

The facts come from static analysis with the Ghidra 12.1.4 decompiler and its
disassembly listing. Decompiled views were used to follow branches, and each
claim was read from the instructions and the referenced data. The import
table, relative call targets and stored pointers were also scanned in the raw
image bytes. Results are static and were not checked in a running client.
Class names are the RTTI names in
[`config/ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json).

## What the page covers

- The WinHTTP functions the image imports and where each is called.
- The `Sqex::Http::HttpClient` and `Sqex::Http::HttpRequest` objects.
- Session, connect and request arguments, and the options set.
- The send path, the asynchronous event flow and the response parse.
- Error codes, threading and shutdown order.
- Every user of the client in the image.

The request and response of the version check itself are on
[ingame-patch-version-check.md](ingame-patch-version-check.md). The
`ffxivboot.exe` counterpart is on
[boot-version-check-and-patch-list.md](boot-version-check-and-patch-list.md).

## Static evidence

### API family

The import directory names `WINHTTP.dll` and holds no `WININET` or `URLMON`
descriptor. Twelve WinHTTP functions are imported. Every call site lies in
`0x00D3CA10..0x00D40340`.

| Function | IAT slot | Call sites |
| --- | --- | --- |
| `WinHttpQueryHeaders` | `0x00F3E514` | `0x00D3F116`, `0x00D3F177` through a register loaded at `0x00D3F0FF` |
| `WinHttpQueryDataAvailable` | `0x00F3E518` | `0x00D3F1BC`, `0x00D3FB24` |
| `WinHttpReadData` | `0x00F3E51C` | `0x00D3F2AB` |
| `WinHttpOpen` | `0x00F3E520` | `0x00D3CD0F`, `0x00D3CD86` |
| `WinHttpConnect` | `0x00F3E524` | `0x00D3CACD` |
| `WinHttpOpenRequest` | `0x00F3E528` | `0x00D40298` |
| `WinHttpSetOption` | `0x00F3E52C` | `0x00D40313` |
| `WinHttpSendRequest` | `0x00F3E530` | `0x00D3FE1D` |
| `WinHttpWriteData` | `0x00F3E534` | `0x00D3F62F` |
| `WinHttpReceiveResponse` | `0x00F3E538` | `0x00D3F677` |
| `WinHttpCloseHandle` | `0x00F3E53C` | `0x00D3D3D0`, and `0x00D3F3DC`, `0x00D3F3F3` through a register loaded at `0x00D3F3D3` |
| `WinHttpSetStatusCallback` | `0x00F3E540` | `0x00D3F3C5`, `0x00D4032F` |

`WinHttpAddRequestHeaders`, `WinHttpSetTimeouts`, `WinHttpCrackUrl`,
`WinHttpQueryOption` and `WinHttpSetCredentials` are not imported.

### HttpClient object

The constructor `0x00D3CB50` stores vtable `0x011128E8` (`0x00D3CB7F`). Its
only caller is `0x0087968A` in the `PatchPhaseControl` constructor, and the
object sits at control `+0x2128`.

| Offset | Content | Evidence |
| --- | --- | --- |
| `+0x04` | `Sqex::Thread::Mutex`, built by `0x004588E0` with spin count 5 | `0x00D3CB85` |
| `+0x20` | Session handle, zeroed by the constructor | `0x00D3CB8F`, `0x00D3CD15` |
| `+0x24` | Agent string, default `SQUARE ENIX HTTP CLIENT 0.1` (`0x011128B4`) | constructor |
| `+0x40` | String, default empty (`0x011128D0`) | constructor |
| `+0x5C` | List container, sentinel at `+0x60`, count at `+0x64` | constructor |
| `+0x68` | List container, sentinel at `+0x6C`, count at `+0x70` | constructor |

### Session open

`0x00D3CC10` takes the mutex and tests `+0x20` at `0x00D3CC69`. A nonzero
handle records error `0x2725` (`0x00D3CE28`) and returns 0 with no WinHTTP
call. Otherwise the routine copies settings `+0x00` to `+0x24` and settings
`+0x1C` to `+0x40`, then selects on the size of the second string
(`0x00D3CD00`).

| Second string | Call | Arguments |
| --- | --- | --- |
| Empty | `0x00D3CD0F` | `WinHttpOpen(agent, 1, NULL, NULL, 0x10000000)` |
| Not empty | `0x00D3CD86` | `WinHttpOpen(agent, 3, string, L"<local>", 0x10000000)` |

Access type 1 is `WINHTTP_ACCESS_TYPE_NO_PROXY` and 3 is
`WINHTTP_ACCESS_TYPE_NAMED_PROXY`. The flag `0x10000000` is
`WINHTTP_FLAG_ASYNC`. The bypass literal `<local>` is at `0x011128D4`. The
handle is stored at `+0x20` and the routine returns 1 only when it is nonzero
(`0x00D3CDD2..0x00D3CDD7`). No error code is recorded on this path when
`WinHttpOpen` returns NULL.

The only caller is `0x0087BB5F`. It passes control `+0x20F0`, which
`0x0087966A` builds from `FINAL FANTASY XIV Patch Client` (`0x010504F4`) and
an empty string (`0x01050003`).

### URL parse and connect

The URL parser `0x00D409D0` fills four strings: scheme `+0x00`, host `+0x1C`,
port `+0x38` and path `+0x54`.

- The scheme is the text before the first `://` (`0x011130C8`, searched at
  `0x00D409EB`). A URL without it returns false.
- The host is the text up to the first `:` or `/` (set `0x011130C4`, searched
  at `0x00D40A23`). A URL with neither returns false.
- When that character is `:` (`0x00D40A42`), the port is the text up to the
  next `/` (`0x00D40A4F`). A missing `/` returns false.
- Otherwise the port is `80` (`0x011130C0`) for the scheme `http`
  (`0x01067288`) and `443` (`0x011130B4`) for `https` (`0x011130B8`). It stays
  empty for any other scheme.
- The path is the rest of the text from `/`, including any query
  (`0x00D40AC0..0x00D40AC3`). A branch at `0x00D40AD1..0x00D40ADB` assigns the
  one-byte literal `/` at `0x00F69508` instead.

`0x00D3CA10` calls `WinHttpConnect` at `0x00D3CACD` with the session handle
from client `+0x20` (`0x00D3CAC8`), the host string converted to wide text, a
16-bit port and a reserved 0. The port is the zero-extended low word of the
result of the CRT routine `0x009D6FDD` over the port string. The handle
returns to `0x00D40115`, which stores it at request `+0x84`.

### Request open

`0x00D40080` takes a URL and a verb. A null argument records `0x271D`
(`0x00D403DD`). The state at `+0x44` must change from 0 to 1 by a compare and
exchange, else `0x2712` is recorded (`0x00D4015D`).

`WinHttpOpenRequest` is called once, at `0x00D40298`, with the connect handle
from `+0x84`, the verb as wide text, the path string as wide text, and NULL
for the version, the referrer and the accept types. The handle is stored at
`+0x88` (`0x00D402A0`).

The flags argument is computed at `0x00D4027E..0x00D4028B`. The sequence
compares a register with the immediate `0x01112FE0` and yields `0x00800000`,
`WINHTTP_FLAG_SECURE`, on equality and 0 otherwise. The register holds the
character buffer pointer of the parsed scheme string, either its inline buffer
or its heap pointer, chosen by the capacity test at
`0x00D40269..0x00D40274`. `0x01112FE0` is the address of a literal `https`.
The compare is of two addresses, not of text. No other flag bit is set.

`WinHttpSetOption` is called once, at `0x00D40313`, with option `0x2D`,
`WINHTTP_OPTION_CONTEXT_VALUE`, the address of a local that holds the request
object pointer (`0x00D4030F`), and length 4. A failure takes the open error
path at `0x00D402A8`.

`WinHttpSetStatusCallback` follows at `0x00D4032F` with callback `0x00D3F480`
and notification mask `0x007E4000`. Its return value is not checked. The state
then moves from 1 to 2.

| Mask bit | WinHTTP status |
| --- | --- |
| `0x00004000` | `REDIRECT` |
| `0x00020000` | `HEADERS_AVAILABLE` |
| `0x00040000` | `DATA_AVAILABLE` |
| `0x00080000` | `READ_COMPLETE` |
| `0x00100000` | `WRITE_COMPLETE` |
| `0x00200000` | `REQUEST_ERROR` |
| `0x00400000` | `SENDREQUEST_COMPLETE` |

### HttpRequest object

The request vtable is `0x011130B0` and the constructor is `0x00D40420`. The
create routine `0x00D3D120` allocates `0x14C` bytes (`0x00D3D193`) and records
`0x271E` when the client has no session (`0x00D3D169`).

| Offset | Content |
| --- | --- |
| `+0x04`, `+0x0C`, `+0x14`, `+0x1C`, `+0x24`, `+0x2C`, `+0x34` | Callback slots, used as described under the event pump |
| `+0x40` | Thread id, initial `0xFFFFFFFF` (`0x00D405AD`) |
| `+0x44` | State, changed with interlocked operations |
| `+0x64` | Verb string |
| `+0x80` | Byte argument 5 of send |
| `+0x84` | Connect handle |
| `+0x88` | Request handle |
| `+0x8C` | `Sqex::Http::HttpStatusLine` |
| `+0xD8` | `Sqex::Http::HttpHeader` |
| `+0xEC` | Received byte total |
| `+0xF0` | Receive buffer, sized to `0x400` bytes (`0x00D40633`, `0x00D40B90`) |
| `+0x100` | Upload buffer, sized to `0x400` bytes |
| `+0x110`, `+0x114` | Total and remaining upload lengths |
| `+0x11C` | `Sqex::Thread::Queue<Sqex::Http::Event*>`, vtable `0x01113054`, capacity `0x100`, named `http request` |
| `+0x138` | Saved error holder, with the tested field at `+0x148` |

### Send

`0x00D3FCD0` takes five arguments: header text, optional data, data length,
total length and a byte. It calls `WinHttpSendRequest` at `0x00D3FE1D` with
the request handle, the header text as wide text or NULL, its wide length or
0, the data pointer, the data length, the total length and the request object
as context.

- State 0 records `0x2718` (`0x00D3FF03`). Any other state except 2 records
  `0x2714` (`0x00D3FD33`). The state moves from 2 to 3 by compare and
  exchange.
- A total length below the data length, or a data pointer with length 0,
  records `0x271D` (`0x00D3FEE5`) and moves the state back to 2.
- The routine stores the byte at `+0x80`, the total at `+0x110` and the total
  minus the data length at `+0x114`.
- A failed `WinHttpSendRequest` passes `GetLastError` to `0x004568F0`
  (`0x00D3FE27..0x00D3FE2E`).
- A nonzero byte returns at once. A zero byte calls `0x00D3FC30` with 6, which
  pumps the request's queue on the calling thread with `Sleep(1)` until the
  state is 6, and then fails when `+0x148` is nonzero.

Both callers in the image, `0x009037E6` and `0x008FB7C8`, pass
`(NULL, NULL, 0, 0, 1)`.

### Status callback

The WinHTTP callback `0x00D3F480` takes the request object as its context. It
queues event objects at request `+0x11C` and makes three kinds of WinHTTP
call. A push to a full queue retries through `0x008EDBF0` with
`SwitchToThread`.

| Status | Handler | Queued event, type | Other action |
| --- | --- | --- | --- |
| `SENDREQUEST_COMPLETE` | `0x00D3F010` | `SendRequestHeaderCompleteEvent` (`0x0111300C`), 0 | None |
| `WRITE_COMPLETE` | `0x00D3F070` | `WriteCompleteEvent` (`0x01113004`), 1 | None |
| `HEADERS_AVAILABLE` | `0x00D3F0D0` | `ReceiveHeaderEvent` (`0x01113014`), 2 | `WinHttpQueryHeaders` twice, then `WinHttpQueryDataAvailable` at `0x00D3F1BC` |
| `DATA_AVAILABLE`, count 0 | `0x00D3F210` | `ReceiveCompleteEvent` (`0x01113024`), 4 | None |
| `DATA_AVAILABLE`, count above 0 | `0x00D3F210` | None | `WinHttpReadData` at `0x00D3F2AB` |
| `READ_COMPLETE` | `0x00D3F2D0` | `ReceiveDataEvent` (`0x0111301C`), 3, byte count at `+8` | None |
| `REQUEST_ERROR` | `0x00D3F340` | `AsyncErrorEvent` (`0x0111302C`), 5, result at `+8`, error at `+0xC` | None |

Every other status, including the subscribed `REDIRECT`, returns at
`0x00D3F50B` without action. Type 6 is `CancelEvent` (`0x01113034`), created
by the cancel routine `0x00D3FF40`.

`0x00D3F0D0` calls `WinHttpQueryHeaders` with info level `0x16`,
`WINHTTP_QUERY_RAW_HEADERS_CRLF`. The call at `0x00D3F116` passes a NULL
buffer and accepts failure only with `GetLastError` `0x7A`. The call at
`0x00D3F177` reads into the event's buffer. No other info level is queried in
the image.

`0x00D3F210` reads `min(available, [+0xF8] - [+0xF4])` bytes into the buffer
at `+0xF4`.

### Event pump

The client update `0x00D3CE70` locks the client and calls `0x00D3FC00` for
each request in the list at `+0x5C` and in the list at `+0x68`. `0x00D3FC00`
stores `GetCurrentThreadId` at request `+0x40` on its first run
(`0x00D3FC12`) and calls the pump `0x00D3F930`.

The pump runs only in states 3 to 5 (`0x00D3F971`). It dispatches on the event
type through the seven-entry table at `0x00D3FBDC`.

| Type | Target | Action |
| --- | --- | --- |
| 0, 1 | `0x00D3F9BF` | Calls `0x00D3F510`. With `+0x114` above 0 and a verb equal to `POST` (`0x01112FEC`) or `PUT` (`0x01112FF4`), callback `+0x0C` fills the upload buffer and `WinHttpWriteData` follows at `0x00D3F62F`. A count above the remaining count records `0x271C` (`0x00D3F5E4`). Otherwise the state moves 3 to 4, callback `+0x04` runs, and `WinHttpReceiveResponse` follows at `0x00D3F677`. |
| 2 | `0x00D3F9CD` | Empty header text records `0x2715`. `0x00D3E0F0` parses the status line into `+0x8C`, failure `0x2716`. `0x00D3E900` parses the header block after the first CRLF into `+0xD8`, failure `0x2717`. Callback `+0x14` receives the request, the status line and the header. The state moves 4 to 5. |
| 3 | `0x00D3FAC6` | Adds the count to `+0xEC`. Callback `+0x1C` receives the buffer and the count. `WinHttpQueryDataAvailable` follows at `0x00D3FB24`. |
| 4 | `0x00D3FB3C` | Callback `+0x24` receives the total at `+0xEC`. The state moves 5 to 6. |
| 5 | `0x00D3FB61` | Passes the event's error to `0x004568F0`, then records `0x2719` (`0x00D3FB6A`). |
| 6 | `0x00D3FB79` | Records `0x2711`. |

A callback that returns false while the error stack is empty adds `0x271F`
(`0x00D3F5C1`, `0x00D3FA84`, `0x00D3FB0D`). On failure `0x00D3F410` forces
state 6, calls callback `+0x2C` and callback `+0x34` with the top error code
from `0x00456470`, and saves the error at `+0x138`. Each state change through
`0x00D40770` calls `+0x2C` with the request, the new state and the old state.

### Status line parse

`0x00D3E0F0` finds a line feed (`0x00D3E14D`) that must follow a carriage
return. It cuts tokens with `0x00D3E080`.

| Delimiter | Destination in `HttpStatusLine` |
| --- | --- |
| `/` | Protocol name string at `+0x04` |
| `.` | Integer at `+0x20` |
| Space | Integer at `+0x24` |
| Space | Integer at `+0x28`, the status code |
| Carriage return | Reason text string at `+0x2C` |

The line length is stored at `+0x48` (`0x00D3E28B`). The status code is this
parse of the first raw header line. The image makes no WinHTTP query for a
status code, as the only `WinHttpQueryHeaders` info level is `0x16`.

### Error codes

Codes recorded as immediates in `0x00D3C800..0x00D40C00`:

| Code | Condition | Site |
| --- | --- | --- |
| `0x2711` | `CancelEvent` processed | `0x00D3FB79` |
| `0x2712` | Request open when the state is not 0 | `0x00D4015D` |
| `0x2714` | Send in a state other than 0 or 2. Result query `0x00D3EF10` in an active state | `0x00D3FD33`, `0x00D3EF83` |
| `0x2715` | Empty header text | `0x00D3F9E7` |
| `0x2716` | Status line parse failure | `0x00D3FA29` |
| `0x2717` | Missing CRLF or header block parse failure | `0x00D3FABC` |
| `0x2718` | Send or result query in state 0 | `0x00D3FF03`, `0x00D3EF5D` |
| `0x2719` | Asynchronous WinHTTP error, recorded after the mapped OS error | `0x00D3FB6A` |
| `0x271C` | Upload callback reported more bytes than remain | `0x00D3F5E4` |
| `0x271D` | Bad arguments to request open or send | `0x00D403DD`, `0x00D3FEE5` |
| `0x271E` | Create request with no session | `0x00D3D169` |
| `0x271F` | A callback returned false with an empty error stack | `0x00D3F5C1`, `0x00D3FA84`, `0x00D3FB0D` |
| `0x2721` | Result query in state 1 or 2 | `0x00D3EF70` |
| `0x2725` | Client open when already open | `0x00D3CE28` |

No site for `0x2713`, `0x271A`, `0x271B` or `0x2720` was found. The method was
a scan for push immediates plus a 4-byte value scan of that range, so this is
a static lower bound.

OS errors pass through `0x004568F0`. That routine calls `0x0045B420`, which
rewrites the value in place and returns true for four inputs.

| Input | Windows name | Output |
| --- | --- | --- |
| `0x70` (112) | `ERROR_DISK_FULL` | `0x29D7` |
| `0x2EE2` (12002) | `ERROR_WINHTTP_TIMEOUT` | `0x2723` |
| `0x2EE5` (12005) | `ERROR_WINHTTP_INVALID_URL` | `0x2722` |
| `0x2EE7` (12007) | `ERROR_WINHTTP_NAME_NOT_RESOLVED` | `0x2724` |

Every other value is unchanged and returns false. For a mapped value
`0x004568F0` clears the error stack and pushes the mapped code through
`0x00456060`. For an unmapped value it calls `0x00456590` with `0x4DBC` and
the raw value. `Sqex::Http` feeds it `GetLastError` at `0x00D3F640`,
`0x00D3F688`, `0x00D3FB35`, `0x00D3FE2E`, `0x00D4012B` and `0x00D402AF`, and
the `AsyncErrorEvent` error at `0x00D3FB65`. Codes `0x2722`, `0x2723` and
`0x2724` arise only from this mapping. The
[patch dialog chooser](ingame-patch-version-check.md) tests `0x2723` and
`0x2724`.

### Threading

No instruction in `0x00D3C800..0x00D40C00` references a thread creation
import. The method was a scan for direct IAT slot references, so this is a
static lower bound.

The status callback `0x00D3F480` queues events and issues
`WinHttpQueryHeaders`, `WinHttpQueryDataAvailable` and `WinHttpReadData`. The
seven callback slots are called from the pump `0x00D3F930`, so on the thread
that calls it.

The client update `0x00D3CE70` has two callers by a relative call scan:
`0x0087C2D9`, the first call of the `PatchPhaseControl` update `0x0087C2D0`,
and `0x00D3D3B5` in the client close loop. A send with byte argument 0 pumps
on the sending thread instead.

### Shutdown

Client close `0x00D3D330` runs three steps.

1. While the count at `+0x64` is nonzero it closes the first request through
   `0x00D3D210`. That routine calls request close `0x00D3FFF0`, unlinks the
   request, and deletes it when its state is 0 or moves it to the list at
   `+0x68`.
2. While the count at `+0x70` is nonzero it calls the update `0x00D3CE70` and
   `Sleep(1)` when nothing was processed (`0x00D3D3A7..0x00D3D3C6`).
3. It calls `WinHttpCloseHandle` on the session handle (`0x00D3D3D0`).

Request close `0x00D3FFF0` loops until the state is 0. State 6 or 2 is swapped
to 0 by compare and exchange, callback `+0x2C` runs, and `0x00D3F3B0` releases
the handles. States 3 to 5 first call cancel `0x00D3FF40`, which queues a
`CancelEvent` and pumps in place only for a request sent with byte argument 0.

`0x00D3F3B0` works in this order: `WinHttpSetStatusCallback` with a NULL
callback (`0x00D3F3C5`), `WinHttpCloseHandle` on the connect handle at `+0x84`
(`0x00D3F3DC`), `WinHttpCloseHandle` on the request handle at `+0x88`
(`0x00D3F3F3`), a drain of queued events (`0x00D3EFC0`), and a clear of
`+0x80`. Each request holds its own connect handle.

### Users of the client

Relative call and jump targets and stored 4-byte pointers were scanned over
the whole image. A call through a register would not be seen.

| Routine | Callers |
| --- | --- |
| Constructor `0x00D3CB50` | `0x0087968A` |
| Client open `0x00D3CC10` | `0x0087BB5F` |
| Create request `0x00D3D120` | `0x008FAE64`, `0x00903467` |
| Request open `0x00D40080` | `0x008FB738`, `0x009035DB` |
| Request send `0x00D3FCD0` | `0x008FB7C8`, `0x009037E6` |
| Result query `0x00D3EF10` | `0x008FB8A6`, `0x00904640` |
| Cancel `0x00D3FF40` | `0x00904629`, and `0x00D40037` inside the module |

None of the constructor, create, open or send addresses occurs as a stored
4-byte value in any section.

The first user is `Component::Patch::VersionCheckImpl` at `0x00903420`. It
opens a URL that starts with `http://` (`0x01067224`). Its request and
response are on
[ingame-patch-version-check.md](ingame-patch-version-check.md#request).

The second user is a torrent tracker announce at `0x008FB3B0`. Its setup
routine `0x008FADC0` creates the request from the shared client pointer at
`+0x40` (`0x008FAE61..0x008FAE64`) and keeps it at `+0x44`. The verb is `GET`
(`0x01067008`, `0x008FB732`). The URL is the base string at `+0x4C` followed
by `?` and these fields joined with `&`.

| Field | Value |
| --- | --- |
| `info_hash=` | The info hash, percent-encoded by `0x00D3DC20`. A failure records `0x4E3C`. |
| `peer_id=` | The string at `+0x16C` |
| `port=` | The string at `+0x54` of the object at `+0xBC` (`0x008EE050`) |
| `uploaded=`, `downloaded=`, `left=` | Three 64-bit integers |
| `event=` | Entry of the table at `0x012DDC84`: `started`, `stopped`, `completed` or empty |
| `compact=1` | Fixed |
| `numwant=` | 200 when the event index is 0 or 3, else 0 |
| `ip=` | Optional. The address text of the object at `+0xBC`, appended with `&ip=` (`0x0106701C`) when that text is not empty (`0x008EE1B0`) and is not `0.0.0.0` (`0x01066BAC`) or `::` (`0x01066CC4`) (`0x008EE110`, `0x008FB686..0x008FB6B9`) |
| `key=` | Optional. `%08x` of the dword at `+0x184` when nonzero |

The announce binds request callbacks `+0x14` to `0x008FB310`, `+0x1C` to
`0x008F9FA0`, `+0x24` to `0x0094F630` and `+0x34` to `0x00712B40`.

The base string has this origin. `0x008FADC0` copies its first argument to
`+0x4C` (`0x008FAE77..0x008FAE7F`). Its only caller `0x008EEE1F` passes
session `+0x394` (`0x008EEE12`). That field is assigned at
`0x008EFF78..0x008EFF7E` from the result of `0x008FF6C0`, which returns the
text of the object at `[ecx+8]` and records `0x4E55` when that field is null.
A null result records `0x4E2A` at `0x008EFF65`. A metainfo field at `+8` is
filled at `0x008FFA6F..0x008FFAA7` from a lookup of the key `announce`
(`0x010670F8`). A string scan of the non-code sections for `http://`,
`https://`, `tracker` and `.torrent`, in ASCII and UTF-16, found no tracker
host or path literal.

Two URL literals in the image do not reach request open by a direct route.

- `http://lodestone.finalfantasyxiv.com/` (`0x00F54128`) has one reference,
  `0x0040253E`, which appends it to the string container at `0x01323734`. The
  container is read at `0x00401EBA` for command ids `0x1000..0x1FFF`
  (`0x00401EA6..0x00401EB2`). The selected entry goes to `ShellExecuteA` with
  the verb `open` (`0x00F540C0`) at `0x00401EDD`.
- `http://news.finalfantasyxiv.com/win/ja-jp/index.html` (`0x00F90284`) has
  one reference, `0x004B9EC6`. It is the default value of the configuration
  entry `patch_info_url` (`0x00F902BC`, `0x004B9EE8`), registered with id 6.

## Interpretation

Each item here is an inference from the observations above.

- Client `+0x40` is the proxy string. Client `+0x5C` is the list of active
  requests and `+0x68` the list of requests that are closing. The roles follow
  from the `WinHttpOpen` arguments and from the update and close routines.
- The session opened in this image uses the agent
  `FINAL FANTASY XIV Patch Client` and no proxy, because the single caller
  passes an empty proxy string. No other writer of those settings was
  searched for.
- The CRT routine `0x009D6FDD` is `atoi`.
- The default path `/` is not reachable, because a URL with no `/` after the
  host fails earlier in the parser. The URL constructor `0x00D40B00` appears
  to ignore the parser result.
- The secure flag branch is not reachable. The pointer compared at
  `0x00D40280` is the storage of a local string filled by copy in
  `0x00D40B00`, on the stack or the heap, so it does not equal the `.rdata`
  address `0x01112FE0`. An `https` URL would then get port text `443` and be
  sent without TLS. `WinHttpOpenRequest` has one call site and the only
  `WinHttpSetOption` call uses option `0x2D`, so the image has no other source
  of the flag. This rests on reasoning about allocation and was not shown by
  execution.
- The client sets no timeouts, redirect policy, security flags, client
  certificate, decompression or proxy credentials. WinHTTP defaults apply.
  This follows from the single `WinHttpSetOption` site and the missing
  `WinHttpSetTimeouts` import.
- Response bodies reach the data callback in pieces of at most 1024 bytes.
- The callback slots are: `+0x04` send complete, `+0x0C` upload fill, `+0x14`
  header, `+0x1C` data, `+0x24` complete, `+0x2C` state change and `+0x34`
  error.
- The states are: 0 closed, 1 opening, 2 opened, 3 sending, 4 awaiting
  headers, 5 receiving body and 6 finished.
- Status line `+0x20` and `+0x24` are the major and minor protocol version. A
  status line with no space after the code fails the parser.
- `0x00456590` pushes the raw OS value and then `0x4DBC` on top of it.
- Request `+0x40` records the id of the thread that first pumps the request.
  Response callbacks run on the thread that ticks the patch phase.
- The object read by `0x008FF6C0` is the metainfo object whose `+8` field is
  filled from `announce`. The tracker base URL is then the announce value of a
  torrent metainfo delivered at run time. The identity rests on matching
  offsets.

## Consequences for a server or client implementation

These follow from the observations above and carry their static limit.

- Both requests issued through this client are `GET` with no body and no
  header added by client code. A server sees only the headers WinHTTP adds,
  including the agent `FINAL FANTASY XIV Patch Client`.
- The client reads the status code from the raw status line. The line needs
  the form `HTTP/<int>.<int> <code> <reason>` ended by CRLF. A malformed line
  gives error `0x2716`.
- The client ignores the redirect notification and sets no redirect policy.
  Whether a redirect is followed is decided by the WinHTTP default.
- A timeout, an invalid URL and an unresolved host name map to `0x2723`,
  `0x2722` and `0x2724`. Other transport errors surface as `0x4DBC` with the
  raw OS value.
- By the inference above, a server for these requests speaks HTTP without TLS,
  also on port 443.
- A tracker that serves this client receives the query fields listed above
  with `compact=1`. The base URL comes from the torrent metainfo, so the
  server that supplies the metainfo chooses the tracker host.
- A reimplementation that keeps the retail order closes the connect handle
  before the request handle and the session handle last, after all requests
  are finished.

## Unknowns and limits

- The header set and HTTP version that WinHTTP emits on the wire, and the
  default timeouts in effect, were not established.
- Whether the pointer compare at `0x00D40280` can succeed at run time is not
  known.
- The conditions under which a session enters the patch phase and receives a
  torrent are not established, so it is not known whether the tracker announce
  is ever sent. The phase gate is described on
  [ingame-patch-version-check.md](ingame-patch-version-check.md#when-the-phase-runs).
- The code that reads the `patch_info_url` entry was not found.
- The OS thread that ticks the patch phase was not traced.
- Caller lists come from relative call scans and stored pointer scans. A call
  through a register would not be seen.
- Nothing was executed and no traffic was captured.
