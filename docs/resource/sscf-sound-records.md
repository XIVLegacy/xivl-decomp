# SSCF sound records

This page records how the retail 1.23b client reads the tables and sound
entries of an SSCF container, and how a sound entry becomes a runtime sound.
The reviewed `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` and image
base `0x00400000`. All addresses are VAs.

The method is static disassembly with Capstone, little-endian reads of PE
data, and RTTI vtable reads for class names. File figures come from a header
census of all 77694 SSCF files below `data/` of a retail 1.23b installation.
The decoded length of song 5 comes from an offline ffmpeg decode.
No result here comes from a running client.

`STATIC` marks an instruction or table reading. `OBSERVED` marks a file
measurement. `INFERRED` marks an interpretation.

The container framing, the stream header and the codec counts are in
`xivl-tools:docs/formats/sscf.md`. The bus byte, the input limits and the rule
record call are in [Sound effect triggers](sound-effect-triggers.md). The
runtime layout record is in [Layout sound objects](layout-sound-objects.md).

## Opening a container

STATIC. `0x00B5EB70` requires `SEDB` at file `+0x00` and `SSCF` at `+0x04`.
It refuses a revision at `+0x08` above 3 (`0x00B5ECCF..0x00B5ECD3`). With a zero
second argument it builds an ActualBank, vtable `0x010B26AC`, which loads the
header through `0x00B77EE0`. A nonzero argument builds a ToolBank instead.

## Header counts and tables

STATIC. The loader `0x00B77EE0` takes the table header position from u16 file
`+0x0E`, which is `0x30` in every installed file. The offsets below assume that
value. Each table is an array of u32 file offsets.

| Count | Table offset | Contents | Accessor |
|---|---|---|---|
| u16 `+0x30` | inline array at `+0x50` | sound entries | `0x00B77FA0` |
| u16 `+0x32` | u32 `+0x38` (table A) | track command streams | `0x00B77FF0` |
| u16 `+0x34` | u32 `+0x3C` | stream headers | `0x00B78010` |
| u16 `+0x30` | u32 `+0x40` (table C) | one layout record per sound | `0x00B78080` |
| none checked | u32 `+0x48` (block D) | rule records | `0x00B87D70` |

- The inline array starts at the table header plus the value of `0x00B7A290`,
  which is `0x20` for revisions 2 and 3. The dword at `+0x50`, called block E
  in the format page, is therefore the offset of sound entry 0.
- The first four accessors use element 0 for an index at or past the count.
- `0x00B87D70` reads block D only for revision 3. It also requires bank flag 8
  and entry flag bit 7 to be clear. The index is the high half of the entry
  flags. It has no range check.
- `0x00B78343..0x00B78350` copies a table C record as `0x80` bytes.
- OBSERVED: in all 77694 installed files the tables stand four times the count
  apart, rounded up to 16 bytes.

STATIC. `0x00B78010` resolves a stream index with bit `0x8000` set in another
bank when one is available. The driver virtual `+0x8C` returns the first open
bank with bit 0 of its flags at `+0x48` set (`0x00E382C0`, `0x00B5F830`). The
low 15 bits index that bank.

### Table C record

OBSERVED. A table C record starts with u16 size `0x80`, type 3 and version 1
in 74243 files, and with u16 size `0x60`, type 3 and version 0 in 3451 files.

INFERRED. The type and version bytes sit where the runtime layout record has
them, so a table C record is a layout sound record of type 3. The manager
copies the same `0x80` bytes for that type and builds a PointSound.

