# `Sqex::File` file and directory helper layer

The input is retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Every
address on this page is a VA in that file.

The observations come from static analysis with the Ghidra 12.1.4 decompiler
and its disassembly listing. Call sites, pushed constants and data words were
re-read with Capstone after each VA was mapped to a file offset through the PE
section table. Class names come from the RTTI records in
`config/ffxivgame.rtti.json` and `config/ffxivgame.vtable_slots.jsonl`. Cross
references come from `E8` and `E9` rel32 scans and raw 4-byte pointer scans
over every section. The results are static and were not checked in a running
client. An absence result is a lower bound for those scan methods and does not
cover computed calls.

## What the page covers

The page maps the classes whose RTTI names start with `Sqex::File`: the
buffered `LocalFile`, the handle-based `LargeFile`, the multi-part `DivFile`
and the `LocalDir` directory walkers. It records the Win32 call each operation
makes, the open flags and share modes, the part naming of a divided file, the
directory create, remove, find and copy helpers with their direct callers, and
the error codes the layer raises.

The resource load path above `LocalFile` is described in
[resource-path-producer.md](resource-path-producer.md) and
[resource-load-queue.md](resource-load-queue.md). The installer classes that
own `DivFile` are described in [install-unpacker.md](install-unpacker.md). The
user directory setters that feed the directory creator are described in
[process-startup-order.md](process-startup-order.md).

## Static evidence

### Class list

Thirteen vtables carry `Sqex::File` RTTI names.

| Class | Vtable | Slots |
| --- | --- | --- |
| `Sqex::File::LocalFile` | `0x00F676F4` | [0] `0x00C96140` deleting destructor |
| `Sqex::File::LargeFile` | `0x01112814` | [0] `0x008F4820`, [1] `0x00D3AD10`, [2] `0x00D3AED0`, [3] `0x00D3ADD0`, [4] `0x00D3AD70` |
| `Sqex::File::DivFile` | `0x011130FC` | [0] `0x00D42160` deleting destructor |
| `Sqex::File::LocalDir::ExecuteFunctionInterface` | `0x01110774` | `0x00D37190`, `0x009D364D`, `0x009D364D` |
| `Sqex::File::LocalDir::ExecuteFunctionRemove` | `0x01110784` | `0x00D37190`, `0x00D38610`, `0x00D38700` |
| `Sqex::File::LocalDir::ExecuteFunctionFind` | `0x01110794` | `0x00D38AC0`, `0x00D38680`, `0x00D38780` |
| `Sqex::File::LocalDir::ExecuteFunctionCopy` | `0x011107A4` | `0x00D38AC0`, `0x00D38900`, `0x00D38AE0` |
| `Sqex::File::ResourceSafePath::IHandledPtr<FileData>` | `0x00F6732C` | `0x0044C4B0`, `0x00AB7340`, `0x0044C440` |
| `Sqex::File::ResourceSafePath::IHandledPtr<FolderData>` | `0x00F6733C` | `0x0044C4D0`, `0x00AB7340`, `0x0044C470` |
| `Sqex::File::ResourceSafePath::IHandledPtr<char>` | `0x00F6734C` | `0x0044C4F0`, `0x00AB7340`, `0x0044C4A0` |
| `Sqex::File::ResourceSafeHandledPtr<FileData>` | `0x00F6735C` | `0x0044C580`, `0x008D5570`, `0x0044C440` |
| `Sqex::File::ResourceSafeHandledPtr<FolderData>` | `0x00F6736C` | `0x0044C690`, `0x008D5570`, `0x0044C470` |
| `Sqex::File::ResourceSafeHandledPtr<char>` | `0x00F6737C` | `0x0044C6D0`, `0x008D5570`, `0x0044C4A0` |

In the three `LocalDir` handler classes slot 0 is the destructor, slot 1
receives a file entry and slot 2 receives a directory entry. The two interface
entries at `0x009D364D` are the pure-call stub.

No vtable in this list has an open, seek, size, tell or close slot. Those
operations are direct calls on every class. Only `LargeFile` has virtual I/O.

### `LargeFile`

The constructor `0x00D3ABB0` stores the vtable and the value -1. The object is
8 bytes: the vtable pointer and a `HANDLE` at `+4`, where -1 means closed.

