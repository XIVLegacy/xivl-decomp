# PE resource and data directory census - `ffxivgame.exe`

The target is retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32,
image base `0x00400000`. All addresses are VAs unless a value is marked as an
RVA or a file offset.

The PE structures were read from the file with Python 3. Code consumers were
read with the Ghidra 12.1.4 decompiler and disassembly listing and checked
against raw instruction bytes. Caller sets come from raw scans of the file
for `E8`/`E9` rel32 targets, for absolute dwords, and for import address
table cell addresses. Every result is static. Nothing here was checked in a
running client.

## What this page covers

[PE layout](pe-layout.md) holds the section table, the import descriptor
list and the version strings shared by the five retail executables. This page
adds the facts of the `ffxivgame.exe` shell that page does not hold:

- the optional header flags and the populated data directories
- the Rich header, the debug directory, the TLS directory and the security
  directory
- every leaf of the resource directory, the version block and the manifest
- the five custom `BINARY` resources, their container format and their loader
- the consumers of the icon and cursor resources
- the call sites of the debugger and unhandled exception imports

## Static evidence

### Headers and data directories

The PE header is at file offset `0x110`. `FileHeader.Characteristics` is
`0x0103`, which includes `IMAGE_FILE_RELOCS_STRIPPED`.
`OptionalHeader.DllCharacteristics` is `0x0000`. `DYNAMIC_BASE`, `NX_COMPAT`
and `NO_SEH` are all clear. The header `CheckSum` is `0x00F49046` and equals
the checksum recomputed over the file.

| Data directory | RVA | Size |
|---|---:|---:|
| Import | `0xE61D68` | `0x1A4` |
| Resource | `0xF7E000` | `0x1A54C` |
| Security (file offset, not RVA) | `0xF40000` | `0x1788` |
| Debug | `0xB53D80` | `0x1C` |
| TLS | `0xD3E988` | `0x18` |
| IAT | `0xB3E000` | `0x66C` |

The export, exception, base relocation, load config, bound import, delay
import and CLR directories are all zero in both fields.

The import directory holds 391 imports from 20 DLLs. 351 are by name and 40
are by ordinal.

### Security cookie

No load config directory exists, so no PE structure declares the `/GS`
cookie. Code reads it from `0x012EA8B0`. The pair `mov eax,[0x012EA8B0]`
then `xor eax,esp` occurs at `0x00441731`/`0x00441736` and at
`0x0090C74A`/`0x0090C74F`.

### Rich header

The `DanS` marker is at file offset `0x80` and the `Rich` marker at `0xF8`.
The XOR key is `0x451757DC`. The thirteen decoded entries are:

| Product id | Build | Count |
|---:|---:|---:|
| 126 | 50327 | 2 |
| 18 | 8444 | 1 |
| 15 | 3077 | 2 |
| 125 | 50727 | 86 |
| 95 | 4035 | 7 |
| 109 | 50727 | 620 |
| 147 | 30729 | 2 |
| 123 | 50727 | 6 |
| 1 | 0 | 403 |
| 93 | 4035 | 33 |
| 110 | 50727 | 2113 |
| 124 | 50727 | 1 |
| 120 | 50727 | 1 |

### Debug directory

The directory holds one `IMAGE_DEBUG_DIRECTORY` entry. Its type is 2
(`IMAGE_DEBUG_TYPE_CODEVIEW`), `SizeOfData` is `0x80`, and both
`AddressOfRawData` and `PointerToRawData` are `0xD3E9A0`. Its
`TimeDateStamp` is `0x504F671F`, equal to the COFF header timestamp.

The record is an `RSDS` record with GUID
`7B92CC38-FDE3-467C-AB47-07332DC8B601` and age 1. The PDB path is
`D:\rapture\src\Application\Rapture\project\client\Windows\WinRapture\WinRapture_ReleaseMT\ffxivgame.pdb`.

### TLS directory

The `IMAGE_TLS_DIRECTORY32` is at `0x0113E988`.

| Field | Value |
|---|---|
| `StartAddressOfRawData` | `0x0137D000` |
| `EndAddressOfRawData` | `0x0137D0A8` |
| `AddressOfIndex` | `0x01363F38` |
| `AddressOfCallBacks` | `0x00F53D14` |
| `SizeOfZeroFill` | 0 |
| `Characteristics` | 0 |

The template is `0xA8` bytes and every byte is zero in the file. The dword at
`0x00F53D14` is 0, so the callback array is empty.