STATIC. The create routine `0x00E39460` fetches the record and reads its byte
`+0x0D` (`0x00E395DC..0x00E39618`). The byte is 0 in every installed file. On a
3D bus `0x00B31470` copies the record, changes some fields and creates a layout
sound from the copy, see
[module plays on a 3D bus](sound-playback-rules.md#module-plays-on-a-3d-bus).

### Bank number at `+0x36`

STATIC. The loader stores u16 `+0x36` as the bank number at bank `+0x10`.

- `0x00B60C10` files the bank in one of 64 lists at `0x013671D8`, chosen by the
  low six bits of the number.
- The full sound id is 1000 times the bank number plus the local id of the
  entry (`0x00B78870`, `0x00B6F250`).
- Lookup by full id takes the remainder by 1000 and compares it with the entry
  local id (`0x00B780D0`, `0x00B78170`, `0x00B78220`).
- A track command can name a stream by bank number and stream index. See
  [Streams named by a track](#streams-named-by-a-track).

OBSERVED. The files hold 920 distinct numbers. Many files share one number, so
the number does not identify a file.

## Sound entry

STATIC. The base constructor `0x00B6ED30` copies the first `0x10` bytes of the
entry to sound `+0x10` and then reads the optional blocks.

| Offset | Type | Use |
|---|---|---|
| `+0x00` | u8 | number of track references |
| `+0x01` | u8 | one-based bus |
| `+0x02` | u8 | priority (`0x00B70EC0`) |
| `+0x03` | u8 | kind (`0x00B70F20`) |
| `+0x04` | u16 | flags |
| `+0x06` | u16 | rule record index, or external attribute index with flag bit 7 |
| `+0x08` | float | volume factor |
| `+0x0C` | u16 | local id |
| `+0x0E` | u8 | returned by `0x00B71050`, meaning not established |
| `+0x0F` | u8 | runtime memory of the last pick |

- For revision 2 and later the volume multiplies into the sound gain
  (`0x00B74B63..0x00B74B71`, `0x00B74FAD`).
- The loader sets `+0x0F` of each entry to `0xFF`
  (`0x00B77F53..0x00B77F6C`). The file value is not used.
- The external attribute index is used only while the external table is enabled
  (`0x00E38EA7..0x00E38EC8`).
- The entry holds no voice limit. The rule record and the bus carry the limits.

### Optional blocks

STATIC. Three flag bits add blocks after the first `0x10` bytes, in this order.

| Flag bit | Size field | Read by the client |
|---:|---|---|
| 8 | u32 at block `+0x00` | u8 count at `+0x04`, then records of `0x10` bytes from `+0x10`, each with a u8 at `+0x00` and a float at `+0x04` |
| 10 | u8 at block `+0x00` | u8 bus at `+0x01`, u32 time at `+0x04`, float gain at `+0x08` |
| 11 | u8 at block `+0x01` | u8 step count at `+0x02`, one float per step from `+0x14`, stride `0x10` |

- The bit 10 block lowers or raises a numbered bus while the sound object
  exists. See [Bus gain block](#bus-gain-block).
- The bit 11 block supplies values and fade times to the step selector
  `0x00B6F2D0`.

OBSERVED. Bit 8 is set in no installed file, bit 10 in 8 files and bit 11 in
3 files. The bit 10 block is `0x10` bytes and the bit 11 block is `0x50` bytes
with two steps.

### Bus gain block

STATIC. The bit 10 block works on the second gain of the bus it names, the
interpolator at bus `+0x30`.

- The sound takes hold when it starts (`0x00B7077B..0x00B707BA`) and lets go in
  its destructor (`0x00B701E1..0x00B70210`). The hold therefore includes any
  fade out.
- The bus counts holders at `+0x54`. The first holder ramps the gain to the
  block float over the block time (`0x00B620EC..0x00B6210E`). Later holders only
  raise the count, and their gain and time are ignored.
- The last release ramps the gain to 1.0 over the time of the sound that
  releases last (`0x00B6219C..0x00B621DD`). A time of 0 sets the value at once.
- On a numbered bus the product of the first gain `+0x0C` and the second gain
  multiplies the volume of every sound on the bus
  (`0x00B6254B..0x00B625D9`). A sound that joins later gets the current product
  (`0x00B62431..0x00B6245D`).
- Bus byte 0 resolves to the master bus (`0x00B57270..0x00B57281`), a
  `MasterBusXA2` with table `0x010AF048`. Its update `0x00B68C60` and gain setter
  `0x00B68B40` use only the first gain, and its add-sound slot `0x00B846D0` is an
  empty return.

INFERRED. A block with bus byte 0 has no audible effect, because the ramp it
stores never runs. Times are milliseconds, see
[Interpolator](sound-playback-rules.md#interpolator).

OBSERVED. All eight sounds with the block play on bus 4.

| File below `data/` | Bus byte | Gain | Time |
|---|---:|---:|---:|
| `03/5B/00/41.DAT` | 1 | 0.3 | 200 |
| `03/5B/00/46.DAT`, `47.DAT`, `48.DAT` | 1 | 0.2 | 350 |
| `07/FE/00/4F.DAT`, `5D.DAT`, `65.DAT` (songs 79, 93, 101) | 1 | 0.2 | 500 |
| `07/FE/00/6B.DAT` (song 107) | 0 | 0.2 | 500 |

### Track references

STATIC. The reference list follows the last optional block
(`0x00B72F1D..0x00B72F3E`, `0x00B73D51..0x00B73D76`). An element is a u16 track
index and a u16 stream index. Kinds 2, 4 and 5 add a u32, so their elements are
8 bytes. Stream bit `0x4000` means that the element sets no stream
(`0x00B72F92`, `0x00B7407A`, `0x00B733FC`).

The duration helper `0x00B7A370` uses 8 bytes only for kinds 2 and 4. For kind 5
it disagrees with the class that plays the sound. The four installed kind 5
entries hold 8-byte elements, which agrees with the class.

## Kind and runtime class

STATIC. `0x00B5DDC0` chooses the class. Kind `0x80` is refused
(`0x00B5E03C..0x00B5E04A`). An entry with at most one reference, or with kind
2, 4 or 5, uses the byte map `0x00B5E26C` and the jump table `0x00B5E24C`. Any
other entry goes to `0x00B5A480` with jump table `0x00B5A744`.

| Kind | Path | Class | Constructor |
|---:|---|---|---|
| 1 | at most one reference | MonoSound | `0x00B74AE0` |
| 1 | several references | MultiSound | `0x00B72DF0` |
| 2 | any | RandomSound | `0x00B73CE0` |
| 3 | several references | StereoSound | `0x00B71C70` |
| 4 | any | CycleSound | `0x00B734B0` |
| 5 | any | OrderSound | `0x00B73360` |
| 6 | several references | Surround4chSound | `0x00B714F0` |
| 7 | several references | EngineSound | `0x00B71720` |
| 8 | at most one reference | DialogSound | `0x00B73170` |
| 9 | several references | FixedVolumeSound | `0x00B71360` |
| 10 | several references | FixedPositionSound | `0x00B710C0` |
| 11 | at most one reference | MonoSound, then virtual `+0x174` | `0x00B74AE0` |

Every other combination returns no sound (`0x00B5E083`, `0x00B5A72B`). For
kind 11 the virtual `0x00B73300` sets byte `+0x331` of the sound. The table
covers containers held in memory. The create routine also returns no sound when
no sound slot or track object is free. A bank with flag 8 takes the stream file
classes on a separate branch at `0x00B5DED8`.

## Picking a track and a stream

STATIC. The create routine calls virtual `+0x178` after construction
(`0x00B5E206..0x00B5E212`). For the picking classes this reaches virtual
`+0x17C`.

- RandomSound, `0x00B73F50`. The client draws an integer from 0 to 99 with
  `0x00A012E0`. It takes the first element whose cumulative threshold is not
  below the draw. An element whose threshold equals the one before it is
  skipped. When the track equals the last pick, it takes the next eligible
  element in list order, with wraparound (`0x00B74013..0x00B7404D`). If no
  threshold reaches the draw, the function sets no track. The object keeps at
  most ten elements.
- CycleSound, `0x00B73580`. The draw and the repeat rule are the same, without
  the test for equal thresholds. Two u32 after the list hold a base time and a
  random span (`0x00B7350A..0x00B73543`). The timer starts at the base. The
  update `0x00B737A0` counts it down only after the current track has finished,
  and picks again when it ends. The next timer is the base plus a random part
  of the span (`0x00B73A35..0x00B73BF1`).
- OrderSound, `0x00B733A0`. The position is the last position plus one, modulo
  the reference count. The first pick after a load is position 0, because
  `0x00B783C5` reads the stored `0xFF` as -1. OrderSound does not read the
  threshold for its pick.
- MultiSound, `0x00B72DF0`. Every reference gets its own track object
  (`0x00B72F5B..0x00B72FDE`), and the start routine `0x00B71E70` starts them
  together.
- DialogSound, `0x00B73170`. It uses the first reference only. It then sets a
  channel volume vector whose only nonzero value is the third
  (`0x00B731BC..0x00B73237`).

The last pick lives in the loaded entry at `+0x0F`, so it is shared by all
sounds of that entry until the bank is loaded again. RandomSound and CycleSound
store the track index there. OrderSound stores the list position. A bank with
one sound uses entry 0. A bank with more uses the local id as the entry index
(`0x00B733A6..0x00B733C8`, `0x00B78400`).

For RandomSound and CycleSound a static index at `0x012FDF14` can force the
element. Its file value is -1, which leaves the pick to the rules above
(`0x00B90C40`).

## Streams named by a track

STATIC. A track is a list of commands, each a u16 opcode with its operands. The
interpreter dispatches through the 55 cells at `0x00B6CB34`. A track may open
with u16 `0x2F` and a u16 version. `0x00B6B970` skips these four bytes and
refuses a version above `0x0B`.

STATIC. Track opcode `0x0F` carries a u16 bank number and a stream index
(`0x00B6EA90`, `0x00B6E410`). When the number differs from the sound's own bank,
`0x00B5F900` returns the first open bank with that number. If no such bank is
open, or if it has flag 8, the command sets no stream. A negative index is a
list length, and the client picks one listed stream at random
(`0x00B6E436..0x00B6E44E`). Opcode `0x2C` has the same operand form. It only
stores the reference at track `+0x24C` (`0x00B6C9EE..0x00B6CA0B`), and
`0x00B6E600` sets that stream for opcodes `0x28` and `0x32`.

OBSERVED. All 83202 installed tracks were decoded up to their first end opcode.
Opcode `0x0F` occurs in 208 files, always names the bank number of its own file,
and never uses the list form. Opcode `0x2C` was not found.

## Containers without streams

OBSERVED. All 43028 files without streams have one sound entry of kind `0x10`
with zero references, and no track. They still have a table C record and a rule
record.

STATIC. Kind `0x10` with zero references reaches the byte map, whose cell leads
to `0x00B5E083`. `0x00B5DDC0` returns no sound. Such a container plays nothing
through this path and names no stream elsewhere. Its purpose is not
established.

## MARK chunk

STATIC. The chunk test is bit 0 of the stream header dword `+0x1C`.
`0x00B7A190` returns the chunk at stream header `+0x20` when the bit is set.
`0x00B7A170` skips one chunk by the length at chunk `+0x04`. No reader compares
the tag, and the byte string `MARK` does not occur in the executable.

| Chunk offset | Type | Meaning |
|---|---|---|
| `+0x00` | 4 bytes | tag, not checked |
| `+0x04` | u32 | chunk length |
| `+0x08` | u32 | position restored on a loop |
| `+0x0C` | u32 | no reader found |
| `+0x10` | u32 | mark count |
| `+0x14` | u32 array | mark positions |

- `0x00B89DB0` adds the decoded length of each submitted buffer to a running
  position. It divides bytes by the channel count and by two, so the unit is
  one 16-bit sample frame. It returns true when the position reaches the next
  mark. The position includes the buffer about to be queued. On a loop it
  restores `+0x08` and seeks the first mark at or after it.
- The caller then sets the XAudio2 buffer context to 1
  (`0x00B8A91E..0x00B8A927`). The buffer start callback `0x00B8A3B0` tests that
  value and calls the track function `0x00B6C320`. The change falls at the start
  of the buffer that reaches the mark, so it is up to one buffer early.
- `0x00B6C320` compares a requested and a current state and submits a channel
  matrix, see [Kind 11 mix states](#kind-11-mix-states). Track opcode `0x2D` calls
  it in the same way (`0x00B6CA0D`).
- Kind 11 makes the request. Its byte `+0x331` lets sound virtual `+0x74`
  (`0x00B750C0`) and the update pass a value to `0x00B74830`. The values 0.0,
  1.0 and 2.0 request states 0, 1 and 2 through `0x00B6A6E0`. This holds for a
  voice of more than four channels or with entry flag bit 12 set. Any other
  value then changes nothing. Without either condition the weights 1 - value for
  channels 0 and 1 and value for channels 2 and 3 go out at once as a
  four-channel matrix (`0x00B74846..0x00B74929`).
- `DynamixStreamSound` (`0x00B763A0`, `0x00B761D0`) and `StreamSoundEx`
  (`0x00B768E0`, `0x00B76550`) have their own senders with the same rule for 0.0,
  1.0 and 2.0.
- The chunk is stored for the voice only on codec 6 paths (`0x00B8A7AB`,
  `0x00B8BC80`, `0x00B8BE35`). Two of those paths copy `0x54` bytes, which is
  room for 16 positions.

INFERRED. The marks are switch points. A requested change between channel groups
waits for the next mark. The codec 6 transfer object is built with 2048 bytes
per channel (`0x00B8A758..0x00B8A777`), so a change is at most 1024 frames
early.

OBSERVED. The chunk occurs on 286 streams in 142 files. 284 of them use codec
12, for which no reader was found. The two codec 6 streams are in
`data/07/FE/00/03.DAT` with 2 marks and `data/07/FE/00/05.DAT` with 52 marks.
The second file is song 5, a six-channel stream and the only installed sound of
kind 11. Its marks run from 88200 to 4586400, each 88200 frames apart, which is
two seconds at its sample rate of 44100 Hz. The last mark equals the decoded
length, and the loop position `+0x08` is 352800, the fourth mark. Positions rise
within every chunk.

### Kind 11 mix states

STATIC. Track dword `+0x1F4` holds the requested state in bits 0 and 1, the
current state in bits 2 and 3, and a transition flag in bit 4. Track setup clears
all five bits (`0x00B69FDB`, `0x00B6ACC6`).

For a six-channel voice the matrix has one weight per stereo pair. Channels 0, 2
and 4 feed output 0, and channels 1, 3 and 5 feed output 1. Every other cell is 0
(`0x00B6C426..0x00B6C54F`).

| Event | Pair 0/1 | Pair 2/3 | Pair 4/5 |
|---|---:|---:|---:|
| start of the sound | 1 | 0 | 0 |
| first mark after a request for state 0 | 1 | 0 | 1 |
| next mark | 1 | 0 | 0 |
| first mark after a request for state 1 | 0 | 1 | 1 |
| next mark | 0 | 1 | 0 |
| first mark after a request for state 2 | 0 | 1 | 0 |
| next mark | 0 | 0 | 0 |

- The start routine requests state 0 and applies the matrix without the
  transition flag (`0x00B74341..0x00B74363`).
- A changed state sets the flag at its first mark
  (`0x00B6C3AC..0x00B6C415`). The next mark clears it when no newer request
  differs (`0x00B6C345..0x00B6C3AA`). With no change and the flag clear, a mark
  does nothing.
- The weights change in one step. There is no fade.
- After state 2 the second mark also calls `0x00B6E1E0` with code `0x0C`, which
  sets track flag bit 3 at `+0x22C`. For a playing voice whose loop end is above
  its loop start, voice virtual `+0x40` goes on to the source voice stop and
  buffer flush (`0x00B6E252..0x00B6E27E`, `0x00B883F0..0x00B8845B`).
- For any other channel count the routine submits a four-channel matrix with
  pairs 0/1 and 2/3 only, so there is no transition pair
  (`0x00B6C55B..0x00B6C5F5`). The setter `0x00B887E0` drops a matrix whose channel
  count is not that of the voice (`0x00B88828`), so only a four-channel voice
  takes it.

INFERRED. Pair 4/5 is a transition layer that sounds for one mark interval after
a switch. A switch taken at the last mark of song 5 loses it after about one
buffer, because the loop restarts on a mark. State 2 is an ending.

STATIC. [SetMusic modes 5 and 6](music-modes-and-weather-ambience.md#mix-states)
request states 0 and 1. No sender of state 2 was found.

## File check

OBSERVED. The census reads each file's header, first sound entry, reference list,
tracks, rule record offset and stream headers.

| Check | Result |
|---|---|
| Sound count | 1 in all files |
| Revision | 3 in 76958 files, 2 in 736 files |
| Block D offset | nonzero in all revision 3 files, zero in 733 of 736 revision 2 files |
| Rule record index | 0 in all files |
| Entry bytes `+0x0E` and `+0x0F` | 0 in all files |
| Track indexes | below the track count in all 83198 references |
| Stream indexes | below the stream count in all references, with bits `0x4000` and `0x8000` clear |

| Kind | Files | Reference counts |
|---:|---:|---|
| 1 | 11979 | 1 to 5, and 7 |
| 2 | 22668 | 1 to 10 |
| 4 | 13 | 2 and 3 |
| 5 | 4 | 2 |
| 6 | 1 | 4 |
| 11 | 1 | 1 |
| 16 | 43028 | 0 |

Both revisions agree with the reader rules above. No installed entry has kind 3,
7, 8, 9 or 10.

## Limits

- The meanings of entry flag bits 0 to 6 and 9 are not established.
  Only bits 0, 3, 10 and 11 occur in the files.
- Readers of table C fields outside the create routine and the 3D layout call are
  not traced.
- The use of streamless containers is not established.
- The search for a sender of mix state 2 covers rel32 calls and stored pointers.
  A call target computed at run time would escape it.
- What the two mixes and the transition pair of song 5 contain musically is not
  established.
- Classes for stream file banks are outside this page.