| Member | Kind | Observed behaviour |
| --- | --- | --- |
| `0x008F4820` | slot 0 | Deleting destructor. Calls `0x00D3AEA0`. |
| `0x00D3AD10` | slot 1 | `ReadFile(h, buf, count, &done, NULL)` at `0x00D3AD2D`. |
| `0x00D3AED0` | slot 2 | Copies up to a 64-bit count from another object in `0x1000`-byte chunks. |
| `0x00D3ADD0` | slot 3 | Copies from another object until its read returns false or 0 bytes. |
| `0x00D3AD70` | slot 4 | `WriteFile(h, buf, count, &done, NULL)` at `0x00D3AD8D`. |
| `0x00D3B010` | direct | Open with a path object, a mode string and a retry count. |
| `0x00D3ABC0` | direct | `CloseHandle` at `0x00D3ABCC`, then `+4` = -1. |
| `0x00D3ABE0` | direct | Returns whether the handle differs from -1. |
| `0x00D3ABF0` | direct | `GetFileSizeEx` at `0x00D3AC0F`. Copies the low and high dwords to the caller. |
| `0x00D3AC40` | direct | `SetFilePointerEx` at `0x00D3AC95` with a 64-bit offset passed as low and high dwords. Origin 0, 1 or 2 selects move method 0, 1 or 2. Any other origin or a null output pointer returns 0. |
| `0x00D3ACC0` | direct | `SetFilePointerEx(h, 0, &out, 1)` at `0x00D3ACEF`, the current position. |

Read and write take a 32-bit count and pass `NULL` as the overlapped argument.
A null buffer or null count pointer raises `0x29D6` and returns 0. An API
failure sends `GetLastError` to `0x004568F0` and returns 0.

Both copy slots use a `0x1000`-byte stack buffer. They read through slot 1 of
the source object and write through slot 4 of the destination. Slot 2 takes
the smaller of the remaining count and `0x1000` for each chunk
(`0x00D3AF54` through `0x00D3AF70`), and fails when a read fails, a write
fails or the written count differs from the read count. Both keep a 64-bit
running total and store it to the caller only on success (`0x00D3AE79`,
`0x00D3AFEE`).

### `LargeFile` open

`0x00D3B010` returns 0 for a null mode string (`0x00D3B05E`) and closes an
already open handle first (`0x00D3B06D`). It tests the mode for the letters
`r` (`0x00D3B07A`), `w` (`0x00D3B0A9`) and `a` (`0x00D3B0CF`), in that order,
and compares the byte right after the matched letter with `+`.

| Mode | Desired access | Creation disposition |
| --- | --- | --- |
| `r` | `0x80000000` `GENERIC_READ` | 3 `OPEN_EXISTING` |
| `w` | `0x40000000` `GENERIC_WRITE` | 2 `CREATE_ALWAYS` |
| `a` | `0x40000000` `GENERIC_WRITE` | 4 `OPEN_ALWAYS` |
| letter followed by `+` | `0xC0000000` | as for the letter |
| no letter matched | 0 | 0 |

The path is converted to UTF-16 by `0x00449000`. The register that holds the
call target is loaded from the `CreateFileW` import cell at `0x00D3B12F`. The
call at `0x00D3B143` pushes template 0 (`0x00D3B135`), flags and attributes
`0x80` `FILE_ATTRIBUTE_NORMAL` (`0x00D3B137`), the disposition, a null
security pointer (`0x00D3B13D`), share mode 1 `FILE_SHARE_READ`
(`0x00D3B13F`), the access value and the wide path. The two later calls at
`0x00D3B1AA` and `0x00D3B22D` repeat the same seven arguments. No overlapped,
no-buffering, sequential-scan or random-access flag is set at any of the three
sites.

In `a` mode a successful open is followed by `SetFilePointerEx(h, 0, &out, 2)`
at `0x00D3B27B`. A failure there closes the handle and returns 0.

On an invalid handle the function takes two further steps.