The dword `0x01363F38` occurs 138 times in the file. One occurrence is the
directory's own `AddressOfIndex` field. The other 137 are instruction
operands in `.text`, the first at `0x00445BB2`. A byte-pattern scan counts
138 loads of `fs:[0x2C]`.

`TlsAlloc` (IAT cell `0x00F3E2AC`) has three `FF 15` call sites:
`0x00455F91`, `0x009DF1F5` and `0x009DF618`.

### Security directory

One `WIN_CERTIFICATE` starts at file offset `0xF40000` and ends at the end of
the file. `dwLength` is `0x1788`, `wRevision` is `0x0200` and
`wCertificateType` is 2 (`WIN_CERT_TYPE_PKCS_SIGNED_DATA`).

The fields below were read from the PKCS#7 blob. RSA signatures and chain
trust were not verified.

| Field | Value |
|---|---|
| Digest algorithm | SHA-1 |
| `SpcIndirectData` digest | `61912296EE79ED44A493745541D7630C81280D37`, equal to the Authenticode SHA-1 recomputed over the file |
| Signer subject | C=JP, ST=Tokyo, L=Shibuya-ku, O=SQUARE ENIX CO., LTD., OU=Digital ID Class 3 - Microsoft Software Validation v2, OU=SQEX, CN=SQUARE ENIX CO., LTD. |
| Signer serial | `08F42D5BB12205A73CE0B709574194FF` |
| Signer validity | 2011-11-10 00:00:00Z to 2012-11-09 23:59:59Z |
| Issuer | VeriSign Class 3 Code Signing 2010 CA, serial `5200E5AA2556FC1A86ED96C9D44B33C7` |
| Countersigner | Symantec Time Stamping Services Signer - G3, serial `79A2A585F9D1154213D9B83EF6B68DED`, valid 2012-05-01 to 2012-12-31 |
| Countersignature `signingTime` | 2012-09-19 14:25:03Z |
| Embedded certificates | Four, including VeriSign Time Stamping Services CA, serial `47BF1995DF8D524643F7DB6D480D31A4` |

### Resource directory

The directory has 32 data leaves.

| Type | Ids | Language | Size in bytes | Content |
|---|---|---|---|---|
| `BINARY` (named type) | 110 to 114 | 0 | 496, 576, 608, 592, 432 | Compressed string tables, described below |
| `RT_CURSOR` (1) | 8 to 15 | `0x0411` | 2220 each | Cursor images |
| `RT_ICON` (3) | 1 to 7 | 0 | 3752, 2216, 1384, 61796, 9640, 4264, 1128 | Icon images |
| `RT_STRING` (6) | block 7 | 0 | 60 | String id 103 `Rapture` and id 109 `RAPTURE` |
| `RT_GROUP_CURSOR` (12) | 130 to 137 | `0x0411` | 20 each | One 32x32 8bpp cursor each, mapping in order to cursor ids 8 to 15 |
| `RT_GROUP_ICON` (14) | 141 | 0 | 104 | Seven images: 48, 32 and 16 pixels at 8bpp, 256x256 at 32bpp (icon 4), then 48, 32 and 16 pixels at 32bpp |
| `RT_VERSION` (16) | 1 | 0 | 584 | Version block, described below |
| `RT_MANIFEST` (24) | 1 | `0x0409` | 538 | Application manifest, described below |

The `BINARY` leaves are at RVAs `0xF7E6E0`, `0xF7E8D0`, `0xF7EB10`,
`0xF7ED70` and `0xF7EFC0`. The manifest is at RVA `0xF98330`. The directory
holds no `RT_DIALOG`, `RT_MENU`, `RT_BITMAP`, `RT_RCDATA` or
`RT_ACCELERATOR` type.

### Version resource

The `VS_FIXEDFILEINFO` block has signature `0xFEEF04BD` and `StrucVersion`
`0x00010000`. `FileVersion` is 1.0.0.0 and `ProductVersion` is 0.0.0.0.
`FileFlagsMask` is `0x17`, `FileFlags` is `0x8` (`VS_FF_PRIVATEBUILD`),
`FileOS` is 4 and `FileType` is 1.

The `StringFileInfo` table is `000004b0`. It holds `CompanyName`
`SQUARE ENIX CO., LTD.`, `FileDescription` `FINAL FANTASY XIV`,
`FileVersion` `1.0.00`, `LegalCopyright`
`Copyright (C) 2010 SQUARE ENIX CO., LTD.` and `PrivateBuild` `46686`. It
holds no `ProductName` or `ProductVersion` string.

