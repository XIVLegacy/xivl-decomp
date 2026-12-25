# Log module page store, log files and the UI string table

The client keeps chat and battle lines in a paged store with a fixed limit. A
page is 60 lines and the ring holds 20 pages, plus the page being filled. At
least the newest 1200 lines stay readable and never more than 1259. Each full
page is also written to `log/%08x.log` in the character's user folder. The
number is the page index since the last clear. It is not a character id and not
a date. The log code deletes no file, and the store does not read files back in
normal operation. `RaptureStringTable` is unrelated to this store. It resolves
`@N` references in UI text.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | 15996808 bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | `0x00400000`, all addresses below are VAs |
| Tools | Capstone x86-32 disassembly, raw PE dword reads, `config/ffxivgame.rtti.json`, `config/ffxivgame.vtable_slots.jsonl` |
| File sample | `log` folders written by a 1.23b client. Only sizes, integer fields and modification order were used |

`STATIC` is read from instructions or data. `INFERRED` is a consequence of
several static facts. `MEASURED` comes from the file sample. The analysis did
not observe a running client.

## Classes

STATIC. `Component::Log::LogModule` has vtable `0x01108D5C` and constructor
`0x00C9ADA0`. `Application::Misc::RaptureLogModule` has vtable `0x00F91434` and
constructor `0x004DEE90`. It is `0x74` bytes (`0x004DC62E`) and replaces only
slot 0. Every store rule below is base class code.

| Slot | Function | Contract |
|---:|---|---|
| 0 | `0x00C9BB50`, derived `0x004DEF90` | Deleting destructor |
| 1 | `0x00C9AE50` | Clear, then resize the ring to 20 null entries |
| 2 | `0x00C9AE70` | Set the folder key. A changed key also clears. An equal key does nothing |
| 3 | `0x00C9A8B0` | Newest line id, count minus 1, so -1 when empty |
| 4 | `0x00C9A8C0` | Oldest advertised line id, -1 when empty |
| 5 | `0x00C9A8D0` | Advertised line count, the smaller of the count and 1200 |
| 6 | `0x00C9A8E0` | Append a string object. Calls slot 7 with its bytes and length |
| 7 | `0x00C9AD40` | Append bytes and length. Returns the new line id |
| 8 | `0x00C9A910` | Copy one line to a string. An unreadable line gives an empty string |
| 9 | `0x00C9A9F0` | Return a pointer to one line and its length, or 0 |

| Module offset | Content |
|---:|---|
| `+0x04` | `ResourceModule`, from the owner's `+0x174F4` |
| `+0x08` | Folder key |
| `+0x0C` | Number of pages closed since the last clear, also the next page number |
| `+0x10` | Number of lines appended since the last clear, also the next line id |
| `+0x14` | Oldest advertised line id |
| `+0x18` | Ring of page pointers, a deque. Index 0 is the newest closed page |
| `+0x2C` | Vector of cumulative line end offsets for the open page |
| `+0x3C` | Byte vector of the open page, `0x1E00` bytes reserved (`0x00C9AE18`) |
| `+0x4C` | Derived: vector of line id deques, one `0x14` byte entry per category |
| `+0x5C`, `+0x60` | Derived: TextModule pointer and parameter set |