1. Only in `w` and `a` modes, `0x00452C50` takes the path prefix through the
   last `/` or `\`. `0x00D375D0` tests that prefix as a directory
   (`0x00D3B174`). When it is missing, `0x00D37ED0` creates it (`0x00D3B185`,
   result ignored) and `CreateFileW` runs once more (`0x00D3B1AA`).
2. In every mode, when the handle is still invalid and the retry argument is
   greater than 0 (`0x00D3B1C6`), `0x004531C0` and `0x004533E0` test the path.
   When the file exists and is not read-only, a loop decrements the count,
   calls `Sleep(100)` (`0x00D3B20A`) and calls `CreateFileW` again
   (`0x00D3B22D`). It ends on a valid handle or when the count reaches 0.

The function calls no `GetLastError` and pushes no error code. Its result is a
boolean in `AL`.

### `LargeFile` open call sites

A scan of every section finds eight `E8` calls to `0x00D3B010` and no other
reference.

| Call site | Function | Mode | Retry |
| --- | --- | --- | ---: |
| `0x0087C9B4` | `0x0087C940` | `rb` (`0x00F80740`) | 0 |
| `0x0090186D` | `0x00901810` | `r+b` (`0x01067108`) when the kind argument is 3, otherwise `rb` | 10 |
| `0x00901896` | `0x00901810` | `w+b` (`0x01067104`), taken when the byte at `this+0x5C` is set | 10 |
| `0x00908F92` | `0x00908E90` | `rb` | 10 |
| `0x00908FC1` | `0x00908E90` | `wb` (`0x010671A0`) | 10 |
| `0x00909798` | `0x00909380` | `wb` | 10 |
| `0x009097EE` | `0x00909380` | `wb`, after a directory create at `0x009097CB` | 10 |
| `0x0090E167` | `0x0090E0F0` | `rb` | 0 |

`0x00901810` has one direct caller, `0x008F59BA` in `0x008F5920`. `0x00909380`
references the literals `    ADD`, `    DELETE` and `    MODIFY`.

### `LocalFile`

The constructor `0x00452FE0` zeroes `+4`, `+8`, `+0xC` and `+0xD`. The object
is `0x2010` bytes.

| Offset | Content |
| --- | --- |
| `+0x00` | vtable pointer `0x00F676F4` |
| `+0x04` | stream pointer, 0 when closed |
| `+0x08` | dword set from the stream after open, see below |
| `+0x0C` | byte set to 1 when the mode contains `r` (`0x00453DF6`) |
| `+0x0D` | byte set to 1 when the mode contains `t` (`0x00453E00`) |
| `+0x0E` | `0x2000`-byte buffer |

Open `0x00453C00` takes a path object, a mode string and a retry count. It
converts path and mode to UTF-16 with `0x00449000` and calls
`0x009D2980(&this->stream, wpath, wmode)` at `0x00453CD5`. A nonzero return is
a failure. `0x009D2980` forwards to `0x009D28A7` and pushes the constant `0x80`
at `0x009D29A7`.

The retry rule matches the `LargeFile` rule. When the retry count is greater
than 0 (`0x00453CF0`), the file exists and is not read-only, the function
calls `Sleep(100)` (`0x00453D17`), decrements the count and reopens
(`0x00453D3D`). A final failure passes the returned value to `0x00456960`
(`0x00453D54`) and returns 0.

When `+0xC` is set after a successful open, the function calls
`0x009D6F47(stream, 0, 2)`, stores the result of `0x009D7C75(stream)` at `+8`
and calls `0x009D6F47(stream, 0, 0)` (`0x00453E12` through `0x00453E30`).

| Member | Observed behaviour |
| --- | --- |
| `0x00453000` | Close. Calls `0x009D71DF(stream)` and `0x009D2646(stream)`, then clears `+4`. |
| `0x00453030` | Read. Calls `0x009D6947(buf, 1, n, stream)`. A null stream raises `0x29D5`. |
| `0x00453070` | Write. Calls `0x009D739A(buf, 1, n, stream)`. A null stream, null buffer or zero count raises `0x29D5`. |
| `0x004530B0` | Variadic formatted write. Needs a stream and the `+0xD` flag, otherwise returns 0 with no error code. Formats into `+0xE` with limit `0x2000`. |
| `0x004530F0` | Copies this stream to another `LocalFile` in `0x2000`-byte chunks through the `+0xE` buffer until a 0-byte read. |
| `0x00445030` | Clears the error stack, raises `0x29D5` for a null stream, returns the dword at `+8`. |
| `0x0044AC20` | Calls `0x009D6F47(stream, offset, origin)` and returns 1 when that returns 0. It has no null check. |

In the CRT open routine `0x009E83AB` the share argument is switched at
`0x009E8494` through `0x009E84D5`. The values `0x10`, `0x20`, `0x30` and
`0x40` give share modes 0, 1, 2 and 3. The value `0x80` gives 1 when the
desired access equals the value held in `EDI` and 0 otherwise (`0x009E84AF`
through `0x009E84B5`). The result is pushed as the share mode at `0x009E85F2`
for the create call at `0x009E85FB`.

### `DivFile`

The constructor is `0x00D415F0`.

| Offset | Content |
| --- | --- |
| `+0x00` | vtable pointer `0x011130FC` |
| `+0x04` | read mode byte |
| `+0x08` | part size |
| `+0x0C` | base path string |
| `+0x60` | vector of `0x54`-byte path strings, begin at `+0x64`, end at `+0x68` |
| `+0x70` | current part index, -1 when closed |
| `+0x74` | position inside the current part |
| `+0x78` | embedded `LocalFile` |

Part naming. `0x00D41660(i)` formats the string `._%02X` (`0x011130E4`, call
at `0x00D416D7`) and appends base path plus suffix to the vector when the
vector holds fewer than `i + 1` entries. Part `i` of base path `P` is
therefore `P._00`, `P._01` and so on, with two upper-case hex digits. No
`DivFile` member opens the bare base path.

Part discovery. `0x00D41420(path)` builds a pattern from the file name
component (`0x00452A50`) and the string `._*` (`0x011130E0`). It takes the
text before the last separator as the directory (`0x00452C00`) and calls
`0x00D39370(&vector, directory, pattern)` at `0x00D414A5`. That helper joins
directory, `\` and pattern, runs `FindFirstFileW` (`0x00D394AA`),
`FindNextFileW` (`0x00D39616`) and `FindClose` (`0x00D39625`), skips `.`, `..`
and directory entries, and appends directory, `\` and the found name. An empty
result returns 0. Otherwise `0x00D42030` sorts the vector (call at
`0x00D41544`). Its comparator `0x00446EF0` returns whether
`0x00445B70(a, b, min(lenA, lenB))` is negative (`setl` at `0x00446F14`).

Open `0x00D41840(path, arg)` returns 0 when a part is already open.

| `arg` | Observed behaviour |
| --- | --- |
| 0 | Discovers parts, opens part 0 through `0x00D412B0`, stores the part 0 value from `0x00445030` at `+8`, sets the byte at `+4` to 1 (`0x00D4188C`). |
| nonzero | Stores `arg` at `+8`, opens part 0 through `0x00D41770`, clears the byte at `+4`. |

`0x00D412B0(i)` closes the embedded file, fails when `i` is not below the
vector size and opens `vector[i]` with mode `rb` (`0x011130EC`) and retry 0.
`0x00D41770(i)` closes the embedded file, ensures the part name, opens with
`r+b` (`0x011130F0`) and on failure with `wb` (`0x011130F4`), both with retry
0, then seeks to offset 0 and clears `+0x74`.

| Member | Observed behaviour |
| --- | --- |
| `0x00D41340` read | Reads from the embedded file. While the total is short of the request it opens the next part with `0x00D412B0` (`0x00D4137B`) and reads the remainder. It stops when no further part opens. The part boundary is found by a short read, not by the part size. |
| `0x00D41970` write | While position plus remaining exceeds the part size it writes the bytes that fit and calls `0x00D41770(index + 1)` (`0x00D419AE`, result ignored). It then writes the tail and adds the count to `+0x74`. |
| `0x00D418C0` seek | Accepts only origin 0. Divides the 32-bit offset by the part size with an unsigned `div` at `0x00D418D8`. The quotient is the part index and must be below the vector size. The remainder is the offset passed to `0x0044AC20`. |
| `0x00D413B0` close | Clears `+8`, `+0x74`, the base path and the vector, and closes the embedded file. |

Direct callers, from the `E8` scan.

| Member | Call sites |
| --- | --- |
| constructor `0x00D415F0` | `0x00CA8E56` in the function that writes vtable `0x0110BAE8` at `0x00CA8E25`, object at `this+0x54`. `0x00CBE819`, object at `this+0xB8`. |
| open `0x00D41840` | `0x00CBF227` with the argument shifted left by 20 bits (`0x00CBF21D`). `0x00CC60F7` with 0. |
| read `0x00D41340` | `0x00CC604F` and `0x00CC6063` in `0x00CC5FD0`. `0x00CC6108`, a `0x10`-byte read right after open. |
| write `0x00D41970` | `0x00CBEF0C`, `0x00CBEF4F`, `0x00CBF283` (a `0x10`-byte write after open), `0x00CBFA88` in `0x00CBF9E0`. |
| seek `0x00D418C0` | `0x00CBFA12` with offset 0 and origin 0, before the write at `0x00CBFA88`. |
| close `0x00D413B0` | `0x00CBFA8F`, `0x00CC5EDA`, `0x00CC6096`, `0x00CC616B`. |

The vtable catalog names `0x0110BAE8` as `Component::Install::InstallEncoder`,
with `0x00CBF9E0` in its slot 2. It names `0x00CC5FD0` as slot 2 of
`Component::Install::InstallReader`.

### Directory walker

`0x00D37230(dir, pattern, handler)` returns a count. It clears the error stack
(`0x00D37284`). The search string is a copy of `dir`, then `\` (`0x01110748`)
unless the last character is already `/` or `\` (set at `0x01110744`), then
the pattern. The string is converted by `0x00449000` and passed to
`FindFirstFileW` (`0x00D37389`).

Entries named `.` (`0x0111074C`) and `..` (`0x01110750`) are skipped. Nothing
else is filtered. An entry with attribute bit `0x10` goes to handler slot 2
(`0x00D37477`). Any other entry goes to handler slot 1 (`0x00D374DD`). A false
return ends the walk (`0x00D3750B`). After a true return the error stack is
cleared again and `FindNextFileW` (`0x00D3751B`) continues. `FindClose` runs
at `0x00D3752B`. The walker applies no sort.

### Directory create

`0x00D37ED0(path)` returns 0 for an empty path (`0x00D37F08`). It calls
`CreateDirectoryW(wpath, NULL)` at `0x00D37F4D`. Success, or a last error of
`0xB7` `ERROR_ALREADY_EXISTS` (`0x00D37F5D`), returns 1.

Otherwise it appends `\` to its working copy when the last unit is neither
`\` nor `/`, and scans from character index 3 (`0x00D37FAD`). At each `\` or
`/` it writes a terminator, calls `CreateDirectoryW` on the prefix
(`0x00D38030`), returns 0 on a failure other than `0xB7`, and restores the
unit as `\`. A length of 3 or less skips the loop and returns 1. The function
pushes no error code.

The ten direct callers are `0x00610457`, `0x0061048B`, `0x0090240E`,
`0x00904124`, `0x009097CB`, `0x0090A6A3`, `0x00C963FB`, `0x00CC62B5`,
`0x00D388D1` and `0x00D3B185`. The same list is recorded in
[process-startup-order.md](process-startup-order.md). The two `0x006104xx`
sites are covered in
[screenshot-capture-route.md](../input/screenshot-capture-route.md).

### Directory remove, clear, find and copy

`0x00D380F0(path, flag, callback, &count)`. When the flag is set it builds a
stack `ExecuteFunctionRemove` with the flag at `+4` and the callback at `+8`,
and walks the directory with pattern `*` (`0x01110734`) through `0x00D37230`
(`0x00D38187`). A non-empty error stack returns 0. It then calls
`RemoveDirectoryW(path)` at `0x00D38208`. A failure sends `GetLastError` to
`0x004568F0` and returns 0.

The remove handler for files, `0x00D38610`, calls
`0x00454020(path, flag, 0)`, counts a success, and then calls slot 1 of the
callback when one is set (`0x00D38650`). A false callback return raises
`0x29CD`. The handler for directories, `0x00D38700`, calls `0x00D380F0`
recursively (`0x00D38721`) and applies the same callback rule. The one flag
is both the recurse switch and the clear-read-only switch.

Direct callers of `0x00D380F0` are `0x008F503C`, `0x0090A86C`, `0x00CC61E1`,
`0x00CC644D` and the recursive site `0x00D38721`.

| Helper | Observed behaviour | Direct references |
| --- | --- | --- |
| `0x00D382B0` clear contents | Not a directory raises `0x29D0`. Runs `ExecuteFunctionRemove` with flag 1 over `*` (`0x00D3834B`). Returns the result of `0x00D377E0(path)`. It never calls `RemoveDirectoryW` on the directory itself. | none found |
| `0x00D383A0` find | Not a directory raises `0x29D1`. `ExecuteFunctionFind` (constructor `0x00D37130`, pattern at `+4`, callback at `+0x58`) walks `*`. The file handler matches each path against the pattern with `0x008E6210`, counts matches and calls the callback. A false return raises `0x29CE`. The directory handler calls the callback and recurses. | `0x00D387FF` only |
| `0x00D384C0` copy | A source that is not a directory raises `0x29D2`. An empty destination raises `0x29D3`. The `ExecuteFunctionCopy` constructor `0x00D38820` appends `/` to the destination when it ends in neither `\` nor `/`. It creates a missing destination with `0x00D37ED0` (`0x00D388D1`). For an existing destination with overwrite set it calls `0x00D376B0(dst, 0)` (`0x00D388C6`). The file handler `0x00D38900` skips an existing target unless overwrite is set, opens the source `rb` and copies with `0x00453EF0`. The directory handler `0x00D38AE0` recurses. | `0x00D38B79` only |

The two listed references are the recursive calls from the handlers
themselves. The scan covered `E8` rel32, `E9` rel32 and the absolute dword in
every section.

### File helpers

| Helper | Observed behaviour |
| --- | --- |
| `0x004531C0(path)` | `GetFileAttributesW` (`0x00453223`) is not -1 and bit `0x10` is clear. |
| `0x004533E0(path)` | The file exists, is not a directory and has bit 1 `FILE_ATTRIBUTE_READONLY` set. |
| `0x004532B0(path, flag)` | Returns 0 for a missing path or a directory. Otherwise sets or clears bit 1 with `SetFileAttributesW` (`0x0045336D`, result ignored) and returns 1. |
| `0x00454020(path, clearReadOnly, retries)` | `DeleteFileW` at `0x00454095`. On failure a missing file raises `0x29D4`. With the flag set it clears the read-only bit and tries again. It then decrements the retry count, calls `Sleep(100)` and loops while the count is not negative. When the count runs out it sends the saved last error to `0x004568F0`. |
| `0x004537F0(src, dst, clearReadOnly, retries)` | A missing source raises `0x29D4`. Flags start at 0 and become 2 `MOVEFILE_COPY_ALLOWED` (`0x00453903`) only when both wide paths have length 2 or more, a `:` at index 1 and first characters that differ after `0x009D7682`. `MoveFileExW` at `0x00453944`. Retry rule as for delete. |
| `0x004541C0` | Same shape with flags 1 `MOVEFILE_REPLACE_EXISTING` (`0x00454266`) or 3 on the cross-drive branch (`0x004542D9`). Each pass first deletes an existing destination with `0x00454020(dst, 1, 0)` (`0x004542F5`), then calls `MoveFileExW` (`0x00454321`). |
| `0x00453A40(path)` | Calls `0x009D77A6(wpath, &buf)` at `0x00453AAA`. On a 0 return it returns the 8 bytes at `buf+0x20`, otherwise 0. One direct caller, `0x006A70C0`. |
| `0x00453B30(path, &value)` | Copies the 64-bit value into two consecutive 8-byte locals and calls `0x009D6FE2(wpath, &pair)` at `0x00453BB2`. The result is ignored. No direct reference was found. |

### Path conversion

`0x00449000` reserves a buffer and calls `0x00448EF0`. That routine walks the
narrow string. A byte `0x02` starts an embedded tag that is skipped whole,
advancing by 3 plus the byte at offset 2 (`0x00448F11` through `0x00448F1C`).
Every other position is decoded by `0x00445850`, which accepts lead forms of
1 to 6 bytes and does not validate continuation bytes. A decoded value of 0
appends `*` (`0x00448F7B`). Values `0x10000` through `0x10FFFF` become a
surrogate pair (`0x00448FA5` through `0x00448FE4`). Surrogate-range and
out-of-range values are dropped. The routine calls no `MultiByteToWideChar`
and applies no case mapping.

The call lists of `0x00D3B010` and `0x00453C00` contain no case conversion and
no separator rewrite. Every Win32 file call named on this page is the
W-suffixed form.

### Error stack

The layer records failure detail on a per-thread stack of codes. The global at
`0x0126701C` holds a TLS index. The TLS block holds a top index at dword 0,
where -1 means empty, and codes at `+4 + 4 * i`. When the TLS index is -1,
`0x00457270` fetches a per-thread object (`0x8C` bytes, vtable `0x00F67860`)
from the manager at `0x0132D0E0`. That form is a ring of `0x21` entries with
16-bit indices at `+0x88` and `+0x8A`.

| Routine | Observed behaviour |
| --- | --- |
| `0x00456060` | Pushes one code. In the TLS form, a top index of `0x1F` shifts the entries down by one first (`0x00456091` through `0x004560C1`), which drops the oldest. The depth is 32. |
| `0x004564E0` | Clears, then pushes one code. |
| `0x0045B420` | Remaps in place and returns 1 for `0x70` to `0x29D7`, `0x2EE2` to `0x2723`, `0x2EE5` to `0x2722` and `0x2EE7` to `0x2724`. Otherwise returns 0. |
| `0x004568F0` | Win32 error entry. A remapped value is pushed alone after a clear. Any other value is pushed after a clear and followed by `0x4DBC`. |
| `0x00456960` | CRT error entry. The value `0x1C` becomes `0x29D7`. Any other value is pushed after a clear and followed by `0x4DBD`. |

Codes raised by the layer, read at their raise sites.

| Code | Raised when |
| --- | --- |
| `0x29CD` | A remove callback returned false. |
| `0x29CE` | A find callback returned false. |
| `0x29D0` | Clear contents: the path is not a directory. |
| `0x29D1` | Find: the path is not a directory. |
| `0x29D2` | Copy: the source is not a directory. |
| `0x29D3` | Copy: the destination is empty. |
| `0x29D4` | Delete or move: the file is missing. |
| `0x29D5` | `LocalFile`: null stream or bad argument. |
| `0x29D6` | `LargeFile`: null argument. |
| `0x29D7` | Disk full, from `0x70` or `0x1C`. |

`LargeFile` open, seek, size and tell, and the directory creator, return a
boolean and record no code.

## Interpretation

Each item in this section is an inference from the observations above.

- Slot roles. `LargeFile` slots 1 and 4 are read and write. Slots 2 and 3 are
  copy-from helpers, one bounded by a count and one that runs until the source
  stops. The role names come from the bodies. No string names them.
- CRT identities. `0x009D2980` is `_wfopen_s`, `0x009D6F47` is `fseek`,
  `0x009D7C75` is `ftell`, `0x009D6947` is `fread`, `0x009D739A` is `fwrite`,
  `0x009D8510` is `strchr` and `0x009D7682` is `tolower`. These rest on Ghidra
  function ID names and argument shapes. Under that reading `LocalFile+8` is a
  32-bit file length cached only for modes that contain `r`.
- `LocalFile` sharing. The constant `0x80` reaches the CRT share switch
  unchanged, and `EDI` holds `0x80000000` at the compare. A `LocalFile` opened
  `rb` then gets `FILE_SHARE_READ`, and any mode with write access gets share
  mode 0. The intermediate hops `0x009E05B6`, `0x009E8BD1` and `0x009E8B05`
  were not re-read instruction by instruction.
- Error codes. `0x70` is `ERROR_DISK_FULL`. `0x2EE2`, `0x2EE5` and `0x2EE7`
  are the WinINet timeout, invalid URL and name-not-resolved codes. `0x1C` is
  `ENOSPC`.
- `DivFile` role. It is the on-disk container of the `Component::Install`
  encoder and reader pair. The write caller passes a part size in MiB. Read
  mode assumes that every part except the last has the length of part 0.
- `DivFile` order. `0x00D42030` is an introsort and `0x00445B70` is a byte
  compare, which gives ascending byte order of the full found path. That order
  places `._00` through `._09` before `._0A` and matches the numeric order of
  the parts.
- Large offsets. 64-bit positions exist only in `LargeFile`. `LocalFile` and
  `DivFile` carry 32-bit lengths and offsets, so a divided file addresses less
  than 4 GiB through the seek member.
- Directory create. The scan start at index 3 skips a drive root such as
  `C:\`. `0x00D375D0` is a directory-exists test and `0x00D377E0` is a
  directory-is-empty test. `0x008E6210` is a wildcard match.
- `LargeFile` users. Sites `0x00908F92` through `0x0090E167` belong to the
  ZiPatch apply and reader code. `0x00909380` is stored as a code pointer in
  the function that writes the `Component::Patch::ZiPatch::ZiPatchApply`
  vtable, and `0x0090E0F0` sits beside `ZiPatchReader` slot 0 `0x0090E0D0`.
  Site `0x0087C9B4` sits among
  `Application::Main::Menu::Bootup::Patch::PatchPhase` code. Sites
  `0x0090186D` and `0x00901896` belong to patch download storage. Under that
  reading `LargeFile` serves only the in-client patch download and apply code
  and is not part of the resource load queue.
- Directory helper users. The `0x009xxxxx` callers are the in-client patcher.
  The `0x00CC6xxx` callers are the install reader side. `0x00C963FB` is the
  resource file thread write service. The `0x006104xx` callers are the
  screenshot directory setup.
- File times. `0x009D77A6` is a wide stat routine with 64-bit times, which
  makes `0x00453A40` a modification time getter. `0x009D6FE2` is a wide utime
  routine, which makes `0x00453B30` set access and modification time to one
  value.
- Case and separators. On a case-sensitive file system a mismatch between a
  composed name and the on-disk name is not corrected by this layer. The only
  case operation observed is the drive-letter comparison in the two move
  helpers.

## Consequences for a server or client implementation

The page concerns local file access only. It places no requirement on a
server.

For a client reimplementation, or for running the retail client on a
case-sensitive file system:

- Every path reaches the OS in the case and with the separators the caller
  composed. The layer never folds case. Only the directory creator rewrites
  `/` to `\`, and only in its own working copy.
- `DivFile` part discovery and every `LocalDir` walk depend on wide find
  wildcard matching of `<name>._*` and `*`. A host that matches those patterns
  with different case rules changes which parts are found.
- `LocalDir` visits entries in the order the OS enumeration returns them.
  `DivFile` fixes its own part order by sorting the found paths.
- Divided file parts are named `<base>._XX` with two upper-case hex digits,
  starting at `._00`. A reader finds a part boundary by a short read.
- `LargeFile` opens are synchronous and buffered with `FILE_SHARE_READ`. A
  second writer on the same file fails to open.
- Write-mode `LargeFile` opens create the missing parent directory chain. Read
  modes do not.
- Callers that pass a retry count wait in steps of 100 ms, and only when the
  file exists and is not read-only. A missing file fails at once.
- A reimplementation that keeps the error stack needs depth 32 with the oldest
  entry dropped, and the two-code form for unmapped Win32 and CRT errors: the
  raw value first, then `0x4DBC` or `0x4DBD`.

## Unknowns and limits

- The owning class of `0x00901810` is not established. It lies just below
  `Component::Patch::VersionCheckImpl` slot 3 `0x00901B10` and is reached only
  from the `0x008F5xxx` range, where the `LargeFile` deleting destructor also
  lives. Neither a version check reading nor a download storage reading is
  proven from instructions.
- The caller `0x008F503C` of the directory remove helper is in that same
  range. Its subsystem is not established.
- The exact return rule of `0x00D377E0` was not read to the end.
- The stem-matching helper `0x00D38E50` enumerates `dir + stem + ".*"`
  (`0x011107E8`), skips names that contain `.etc.` and keeps one best-ranked
  name. Its ranking rule in `0x0044C240` and `0x0044ADA0`, and the result
  contract at its caller `0x009A1FE1`, are open. This description was not
  re-derived from the instructions.
- The helpers `0x00D376B0` (directory read-only set or clear), `0x00D37B30`
  and `0x00D37C60` (free disk space) and `0x00454560` (whole-file digest) are
  leads only.
- The CRT routines behind `0x00453A40` and `0x00453B30` are not identified by
  name, and the field at `buf+0x20` is not proven to be a modification time.
- The literal `install writer` (`0x0110D588`) is pushed at `0x00CBEC3F` in a
  constructor that writes vtable `0x0110D510`, which the vtable catalog names
  `Component::Install::InstallWriter`. No `DivFile` call site lies in that
  constructor, and its relation to the encoder object was not traced.
- No direct reference reaches the clear, find or copy directory helpers from
  outside the layer. Whether a computed call reaches them is open.
- All results are static. No file was opened and no client was run.