### Manifest

The manifest declares `assemblyIdentity` name `ffxivgame.exe`, version
`6.0.0.0`, `processorArchitecture` `*` and type `win32`. Its description is
`FINAL FANTASY XIV`. `requestedExecutionLevel` has level `asInvoker` and
`uiAccess` `false`. The manifest has no `dependency` element, no
`compatibility` or `supportedOS` block and no `dpiAware` setting.

### BINARY resources 110 to 114

Each resource starts with a 16-byte header: the 4-byte magic `PEX` plus a NUL,
a little-endian u32 decoded size, and 8 zero bytes. A compressed bitstream
follows at `+0x10`.

| Id | Resource size | Decoded size | Decoded text language |
|---:|---:|---:|---|
| 110 | 496 | 680 | Japanese |
| 111 | 576 | 888 | English |
| 112 | 608 | 1004 | German |
| 113 | 592 | 956 | French |
| 114 | 432 | 550 | Simplified Chinese |

The loader chain is:

| VA | Observation |
|---|---|
| `0x00402D73..0x00402D93` | Startup routine `0x00402B30` stores `0x6E` to `0x72` (110 to 114) into a five-dword stack table. |
| `0x00402D9B` | Calls `0x00401000(hModule, table, language index)`. This is the only rel32 caller of `0x00401000`. |
| `0x00440230` | Saves `hModule` to `0x0132CA24` and the five ids to `0x0132CA28..0x0132CA38`. |
| `0x00401014` | The only rel32 caller of `0x00441720`. |
| `0x004417D1` | `0x00441720` reads the id as `movzx` of the word at `index*4 + 0x0132CA28`. The function has no bounds check on the index. |
| `0x004417F1` | `FindResourceW(hModule, id, L"BINARY")`. The type string is at `0x00F66FA0`. |
| `0x00441809`, `0x00441821`, `0x00441836` | `LoadResource`, `SizeofResource`, `LockResource`. |
| `0x0044184A` | Requires a size of at least 4. |
| `0x00441865` | Compares the first 4 bytes with the magic at `0x00F66F9C` through CRT routine `0x009D50AE`, which must return 0. |
| `0x00441875` | Requires a size of at least 8. |
| `0x0044187E` | Reads the dword at resource `+4` as the output length. |
| `0x004418EA` | Copies the resource to a heap buffer, then calls decoder `0x004402D0`. |
| `0x00441948..0x00441982` | Walks records from decoded `+0x10` and inserts each into the map at `0x0132CA6C`, keyed by the u16 record id. |

`0x00441720` returns `al` = 1 on success and 0 on failure. It does not
validate the header of the decoded payload.

Decoder `0x004402D0` works as follows:

- It zero-fills a `0x1000`-byte prefix of the destination (`0x004402E2`,
  `0x00440305`). That prefix is the initial window.
- It reads bits least significant bit first, starting at source `+0x10`
  (`0x004402ED`). The bit cursor is kept at `0x0132CA3C` and the source
  pointer at `0x0132CA40`.
- A flag bit of 0 is followed by an 8-bit literal.
- A flag bit of 1 is followed by a 12-bit window offset and a 4-bit length.
  The decoder copies length plus 2 bytes (`0x00440568`), one byte at a time,
  from destination offset plus bytes already emitted.
- Output is written from destination `+0x1000` until the declared size is
  reached. `0x00440130` then moves the payload down to the buffer start.

An independent reimplementation of this decoder produces exactly the declared
size for all five resources.

Each decoded payload starts with a 16-byte header: `STRT`, the bytes `00 01`,
`FF FE`, `20 20`, then six zero bytes. Records follow from `+0x10`. A record
is a u16 record length that includes its 4-byte head, a u16 id, and
NUL-terminated UTF-16LE text. A zero length ends the list. Every resource
holds eleven records with ids 1 to 11:

| Id | Text role |
|---:|---|
| 1 | DirectX graphics device lost |
| 2 | Already running |
| 3 | Unexpected error |
| 4 | Window title |
| 5 | Quit confirmation |
| 6 | The copyright sign |
| 7 | Rights reserved line |
| 8 | Yes |
| 9 | OK or accept |
| 10 | No |
| 11 | Cancel |

### String lookup and its callers