The line text and the category index are in
[pool feed](logcontrol-pool-feed.md) and
[line format](logcontrol-line-format.md#lf-03-the-line-builder).

## Append and eviction

STATIC. Slot 7 runs these steps in order.

1. Append the bytes to the open page and push the new total length
   (`0x00C9BAE0`). No terminator is added. There is no length limit here.
2. Take the old count as the line id and add 1 to the count
   (`0x00C9AD59..0x00C9AD65`).
3. If the old count was at least 1200, add 1 to the oldest id
   (`0x00C9AD5C..0x00C9AD6A`).
4. If the open page now has at least 60 lines, close it with `0x00C9AAE0` and
   empty the two vectors (`0x00C9AD7D..0x00C9AD8B`).

STATIC. Closing a page (`0x00C9AAE0`) deletes the page at the back of the ring,
pops that entry, builds the new page and pushes it at the front. The ring
therefore stays at 20 entries. It starts as 20 null entries (`0x00C9AE28`).
Only a page close evicts, and it evicts one whole page.

INFERRED. With `N` lines appended, let `n = N mod 60` and `P = N / 60`.

| Quantity | Value |
|---|---|
| Oldest advertised id, slot 4 | `max(0, N - 1200)`, or -1 when `N` is 0 |
| Oldest id that slot 9 can still return | `60 * max(0, P - 20)` |
| Lines held in memory | `n + 60 * min(P, 20)` |

Slot 9 can return up to 59 lines older than the id that slot 4 reports.

## Read contract

STATIC. Slot 9 takes a line id and a pointer that receives the length.

1. A negative id means the newest line. An empty store returns 0
   (`0x00C9A9F6..0x00C9AA09`).
2. An id at or past the count returns 0 (`0x00C9AA0F`).
3. Let `d` be the newest id minus the requested id. If `d` is below the number
   of lines in the open page, the line comes from the open page
   (`0x00C9AA27..0x00C9AA63`).
4. Otherwise the ring index is `(d - open lines) / 60`. An index of 20 or more
   returns 0 (`0x00C9AA81..0x00C9AA92`). This is how an evicted line reads.
5. A page returns the length and pointer through `0x00CB38C0` and
   `0x00CB38F0`. A page without data returns 0.

The length output is not written on the early returns. The pointer refers to
store memory and is not terminated. An append can move the open page, and a
page close or a clear can free it, so a caller must copy the line at once.

## What a burst loses

STATIC. The append path has no rate limit and drops nothing on entry. A line
is lost only when its page leaves the ring.

INFERRED. A reader that polls before 1200 further lines arrive misses nothing.
A slower reader finds its next lines gone from memory.

STATIC. The LogControl filter `0x00591F80` does not skip such a gap. It reads
the line after its saved id at document `+0x17C`. When `0x004C3F10` fails, it
leaves the loop without advancing that id (`0x0059205F..0x005920FC`), and
`0x004C3F10` fails when slot 9 returns 0 (`0x004C3F7C..0x004C41EA`).

INFERRED. A control with a nonempty `Categories` list whose next line was
evicted stays at that line on every later poll and shows no new lines. These
events move it again:

| Event | New saved id |
|---|---|
| `Categories` change, `0x00593980` | Slot 4 minus 1, at least -1 |
| Reset with argument 1, `0x00592160` | Slot 3, or -1 without a module |
| Store clear | Unchanged. Reading resumes when new ids pass the saved id |

STATIC. Binding a document to the module (`0x00593950`) resets the saved id to
-1, not to slot 4 minus 1. The first read is then line 0.

INFERRED. A control that already has categories when it binds to a store that
has evicted line 0 meets the same stall. A later `Categories` change clears
it. No installed window was shown to reach this case.

## Clear

STATIC. `0x00C9ABC0` first closes the open page if it holds any line
(`0x00C9ABC6..0x00C9ABE0`). It then deletes all pages, newest first, empties
the open page and zeroes `+0x0C`, `+0x10` and `+0x14`. The next line has id 0
and the next page has number 0.

| Trigger | Path |
|---|---|
| Opcode `0x0002` in the receive dispatcher `0x004DC690` | `0x004DCC4C` calls `0x004DC5D0` with the source key of the record. An existing module at owner `+0x660` gets slot 2 with that key, then slot 1. Without a module one is created with that key |
| `_clearLogPool` | `0x004D6EE0` tail-calls slot 1. See [pool clear](logcontrol-pool-feed.md#pool-clear) |
| Owner destruction | `0x004DBB7F`, then the deleting destructor |

STATIC. Slot 1 runs even when the key did not change, so every `0x0002` record
that reaches this arm clears an existing store. The other steps of the arm are
in [clientbound 0x0002](../net/session-control-opcodes.md#clientbound-0x0002).

STATIC. Slot 2 stores the new key before it clears (`0x00C9AE7C..0x00C9AE7F`).
The partial page of the old key is therefore saved into the folder of the new
key.

STATIC. The published-line dispatcher `0x004D6D90` drops a line when the module
pointer is null (`0x004D6DB6..0x004D6DBE`). Lines published before the first
`0x0002` record are not kept.

## Log files

### Path and number

STATIC. `0x00CB37C0` formats `log/%08x.log` (`0x0110C7CC`) from one integer.
Its two callers are the page constructors `0x00CB39C0` (write, call
`0x00CB3A4C`) and `0x00CB3820` (read, call `0x00CB386F`). `0x0044AC40` builds
the full path:

`<user root>\user\<key as %08X>\log/<page number as %08x>.log`

The user root is the string at `0x0132CC48`, the same root and folder rule as
the [user `game` file](../input/game-controller-startup.md). The folder name
uses upper case hex and the file name uses lower case hex.

The key is the source key of the `0x0002` record. The same dispatcher arm
creates the type 8 element for that key and stores it as the current id
(`0x004DCC2F..0x004DCC41`).
The page number is module `+0x0C`. For every page, first line id equals 60
times the page number.

### Format

STATIC. The write constructor lays the page out in one buffer
(`0x00CB3A95..0x00CB3B13`). All integers are 32-bit little endian. `C` is the
number of lines, 1 to 60.

| Offset | Size | Content |
|---:|---:|---|
| 0 | 4 | First line id |
| 4 | 4 | End line id, exclusive. `C` is this value minus the first id |
| 8 | `4 * C` | End offset of each line, relative to the text area |
| `8 + 4 * C` | last end offset | Line bytes, packed with no separator |

Line `i` spans from the previous end offset, or 0 for the first line, to its
own end offset. The file has no magic, version, time stamp, checksum or
encryption. Each line is the stored form `CCCC:sender:text`, before the text
formatter runs. A line can contain zero bytes and newlines cannot be used as
separators.

MEASURED. In every sampled file the first id was 60 times the number in the
name, the line count was 1 to 60, the end offsets did not decrease, the size
was `8 + 4 * C` plus the last offset, and every line began with four upper case
hex digits and a colon. No line ended in a zero byte, and some had zero bytes
inside.

### When a file is written

STATIC. Every page close builds one page object of `0x14` bytes and one write.
There is no timer and no setting check on this path.

1. ResourceModule slot 5 (`0x00C98E40`) creates a Resource of the exact page
   size. Its last argument is 0, so a live Resource with the same path is not
   reused.
2. The constructor fills the buffer. The page keeps using this buffer as its
   memory copy.
3. ResourceModule slot 4 (`0x00C99600`) sets Resource state 4 and queues it on
   the priority queue of the
   [file thread](resource-load-queue.md#queues-and-the-file-thread). It
   registers no listener, so a failed write is not reported to the log module.

STATIC. The file thread opens the file with mode `wb` (`0x01108934`) and writes
the whole buffer at offset 0 (`0x00C96380`). An existing file with that number
is replaced.

### Numbering, rotation and stale files

INFERRED. Numbering restarts at 0 after each clear, so a new session overwrites
files from `00000000.log` upward. Higher numbered files from an earlier, longer
session stay. The two page constructors are the only users of the path builder,
and neither limits the file count nor deletes a file. A folder can mix
sessions, so the number gives order only within one session.

MEASURED. Sampled folders had low numbers with later modification times than
higher numbers, and a one-line `00000000.log` beside older full pages.

### Pages that do not reach the disk

STATIC. The batch routine `0x00C96850` opens every file of a batch before it
services any of them. The write service `0x00C96380` then creates the missing
folders, all levels, through `0x00D37ED0`. If the open failed, the service sets
state 6 and writes nothing. No retry follows.

INFERRED. The first page saved for a character whose `log` folder does not
exist is lost on disk, although the folder is created. Any other page opened in
the same batch is lost too. The pages stay readable in memory.

STATIC. The open is skipped when the Resource cancel flag at `+0xB8` is set or
the reference count at `+0xB4` is 0 (`0x00C96922..0x00C9693C`). The Resource
starts with count 1 (`0x00CAEE9E`) and the write queue adds none. Deleting a
page releases that count and leaves the cancel flag clear
(`0x00CB3BD4..0x00CB3BE4`, `0x00CAECA0`). The write service does not repeat the
two checks. It creates missing folders for a skipped file as well.

INFERRED. A clear queues the partial page and deletes it at once. The file is
written only if the file thread opens it in between, so the tail of a session
may or may not be saved. A full page that is evicted while its write is still
queued is lost in the same way.

MEASURED. The sample is consistent with both rules. Some folders had numbers
from 1 upward with no `00000000.log`, one `log` folder was empty, and several
folders ended in a page with fewer than 60 lines.

### Read back

STATIC. The only read path is in slot 9. When the ring entry is null,
`0x00C9A970` creates a read page and slot 9 returns 0 for that call
(`0x00C9AAC0..0x00C9AAD4`). The read page requests the file through
ResourceModule slot 3. On success its listener `0x00CB3940` takes the ids and
the tables from the buffer. It tests only that the buffer pointer is not null
and that the page has no data yet. It checks no field, key or file size.

INFERRED. Normal operation does not reach this path. Line ids start at 0 after
a clear, so a valid id never selects one of the initial null entries. A null
entry within range needs a failed page allocation. The path would also ask for
the wrong file. It passes `+0x0C` minus the ring index as the number, while the
page at index 0 has number `+0x0C` minus 1.

INFERRED. Old log files are not shown after a restart. No other code uses the
file name string.

## RaptureStringTable

STATIC. `Application::Misc::RaptureStringTable` has vtable `0x00F90AAC`, one
slot (the deleting destructor `0x004D63D0`) and constructor `0x004CF350`. Its
only construction is inside `RaptureSqwtInterface` at `+0x3C` (`0x0054E233`).
It has no reference to the log module.

STATIC. It holds no string rows. It keeps two queues of pending text and asks
the TextModule at `+0x268` for each string. Each queue is a tree ordered by
owner address, not by arrival. The bytes at `+0x264` and `+0x265` are the
changed flags of the two queues. The default sheet name at `+0x04`
is `xtx/_text_ui` (`0x004CF408`), and `+0x288` is the language column chosen at
construction.

| Interface slot, table `0x00FA2D8C` | Target | Role |
|---:|---|---|
| 7 | `0x004CF650` | Process a text assignment |
| 8 | `0x004CF180` | Drop pending text of one owner and one property |
| 9 | `0x004CF260` | Drop all pending text of one owner |
| 16 | `0x004CF060` | Drain both queues |

STATIC. Slot 7 first drops pending text for the same owner and property. Then
it selects one arm. The encoded flag is the fourth argument.

| Input | Result |
|---|---|
| Not encoded, first byte is not `@` | Returned unchanged |
| Not encoded, `@` and then a digit | Queue `+0x270`. The number is the row id |
| Not encoded, `@` and then no digit | The text without its leading `@` characters. `0x00446FB0` finds the first character that is not `@` |
| Encoded, formatter succeeds, no leading `@` | Formatted text, at once |
| Encoded, formatter succeeds, leading `@` | Joins the two `@` arms above |
| Encoded, formatter fails | Queue `+0x27C`, formatted again on each drain |

A queued text returns the sentinel at `0x01356DA8`.

STATIC. A drain tries each entry whose owner is null or has bit 0 set at
`+0x20`. Queue `+0x270` uses TextModule slot `+0x0C` with the named sheet, or
the default when the name is empty. Queue `+0x27C` uses slot `+0x08`. A zero
result keeps the entry for the next drain. A nonzero result removes it and
assigns the text to the owner's property, or to a string when the owner is
null (`0x004CED30..0x004CEFED`). A drain clears the changed flag of its queue
first. When an assignment sets the flag again, the drain restarts at the first
entry (`0x004CEFED..0x004CEFF3`).

The row syntax, named sheets, arguments and retry rules are in
[SQWT plain text references](sqwt-plain-text-reference-lookup.md). The served
ids are therefore the row ids of `xtx/_text_ui`, or of the sheet that the
reference names. The class has no id range of its own.

## Reproduction

Read the vtables `0x01108D5C`, `0x00F91434`, `0x0110C7E0`, `0x01108C3C`,
`0x0110C4C0` and `0x00F90AAC`. Disassemble the module functions
`0x00C9A8B0..0x00C9AE94`, the ring helpers `0x00C9B070`, `0x00C9B410` and
`0x00C9BAE0`, the page functions `0x00CB37C0..0x00CB3C3B`, the write service
`0x00C96380`, the batch routine `0x00C96850`, the dispatcher helper
`0x004DC5D0`, the filter `0x00591F80` and the string table functions above. To
check a file, read the two ids, then the offset table, and compare the size.

## Open

- How often a poll gap of 1200 lines happens, and whether a hidden LogControl
  keeps polling, were not traced.
- No reader of the per-category line id deques at `+0x4C` was traced.
- The outcome of the race between a clear and the file thread was not timed.
- The five strings at `RaptureStringTable+0xC0` are constructed and destroyed.
  No other use was found in the routines read here.
- Which windows set `Categories` before they bind to the module was not traced.
