# Sound stream codecs

This page records how the retail 1.23b client turns one stream of an SSCF
container into audio: the dispatch on the codec id, the preparation of Vorbis
headers, the loop units, the ADPCM path and the streaming buffers. The
container and the stream header fields are described in
`xivl-tools:docs/formats/sscf.md`.

The reviewed `ffxivgame.exe` is 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VAs. Instructions were read with Capstone, and
class names come from the RTTI locator in front of each vtable. The file checks
read an installed copy of the same build. All results are static. The client
was not run.

| Label | Meaning |
| --- | --- |
| STATIC | Read from instructions or data of the executable |
| OBSERVED | Measured on installed files |
| INFERRED | Interpretation that the evidence supports but does not prove |

## Result

| Statement | Status |
| --- | --- |
| Codec 1 is 16-bit PCM and codec 12 is ADPCM with its own format record. Both reach XAudio2 without a decoder in the game code | STATIC |
| Codec 6 is Ogg Vorbis. A linked decoder turns it into 16-bit PCM before submission | STATIC |
| The two bytes read as `0x2002` are a head type 2 and a head size `0x20` | STATIC |
| Type 2 obscures only the Vorbis header block, with a single-byte XOR. The codec data is not changed | STATIC, OBSERVED on 156 streams |
| Loop points are byte offsets for codec 6 and sample frames for codecs 1 and 12 | STATIC, OBSERVED |
| The executable holds no `LoopStart` or `LoopEnd` text, and the playback loop uses the stream header | STATIC. That the comments have no effect is INFERRED |
| The bank class selects whole or streamed playback, not the codec | STATIC |
| Normal requests of the game sound module load the whole resource | INFERRED, see [Whole or streamed](#whole-or-streamed) |

## Codec dispatch

`Sd::Driver::XA2::VoiceXA2` (vtable `0x010B425C`) has three setup methods, one
for each kind of bank. Each compares the codec word at stream header `+0x0C`.

| Method | Bank | Codec 1 | Codec 6 | Codec 12 | Other ids |
| --- | --- | --- | --- | --- | --- |
| Slot 6 `0x00B8B930` | Resource in memory | One XAudio2 buffer, `0x00B88190` | `OggVorbisDataTransfer`, vtable `0x010B437C` | One XAudio2 buffer, `0x00B88190` | -1, 5 and 13 are refused at `0x00B8B97E..0x00B8B9AF` |
| Slot 7 `0x00B8BA40` | `StreamBank` | Voice released, `0x00B8BD50` | `OggVorbisStreamDataTransfer`, vtable `0x010B45A4`, or the in-memory class | `StreamDataTransferADPCM`, vtable `0x010B44E4` | 15 selects `XWMAStreamDataTransfer`, vtable `0x010B443C`. The rest fail |
| Slot 9 `0x00B8BD80` | `StreamBankEx` | Voice released, `0x00B8BED9` | `OggVorbisStreamDataTransferEx`, vtable `0x010B47E4` | `AdpcmStreamDataTransferEx`, vtable `0x010B46B4` | Voice released |

The compares for codecs 6 and 12 are at `0x00B8BB42` and `0x00B8BCC6` in slot 7
and at `0x00B8BDF5` and `0x00B8BE77` in slot 9. In slot 7, codec 6 takes the
in-memory class when the bytes resident after the data start already cover the
data length (`0x00B8BB8E..0x00B8BBA4`).

The format builder `0x00B88310` is a second filter. Voice creation fails when it
returns false (`0x00B8B216..0x00B8B21D`).

- Ids 0, 1, 6 and 13 produce a 16-bit PCM format from the channel count and
  rate of the stream header (`0x00B8838C..0x00B883C9`).
- Id 12 copies the format record from the extra data. The record must fit in
  `0x32` bytes and its u16 at `+0x14` must be 7
  (`0x00B8832F..0x00B8835E`).
- Id 15 copies 40 bytes that follow the stream header
  (`0x00B88367..0x00B8837D`).
- Every other id returns false.

OBSERVED: the installed containers use only ids 1, 6 and 12. The branches for
other ids have no installed input.

## Codec 6 head

When bit 0 of the stream header byte at `+0x1C` is set (`0x00B7A170`), one auxiliary chunk precedes
the codec head. `0x00B7A170` then adds the chunk length to the usual head
offset `0x20`. The client reads these fields of the head:

| Offset | Width | Use | Reader |
| --- | ---: | --- | --- |
| `+0x00` | 1 | Head type | `0x00B8BB60`, `0x00B8C801` |
| `+0x01` | 1 | Head size, the offset of the seek table | `0x00B8BB65` |
| `+0x02` | 1 | XOR key for type 2 | `0x00B8BB80` |
| `+0x08` | 4 | Value that arms the loop splice, see [Loop points](#loop-points) | `0x00B8C9CE`, `0x00B8D324` |
| `+0x0C` | 4 | f32 seconds per seek entry | `0x00B89FA5..0x00B8A006` |
| `+0x10` | 4 | Seek table length in bytes | `0x00B8BB69` |
| `+0x14` | 4 | Vorbis header block length | `0x00B8BB78` |
| `+0x18` | 4 | Seek entry index of the loop start | `0x00B8A1C7..0x00B8A25F` |

The Vorbis header block starts at head size plus seek table length.

For type 0 the decoder receives the codec data directly, which begins with the
Vorbis header pages, and seeking is refused (`0x00B89FAE`, `0x00B8A1D9`). For type 1
and above the client first feeds the header block and then the codec data
(`0x00B8C80B..0x00B8C845`, `0x00B8DA67..0x00B8DAAF`).

### Type 2 transform

The client tests the first four bytes of the header block for `OggS`. When they
differ, it XORs every byte of the block in place with the key byte at head
`+0x02`. The range is exactly the length at head `+0x14`. There is no key table,
and the key does not change with position. The test keeps a resident block from
being transformed twice. The same code appears once for each bank kind:

- resource in memory: `0x00B8A6EB..0x00B8A71C`
- `StreamBank`: `0x00B8BB60..0x00B8BB8C`
- `StreamBankEx`: `0x00B79AE0..0x00B79B11`

The codec data has no transform. The decoder input callback `0x00B8DB90` only
copies bytes (`0x00B8DBBF..0x00B8DBCC`). `0x00B8DC00` opens the decoder through
`0x00B83300` and takes PCM from `0x00B83070`. The decoder itself is third-party
code and is not described here.

### File check

OBSERVED on every installed codec 6 stream:

- All 156 type 2 streams have head size `0x20`. Head size, table length and
  header block length account for the rest of the extra data.
- After the XOR, all 156 header blocks parse as three Ogg pages with valid page
  CRCs. Their packets carry the Vorbis markers 1, 3 and 5.
- The unmodified codec data of all 156 starts with an `OggS` page of sequence 3
  with a valid CRC. All 461 further pages sampled, at most three in a stream,
  also have valid CRCs.
- Nine of the 156 blocks already start with `OggS` and carry key 0.
- All 599 type 0 streams start their codec data with a page that holds the
  Vorbis identification packet and has a valid CRC.
- The seek step is 0.1 seconds in all 156 type 2 streams. All
  72,527 seek entries are byte offsets of `OggS` pages in the codec data.
- In the 79 looping type 2 streams the entry selected by head `+0x18` is at or
  before the loop start, and the next entry is not before it.

## Loop points

| Codec | Unit | Conversion in the client |
| ---: | --- | --- |
| 1 | Sample frames, inclusive end | Loop length is end minus start plus 1, `0x00B88248..0x00B8824D` |
| 6 | Byte offsets in the codec data | Passed unscaled to transfer slot 11 `0x00B8E2E0`, from `0x00B8A780..0x00B8A7A4` and `0x00B8BCAC..0x00B8BCC2` |
| 12 | Sample frames, exclusive end | Both ends are rounded down to a multiple of samples per block, `0x00B8B22E..0x00B8B25C`. Loop length is end minus start, `0x00B88229..0x00B8823E` |

For an in-memory codec 1 or 12 stream the loop is an XAudio2 buffer loop. It is
set only when the loop end is nonzero, and its count is 255, the XAudio2 value for
an endless loop (`0x00B881AA..0x00B881E0`).

A streamed codec 12 loop is converted to bytes: the frame value is divided by
samples per block and multiplied by the block alignment. `StreamBankEx` does
this for both ends (`0x00B79B68..0x00B79B9B`). `StreamSound`, which plays a
`StreamBank`, does it for the start and uses the end of the codec data as the
loop end (`0x00B75EEC..0x00B75F2C`).

For codec 6 the client splices the loop itself. When the read position reaches
the loop end it moves to the loop start and arms the splice with head `+0x08`
(`0x00B8D31B..0x00B8D32B`). While the splice is armed the input callback
reports an empty read (`0x00B8DB94..0x00B8DBA7`). The adapter then clears the
flags (`0x00B8DCF1`), the decoder state is reset through `0x00B7FDF0`
(`0x00B8DCF5`), and at most 64 frames are cross-faded linearly
(`0x00B8DD6D..0x00B8DE68`, `0x00B8DED7..0x00B8DFC5`). `0x00B8DC00` tests the
armed value only for being above zero (`0x00B8DCE4`, `0x00B8DD5C`).

OBSERVED: 558 installed codec 6 streams have a loop end above the loop start.
In all of them the start is the first byte of an Ogg page and the end equals the
data length. Two more streams have a nonzero loop end. In
`data/07/FE/00/32.DAT` the loop start is `0xFFFFEF3D`. Slot 11 compares signed
values (`0x00B8E2E8..0x00B8E2EA`), so it accepts that start. In
`data/07/FE/00/52.DAT` both fields are `0xFFFFEF25`, and slot 11 stores no loop.
How the first file plays was not traced.

OBSERVED: of the 544 looping codec 12 streams, 539 have a loop end equal to their
total frame count, computed as blocks times 128.

OBSERVED: in 552 of the 558 streams head `+0x08` equals the `LoopStart` comment
minus the granule position of the page at the loop start. The other six are
`data/07/FE/00/24.DAT`, `42.DAT`, `43.DAT` and `44.DAT` and
`data/27/95/00/15.DAT` and `16.DAT`. In all 558 the granule position of the last
page is the `LoopEnd` comment plus 1. INFERRED: the field counts the
sample frames from the end of the loop page to the loop start frame.

### Loop comments

STATIC: the executable holds no ASCII `LoopStart` or `LoopEnd` in any letter
case and no UTF-16 text that begins with `LoopS`. The loop points above come
from the stream header. That the `LoopStart` and `LoopEnd` Vorbis comments have
no effect in the client is INFERRED. A comparison built without those literals
was not excluded. The comment values of two songs are in
[music ID resources](music-id-resources.md).

OBSERVED: 80 of the 156 type 2 header blocks hold both comments and 76 hold
neither.

## ADPCM

The game code does not decode codec 12. It passes the format record of the
stream to XAudio2 and submits raw blocks.

- In memory, the whole codec data becomes one buffer. Its size is trimmed to
  the block alignment (`0x00B8B262..0x00B8B27B`).
- For `StreamBank`, `0x00B8CE20` returns positions in the bank memory, or a raw
  copy when its flag at `+0x19` is set (`0x00B8CEA4..0x00B8CED3`).
  `0x00B8B8B7..0x00B8B8C7` submits them.
- For `StreamBankEx`, `0x00B8D470` copies raw bytes from the ring into one of
  three rotating slots, and `0x00B8B700..0x00B8B703` submits the slot.

OBSERVED: the looping codec 12 streams use format tag 2, 70 bytes in each block
per channel, 128 samples in each block and 7 coefficient pairs.

## Streaming reads

`StreamReadThread` (vtable `0x010B2E9C`) serves all streamed banks. The
`SoundDriver` constructor starts it through `0x00B7B3A0` at `0x00E3929B`, under
the name `CDevSd StreamHandler` and unless byte `+0x174` of its configuration is set
(`0x00E3925B`). Its loop is `0x00B7ACF0`, and its pool holds 20 requests
(`0x00B7B411..0x00B7B418`). A request is either a read, queued by `0x00B7B490`,
or a callback, queued by `0x00B7B610`. A partial read advances its destination
and offset and stays pending (`0x00B7ADF7..0x00B7AE72`).

### StreamBank

The bank (vtable `0x010B2924`) uses a buffer that its creator supplies. It reads
`0x1000` bytes first (`0x00B789C0`). `0x00B78E50` then reserves room for the
container head and a codec-dependent working area, and uses the rest as the
ring (`0x00B78F59..0x00B7902C`). The ring size is rounded down to 16 bytes times
the part count, and for codec 12 also to twice 32 blocks. At most two
further reads fill the ring, and the bank becomes ready when they have completed
(`0x00B790ED`, `0x00B7917A`, `0x00B791AE`).

`StreamSound` (vtable `0x010B1F1C`) splits the ring into equal parts
(`0x00B75FB3..0x00B75FD5`). Its update `0x00B75910` computes the part index of
the playback position and queues one read when that index changes
(`0x00B75A12..0x00B75A92`). A read is one part or the bytes left to the end.
When a looping stream reaches the end, the file position returns to the loop
start and another read fills the rest of the part
(`0x00B75B2E..0x00B75BBD`).

The Vorbis transfer can meet a packet split at the end of the ring. It then
joins the ring tail and head in a temporary block and feeds that
(`0x00B8D208..0x00B8D2A1`).

### StreamBankEx

The bank (vtable `0x010B2A3C`) runs a state machine in `0x00B796E0`, called from
the read thread. It queues itself again while its active flag is set
(`0x00B79D7B..0x00B79D8F`).

1. It accepts only a container whose u16 values at `+0x30`, `+0x32` and `+0x34`
   are all 1 (`0x00B798AC..0x00B798BF`).
2. It sets up only codecs 6 and 12 (`0x00B79AC0`, `0x00B79B3F`).
3. The transfer unit is 2048 bytes times the channel count. A scratch area of three
   units plus a small margin is taken from the buffer (`0x00B79B20`,
   `0x00B79B62`), and the rest is the ring. The ring size is a multiple of
   `0x400` for codec 6 (`0x00B79ACC`, `0x00B79BD4..0x00B79BEA`).
4. It reads whenever the ring has free space. The size is the smallest of the
   free bytes, the bytes to the ring end and the bytes to the loop or data end
   (`0x00B79C5E..0x00B79D6B`).
5. At a loop end it records an end mark, rounds the write position up to the
   alignment and continues at the loop start. The reader skips the same gap
   (`0x00B795E0`). Without a loop it stops reading.

`StreamSoundEx` starts when the bank is ready and the ring is full, or when all
data has been read (`0x00B76709..0x00B76737`). The last buffer of a stream
without a loop carries the XAudio2 end-of-stream flag `0x40`
(`0x00B8B6B7..0x00B8B6C4`).

## Whole or streamed

STATIC: `Component::Sound` has two cache classes, and
`RaptureSoundModule` (vtable `0x00F90F9C`) builds one in each request method.

| Request | Cache class | Bank |
| --- | --- | --- |
| Slot 4 `0x00441DC0` | `SoundCacheSound`, vtable `0x00F67124` | The load callback `0x00443390` passes the complete resource to `0x00B8EEF0`. `0x00B5EB70` builds an `ActualBank` (`0x00B77E10`), whose sounds take the in-memory setup of the voice |
| Slot 5 `0x00441F00` | `SoundCacheStream`, vtable `0x00F671A4` | The load callback `0x00443660` creates a `StreamBank` through `0x00B91D90` with a buffer of `0x10000` bytes in two parts (`0x004436F2..0x00443700`) |

The `SoundCacheStream` reader `0x004434F0` serves reads from a window of
`0x40000` bytes and requests the next window from the resource module when a
read falls outside it (`0x0044358C..0x004435AC`).

The choice for a song is byte `+0x24` of the sound module (`0x004B76B1`). Its
constructor receives zero, which selects slot 4, and no search for a later
store was made ([request path](music-song-table.md#request-path)). That songs
and effects, codec 6 included, are normally loaded whole is therefore INFERRED.
Neither codec nor length takes part in the choice.

NOT FOUND: no direct call and no stored pointer leads to the two routines that
create a `StreamBankEx` from outside the driver. They are `0x00B8F190` and
`0x00B5F1C0`. The scan covers rel32 calls and jumps in the code and dwords at any
offset of the file. It does not prove that the class is unused.

## Limits

- The purpose of head `+0x08` is INFERRED from file values only. The head dword at
  `+0x04` and the byte at `+0x03` have no reader in the traced code.
- The behavior of `StreamBankEx` when a loop is shorter than its ring was not
  traced.
- Whether a request in slot 5 occurs in play is not established.
- The setup branches for ids 13 and 15 were followed only to the voice setup.
- No audible result, timing or XAudio2 return value was observed.