`0x00401020` is a `jmp` to `0x00440A90`. That function searches the map at
`0x0132CA6C` through `0x00CE6E30` (`0x00440AAD`). On a miss it returns
`0x00F66F98`, which holds four zero bytes (`0x00440AD7`). On a hit it returns
the wide string buffer of the node.

`0x00401020` has nine rel32 callers. Each is preceded by an immediate push of
the id.

| Call VA | Id | Context |
|---|---:|---|
| `0x00401362` | 9 | In `0x00401350`, labels dialog item 1 |
| `0x00401378` | 11 | In `0x00401350`, labels dialog item 2 |
| `0x00401388` | 8 | In `0x00401350`, labels dialog item 6 |
| `0x00401398` | 10 | In `0x00401350`, labels dialog item 7 |
| `0x004015E5` | 4 | |
| `0x004015EE` | 3 | |
| `0x00401B8F` | 4 | |
| `0x00401B98` | 5 | |
| `0x00402283` | 1 | Result is later passed to the call at `0x0040229D` |

`0x00401350` is installed as a hook procedure with hook id 5 by the call at
`0x00401B82`. No caller with an immediate push of id 2, 6 or 7 was found.
That is a lower bound from the rel32 scan.

### Language index passed to the loader

In `0x00402B30` the index starts as the return of `0x004055D0`
(`0x00402D3D`). The call `0x00443E40(this, 0, 0x19, 0)` at `0x00402D4E`
returns the dword at `+0x60` of entry 25 in a table of `0xBC`-byte entries
based at `[this+8]`. When that dword is nonzero, the index becomes the dword
minus one (`0x00402D57`).

`0x004055D0` takes the fifth byte of a file whose path ends in
`\config.lng` (ASCII literal at `0x00F54B20`) when the file has at least 5
bytes and that byte is below 6 (`0x004056C3..0x004056D5`). Otherwise it reads
the `HKEY_LOCAL_MACHINE` value `Language` (`0x00F54B58`) below
`SOFTWARE\SquareEnix\` (`0x00F54B2C`) plus `FINAL FANTASY XIV LATEST`
(`0x00F54C0C`) or `FINAL FANTASY XIV` (`0x00F54C40`), through the call at
`0x0040578E`. Otherwise `0x00404F70` maps `GetUserDefaultLangID` to 0 through
5. The same selection order, the key name branch and the full LANGID table
are recorded in
[SQWT form locale resolution](sqwt-form-locale-resolution.md).

### Second BINARY loader

`0x00406110(hModule, u16 id, out buffer)` calls `FindResourceW` with a second
copy of `L"BINARY"` at `0x00F54CE8` (`0x00406122`), then `LoadResource`
(`0x00406136`), `SizeofResource` (`0x00406144`) and `LockResource`
(`0x00406151`). It copies the raw bytes into the caller's container
(`0x0040617F`) with no magic check.

No `E8` or `E9` rel32 in `.text` targets `0x00406110`, and the dword
`0x00406110` occurs nowhere in the file. `FindResourceW` (IAT cell
`0x00F3E178`) has exactly two references in the file, at `0x00406122` and
`0x004417F1`.

### Icon and cursor consumers

`LoadIconA` (IAT cell `0x00F3E4A4`) has one reference, a register load at
`0x00402A5F`. It is called at `0x00402A95` and `0x00402AC8` with id `0x8D`
(141). The results fill `hIcon` and `hIconSm` of a `WNDCLASSEXW` with
`cbSize` `0x30`, style `0xB`, window procedure `0x00401C20` and class name
`L"RAPTURE"` at `0x00F541C0`. `RegisterClassExW` is called at `0x00402AD3`.
The class cursor comes from `LoadCursorA(NULL, 0x7F00)` at `0x00402AA2`.

`LoadCursorA` (IAT cell `0x00F3E4BC`) has five references. A register load at
`0x00401DB4` feeds eight calls at `0x00401DC0..0x00401E58`:

| Order | Cursor group id | Stored to |
|---:|---:|---|
| 1 | `0x82` (130) | `0x013232B0` |
| 2 | `0x83` (131) | `0x013232AC` |
| 3 | `0x85` (133) | `0x013232A8` |
| 4 | `0x86` (134) | `0x013232A4` |
| 5 | `0x87` (135) | `0x013232A0` |
| 6 | `0x88` (136) | `0x0132329C` |
| 7 | `0x89` (137) | `0x01323298` |
| 8 | `0x84` (132) | `0x01323294` |

The direct call sites `0x00401910`, `0x00402256`, `0x00402AA2` and
`0x0041B85A` load system cursors.

`LoadStringA`, `LoadStringW`, the `LoadImage` functions, `FindResourceA` and
the `FindResourceEx` functions are not imported, and the `LoadString` names
do not occur as strings. Both `FindResourceW` sites pass the named type
`L"BINARY"`.

### Debugger and unhandled exception imports

Each IAT cell address was searched for across the whole file. Every hit is
the operand of an `FF 15` indirect call.

| Import | IAT cell | Call sites |
|---|---|---|
| `IsDebuggerPresent` | `0x00F3E304` | `0x009D223E`, `0x009DF805` |
| `SetUnhandledExceptionFilter` | `0x00F3E300` | `0x009D2248`, `0x009DE293`, `0x009DF81A`, `0x009E47FE` |
| `UnhandledExceptionFilter` | `0x00F3E2FC` | `0x009D2252`, `0x009DE29D`, `0x009DF825` |

All nine sites lie inside `0x009D0000..0x009FFFFF`. No site lies outside that
range.

`0x009E47F9` pushes `0x009E47BC` and calls `SetUnhandledExceptionFilter` at
`0x009E47FE`. It has no rel32 caller. Its only absolute reference is the
pointer at `0x00F53D08`, the last entry of the initializer table
`0x00F53CE8..0x00F53D0C`. The filter `0x009E47BC` tests for exception code
`0xE06D7363` with 3 parameters and one of the magic values `0x19930520`,
`0x19930521`, `0x19930522` or `0x01994000`, then calls `0x009DE45A`. For any
other exception it returns 0.

The sites `0x009D2248`, `0x009DF81A` and `0x009DE293` push 0 before the
following `UnhandledExceptionFilter` call. Their exception codes are
`0xC000000D`, `0xC0000409` and `0x40000015`.

`CheckRemoteDebuggerPresent`, `OutputDebugStringW`, `DebugBreak`,
`AddVectoredExceptionHandler`, `MiniDumpWriteDump`,
`NtQueryInformationProcess` and `NtSetInformationThread` are not imported.
None of those names occurs in the file as an ASCII or UTF-16LE string. The
debug-related imports that exist are `IsDebuggerPresent`,
`OutputDebugStringA`, `SetUnhandledExceptionFilter`,
`UnhandledExceptionFilter` and `RaiseException`.

### OutputDebugStringA call sites

`OutputDebugStringA` (IAT cell `0x00F3E164`) has 414 references. All are
`FF 15` calls. One, at `0x009FCA7C`, lies inside `0x009D0000..0x009FFFFF`.
The other 413 lie outside.

409 of the sites are byte-identical 19-byte stubs on 16-byte boundaries. The
first is at `0x00406B50` and the last at `0x00E3F770`. A stub returns when
its second argument is 1 and otherwise passes its first argument to
`OutputDebugStringA`.

No rel32 transfer targets any stub entry. Two stubs are the stored values of
initialised `.data` cells:

| Cell | Stored stub | Indirect call sites through the cell |
|---|---|---|
| `0x012660D8` | `0x00418080` | 5: `0x00418858`, `0x0043D490`, `0x0043D670`, `0x0043D850`, `0x0043F0E2` |
| `0x012EF7E8` | `0x00A48880` | 29, in `0x00C2E660..0x00C8FEF6` |

`0x00A49770(this, bool)` rewrites the cells `0x012651B4`, `0x012EF7E8`,
`0x012EE6F8`, `0x012651B0` and `0x012660D8`. It stores `0x004E9310` when the
flag is nonzero and `0x006CE2E0` when it is zero. Both targets are a bare
`ret`. Its only rel32 caller is `0x00A4AC18`, which follows a `push 1` at
`0x00A4ABF5`. The other 407 stubs have no static reference.

The five sites outside the stubs are:

| Call VA | Containing function | Observation |
|---|---|---|
| `0x0090C7E2` | `0x0090C740` | Formats into a `0x1000`-byte stack buffer. Returns early when the byte at `0x01356980` is nonzero. 27 rel32 callers in `0x009094D4..0x0090B6F8`. |
| `0x0098053B` | `0x00980410` | No rel32 caller and no absolute pointer found. |
| `0x00A55813`, `0x00A55821`, `0x00A5582F` | `0x00A55800` | Slot 1 (cell `0x0109BDD8`) of vtable `0x0109BDD4`. The vtable catalog names the class `SQEX::CDev::Engine::Fw::Framework::Physics::(anon)::PhysicsMessageFilter`. |

## Interpretation

Each statement in this section is an inference.

- The image always loads at `0x00400000`. Relocations are stripped and
  `DYNAMIC_BASE` is clear.
- The image has no SafeSEH table, no cookie registered with the loader and no
  delay-load imports, because the load config and delay import directories
  are empty.
- Rich header build 50727 is the Visual Studio 2005 toolchain, which matches
  linker version 8.0. A few objects come from other toolchains. The mapping
  from product id to tool name is a public convention and is not provable
  from the binary.
- Game code uses implicit (`__declspec(thread)`) TLS. The index cell and the
  `fs:[0x2C]` loads show this. The explicit `TlsAlloc` site at `0x00455F91`
  is a separate slot.
- The `BINARY` container is an LZSS variant with a 4096-byte zero-initialised
  window and match lengths 2 to 17. In the decoded header, `FF FE` is a
  UTF-16LE byte-order mark and `00 01` a version.
- `0x009D50AE` is a bounded string compare of the `_strnicmp` shape, not
  `memcmp`. It validates its pointers and count and returns `0x7FFFFFFF` on
  error.
- The five `BINARY` resources are the process shell strings in Japanese,
  English, German, French and Simplified Chinese, and the loader index 0 to
  4 selects among them in that order.
- A language index of 5 reads the word at `0x0132CA3C`. That address is one
  dword past the id table and is the cell the decoder uses as its bit cursor.
  `0x00441720` has no clamp. The id read there would not be one of 110 to
  114 unless the cell happened to hold such a value.
- `0x00406110` is unreferenced. A computed call would not be seen by the
  scans.
- `RT_STRING` ids 103 and 109 have no consumer and are leftovers. A resource
  walk written by hand would not be seen.
- The nine debugger and exception filter sites are the stock VC8 CRT failure
  reporters and the CRT C++ exception filter. The game installs no crash
  handler of its own through `SetUnhandledExceptionFilter`.
- `OutputDebugStringA` is a log sink, not a debugger probe. The cells
  `0x012660D8` and `0x012EF7E8` are debug-print callback pointers whose
  link-time defaults are two of the stubs.

## Consequences for a server or client implementation

Nothing on this page is visible to a server. The consequences are for a
loader, a compatibility layer or a client reimplementation.

- A loader must map the image at `0x00400000`. No relocation data exists to
  move it.
- A loader must give each thread a zeroed `0xA8`-byte static TLS block and
  write the module's TLS index to `0x01363F38`. It has no TLS callbacks to
  run.
- The image does not opt in to DEP or ASLR and has no SafeSEH table for an
  exception dispatcher to consult.
- The manifest requests no elevation and names no side-by-side assembly.
- Process startup depends on these resources: one `BINARY` string table of
  110 to 114, icon group 141 and cursor groups 130 to 137.
- A reimplementation of the shell strings needs the eleven ids in the table
  above. A missing id yields an empty string, not a failure.
- The static import surface gives no debugger check outside the CRT failure
  paths. The absence claims are lower bounds, as stated below.

## Unknowns and limits

- Signature validity and chain trust of the Authenticode blob were not
  checked. Only the fields and the file digest were read.
- The meaning of the `PrivateBuild` value `46686` is not established.
- The owner of the table read by `0x00443E40` and the writer of entry 25 were
  not traced here.
  [SQWT form locale resolution](sqwt-form-locale-resolution.md) treats the
  call as a user-config lookup of group 0 key `0x19`.
- The consumers of string ids 2, 6 and 7 were not found. They may pass the id
  through a register or a variable.
- Whether `0x00A49770` runs before the first indirect call through
  `0x012660D8` or `0x012EF7E8` is unknown. Until it runs, those calls reach
  `OutputDebugStringA`.
- The function at `0x00980410` has no static reference. Whether it is ever
  called is unknown.
- The `fs:[0x2C]` count and the stub count come from byte-pattern scans. They
  are lower bounds.
- The absence of other debugger probes is a static lower bound. Names built
  at run time, hashed import resolution or direct PEB reads would not be
  seen by an import and string search.
- The behaviour of `0x00441720` with a language index of 5 was not followed
  past the id read.
