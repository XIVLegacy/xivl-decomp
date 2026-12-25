# SyncWriter class remainder and stream writer slots

This page records the Work sync writer classes and slot bodies that the
existing writer pages leave open: the Integer24 and Integer32 callbacks, the
Actor, ActorArray, endian-adjusting array and ArrayPartial writers, the
shared-work wrapper, the save and temporary access classes and
`MultiThreadContainer`. It also closes three questions those pages list: what
sets writer byte `+0x0E`, which writer receives a target interval, and whether
a changed value decides the `_onUpdateWork` call.

[SyncWriter property handlers](sync-writer.md) owns registration, the common
scalar vtable and `SharedSyncAccess`.
[Actor work property stream](work-property-stream.md) owns the record grammar
and the scalar slot-6 table.
[Apply order and readiness](actor-work-apply-order.md) owns the work state,
the updater queue, the readiness table and the paged array rule.
[Named acquisition registrations](../script/job-action-acquisition.md#named-acquisition-registrations)
owns the one-bit ArrayPartial case of `charaWork.commandAcquired`. Facts those
pages state are linked here and not repeated.

## Identity and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, build `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Tools | LLVM objdump 21.0.0 (`-d -M intel`) for instructions. Python over the file-backed PE sections for vtable cells, constants, type descriptor names and reference searches |

All addresses are VAs. Class names come from the RTTI rows of
`config/ffxivgame.rtti.json`, whose `rva` plus the image base is the vtable VA
used here. STATIC is read from instructions or data. INFERRED is a conclusion
drawn from STATIC reads. UNPROVED is a candidate without a closing read. This
was static analysis, without client execution.

"Reference search" below means a Python scan of `.text` for the four
little-endian bytes of an address, and of every `E8` and `E9` operand for a
relative target. It finds literal references only.

## Verdict

| Claim | Tier | Locator |
|---|---|---|
| Inside the writer code `0x00D2F8B0..0x00D31480`, writer byte `+0x0E` is stored only by the twelve writer constructors, as "dword `0x0134B368` is above zero" | STATIC | `0x00D2FB54..0x00D2FB6F` and the eleven sibling constructors |
| Every literal store to `0x0134B368` stores -1, and the dword has no file backing | STATIC | 37 store sites, reference search |
| So byte `+0x0E` is 0 in every writer and no writer reverses bytes | INFERRED | Depends on no computed-pointer store to `0x0134B368` and no store to `+0x0E` outside the writer code |
| Integer24 slot 6 reads 3 bytes whatever the width, slot 7 commits 3 bytes | STATIC | `0x00D2F970`, `0x00D2F990` |
| Integer32 slot 7 commits 4 bytes through handler slot 1 | STATIC | `0x00D2FA00` |
| Array element type selects the writer: Actor, Integer16, Integer32, Float, else plain | STATIC | `0x00D22193..0x00D222D2`, `0x00D2247D..0x00D225C6` |
| The endian-adjusting arrays share slot 6 and slot 7 with SyncWriterArray. Their only own code is a swap inside the readiness slot | STATIC | vtables `0x0111037C`, `0x011103A0`, `0x011103C4` |
| ActorArray slot 6 is the Array apply plus a clear of byte `+0x38`. Elements reach child Actor writers at the readiness test | STATIC | `0x00D30990`, `0x00D307D0` |
| Actor slot 6 queues one `{id, ready}` pair per apply. Slot 7 writes every queued id in order | STATIC | `0x00D303C0`, `0x00D30160` |
| Predicate `0x00CD80F0` is true for an id whose bits 20..23 are `0xF` and whose value masked with `0xF0F00000` equals the dword at `+0x0C` of the entry found for those bits | STATIC | `0x00D035D0`, `0x00D03540`, byte `0x0130D426` |
| ArrayPartial has no slot-6 body. Its apply is slot 1 and its inner apply runs only from slot 2 | STATIC | vtable `0x01110310` |
| Slot 2 goes to the first writer of an updater only, and only for a target with an interval | STATIC | `0x00762D60..0x00762D9D` |
| The shared-work wrapper slot 2 is a no-op, so a wrapped writer never sees an interval | STATIC | vtable `0x0110EDFC` cell 2 |
| ArrayPartial commits its whole declared array, zero outside the received window | INFERRED | `0x00D30B4A..0x00D30BED`, `0x00D302A0` |
| An ArrayPartial property under a target without an interval never becomes ready | INFERRED | `0x00D30A70`, `0x00D2FDC0`, `0x00D2FD90` |
| `SharedSaveAccess` and `SharedTempAccess` differ from `SharedSyncAccess` only in the three backing slots they call | STATIC | vtables `0x0110ED48`, `0x0110ED84`, `0x0110EDC0` |
| The access index word selects the store: `0xFFFE` local, member index through the backing object | STATIC | `0x00CFE989..0x00CFEB5A` |
| The `_onUpdateWork` call does not depend on whether a commit changed storage | STATIC | `0x00774041..0x0077405B` |
| `MultiThreadContainer` is built by one routine that has no literal reference | STATIC | `0x00CCC370`, reference search |
| So `MultiThreadContainer` is not on the `0x0137` or group sync paths | INFERRED | Depends on no computed call of `0x00CCC370` |

## Writer interface and vtables

STATIC. `SyncWriterInterface` (vtable `0x0110EC7C`) has five cells. Cell 0 is
the destructor `0x00D30CB0` and cells 1 to 4 are the pure-call stub
`0x009D364D`. `SyncWriterBase` (vtable `0x011101A8`) has eight, with cells 6
and 7 the pure-call stub. The call sites read for this page are:

| Cell | Caller | Role |
|---:|---|---|
| 1 | Parser, `0x00775652` | Apply `(value, width, context interface)` |
| 2 | `0x00762D9D` | Interval `(first, last, context interface)` |
| 3 | `0x00773FCE` | Readiness |
| 4 | `0x00B241C0` from `0x00774043` | Commit |
| 5 | Registration `0x00CFD68D` | Called once after the handler and context are stored |
| 6 | Cell 1 body `0x00D30C70` | Typed apply |
| 7 | Cell 4 body `0x00D30C90` | Typed commit |

Cells read with Python from the file. Shared bodies: `0x00D30C70` (count, then
jump to cell 6), `0x00D30C80` (counter nonzero), `0x00D30C90` (when the
counter is nonzero: cell 7, then count down), `0x00A72A20` (`ret 0xC`),
`0x006CE2E0` (`ret`). The counter is the word at writer `+0x0C`.

| Class | Vtable | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|---|
| Integer24 | `0x01110238` | `0x00D30CB0` | `0x00D30C70` | `0x00A72A20` | `0x00D30C80` | `0x00D30C90` | `0x006CE2E0` | `0x00D2F970` | `0x00D2F990` |
| Integer32 | `0x0111025C` | `0x00D30CB0` | `0x00D30C70` | `0x00A72A20` | `0x00D30C80` | `0x00D30C90` | `0x006CE2E0` | `0x00D2F9B0` | `0x00D2FA00` |
| Array | `0x011102C8` | `0x00D30E10` | `0x00D30C70` | `0x00A72A20` | `0x00D2FD90` | `0x00D30C90` | `0x006CE2E0` | `0x00D30640` | `0x00D302A0` |
| ActorArray | `0x011102EC` | `0x00D30EB0` | `0x00D30C70` | `0x00A72A20` | `0x00D307D0` | `0x00D30C90` | `0x006CE2E0` | `0x00D30990` | `0x00D30320` |
| ArrayPartial | `0x01110310` | `0x00D30ED0` | `0x00D30A70` | `0x00D30AF0` | `0x00D2FDC0` | `0x00D2FDD0` | `0x00D2FDE0` | `0x00A72A20` | `0x006CE2E0` |
| Actor | `0x01110334` | `0x00D30E90` | `0x00D30C70` | `0x00A72A20` | `0x00D2FE00` | `0x00D30C90` | `0x006CE2E0` | `0x00D303C0` | `0x00D30160` |
| `ArrayEndianAdjust<short>` | `0x0111037C` | `0x00D312A0` | `0x00D30C70` | `0x00A72A20` | `0x00D31210` | `0x00D30C90` | `0x006CE2E0` | `0x00D30640` | `0x00D302A0` |
| `ArrayEndianAdjust<int>` | `0x011103A0` | `0x00D31380` | `0x00D30C70` | `0x00A72A20` | `0x00D312D0` | `0x00D30C90` | `0x006CE2E0` | `0x00D30640` | `0x00D302A0` |
| `ArrayEndianAdjust<float>` | `0x011103C4` | `0x00D31460` | `0x00D30C70` | `0x00A72A20` | `0x00D313B0` | `0x00D30C90` | `0x006CE2E0` | `0x00D30640` | `0x00D302A0` |
| WithSharedWorkType | `0x0110EDFC` | `0x00CFECC0` | `0x00CFECE0` | `0x00A72A20` | `0x00CFECF0` | `0x00CFED00` | none | none | none |

## Writer byte +0x0E

STATIC. Twelve constructors each clear byte `+0x0E`, read the dword at
`0x0134B368`, store -1 into it when it is 0 and then set the byte to "dword
above zero, signed". The sites are `0x00D2FB40` (base), `0x00D2FB80` (Boolean),
`0x00D2FBD0` (Integer8), `0x00D2FC10` (Integer16), `0x00D2FC50` (Integer24),
`0x00D2FC90` (Integer32), `0x00D2FCD0` (Float), `0x00D2FD50`
(IndividualIndex), `0x00D30110` (Actor), `0x00D304D0` (String), `0x00D305A0`
(Array) and `0x00D309C0` (ArrayPartial). No other instruction in
`0x00D2F8B0..0x00D31480` stores to `+0x0E` of an object. A store from code
outside that range was not searched for.
[Work tag handling](../script/work-tag-handling.md) and
[confirm work publication](confirm-work-publication.md#selected-raise-completion-and-scalar-mode)
record two of them.

STATIC. The reference search finds 74 literal references to `0x0134B368`.
They pair up as 37 reads, each followed by a store of -1 to the same dword
(`C7 05 .. FF FF FF FF`, or a register store after `OR reg,-1`). The stream
hash reader `0x006BF0B0` is one of the pairs. No literal reference stores any
other value, and none takes the address as an immediate. `0x0134B368` is past the raw end of `.data` (raw size
`0x000BF000` from VA `0x01265000`), so the loader zero-fills it.

INFERRED. The dword is 0 until the first reader stores -1, and -1 afterwards.
Neither is above zero, so byte `+0x0E` is 0 in every writer built on this
executable. Every "swap when `+0x0E` is nonzero" arm on this page and in the
[scalar table](work-property-stream.md#writer-apply-and-width) is therefore
not taken, and multibyte values are stored in wire order, which is little
endian on this target. A store through a computed pointer is not excluded by
the search, and neither is a store to byte `+0x0E` from outside the writer
code.

## Integer24 and Integer32

STATIC. The Integer24 writer is 0x14 bytes, allocated and constructed in
`Integer24Information` cell 8 (`0x00D2C0D0`, calls at `0x00D2C187` and
`0x00D2C19E`). The constructor does not initialize `+0x10..+0x12`.

- Cell 6 `0x00D2F970` copies value bytes 0, 1 and 2 to writer `+0x10`, `+0x11`
  and `+0x12`. It reads neither the width argument nor byte `+0x0E`.
- Cell 7 `0x00D2F990` calls handler cell 1 with the context dword `+0x08`, the
  address of `+0x10` and length 3.

STATIC. The Integer32 cell 7 `0x00D2FA00` makes the same call with length 4.
Its cell 6 is in the
[scalar table](work-property-stream.md#writer-apply-and-width). Handler cell 1
is `0x00CFD580`, which passes `(container +0x10, context, pointer, length, 0,
0)` to access cell 3 ([access classes](#access-classes)).

## Array writer selection

STATIC. `ArrayInformation` cell 8 (`0x00D22030`, vtable `0x0110F804`) builds
the writer when the descriptor pool byte `+0x2C` equals the sync selector byte
at `0x0130D423`, which is 2. It computes the array size in bytes as the
descriptor bit count divided by 8, rounded up (`0x00D2217B..0x00D22191`,
`0x00D22465..0x00D2247B`). It then tests the element descriptor with the
runtime cast `0x009DA6CC` from `InitializeInformation` (type descriptor
`0x0130D608`):

| Element descriptor type | Type descriptor | Constructor | Writer | Size |
|---|---|---|---|---:|
| `ActorInformation` | `0x0130D9EC` | `0x00D30770` | ActorArray | 0x3C |
| `Integer16Information` | `0x0130D9A8` | `0x00D30710` | `ArrayEndianAdjust<short>` | 0x24 |
| `Integer32Information` | `0x0130D960` | `0x00D30730` | `ArrayEndianAdjust<int>` | 0x24 |
| `FloatInformation` | `0x0130D920` | `0x00D30750` | `ArrayEndianAdjust<float>` | 0x24 |
| any other | none | `0x00D305A0` | Array | 0x24 |

The same chain appears twice. The first (`0x00D221A1..0x00D222D2`) registers
the writer directly. The second (`0x00D2248B..0x00D225C6`) wraps the result in
an ArrayPartial through `0x00D309C0` at `0x00D22621`. The linked acquisition
page records which declaration form reaches the second chain.

All five share the Array layout: declared byte size at `+0x10`, byte vector at
`+0x14` with begin `+0x18`, end `+0x1C` and capacity `+0x20`. They share the
apply `0x00D30640` and the commit `0x00D302A0`, which
[paged arrays](actor-work-apply-order.md#paged-arrays) describes.

## Endian-adjusting arrays

STATIC. The three template instances add no apply or commit code. Their own
cell 3 first makes the Array readiness test (counter nonzero and buffered
bytes at least the declared size). When that passes and byte `+0x0E` is
nonzero, it reverses the bytes of each element in the buffer in place and then
returns 1:

| Instance | Cell 3 | Element | Elements |
|---|---|---:|---|
| `short` | `0x00D31210` | 2 bytes | declared size / 2 (`0x00D3123D`) |
| `int` | `0x00D312D0` | 4 bytes | declared size / 4 (`0x00D31301`) |
| `float` | `0x00D313B0` | 4 bytes, moved through the x87 stack (`0x00D3142C..0x00D31430`) | declared size / 4 (`0x00D313E1`) |

The swap is inside the readiness test, with no flag that records it was done.
A second passing readiness call on the same buffer would reverse the elements
again. INFERRED: with byte `+0x0E` at 0 the swap arm is dead and these writers
behave as SyncWriterArray, so an `integer16`, `integer32` or `float` array
arrives as packed little-endian elements with no per-element framing.

## Actor writer

STATIC. `ActorInformation` cell 8 (`0x00D2CA40`, vtable `0x0110FF0C`)
allocates 0x28 bytes and calls the constructor `0x00D30110` with the object
that `0x00CF3CE0` returns (`0x00D2CAF9..0x00D2CB1A`). Layout:

| Offset | Content |
|---|---|
| `+0x10` | Constructor argument, called E here. Receiver of the id helpers below |
| `+0x14` | Queue of 8-byte entries, two per block (`0x00D31060`): dword id, then a ready byte at `+4` |

Apply, cell 6 `0x00D303C0`:

1. Copies `width` bytes of the value into a zeroed 4-byte local
   (`0x00D303E8..0x00D303FE`). The width is not compared with 4.
2. Reverses the four bytes when byte `+0x0E` is nonzero
   (`0x00D30406..0x00D3042B`).
3. Calls the predicate `0x00CD80F0` on E with a pointer to the id. When it is true it calls
   `0x00CD80D0` and then the resolver `0x00CD81D0`. A resolved instance with
   byte `+0x7D` nonzero sets the entry ready byte (`0x00D30467..0x00D30493`).
4. Appends `{id, ready}` to the queue (`0x00D3049D..0x00D304A0`).

So each apply adds an entry. A property applied twice before a commit holds
two ids.

Readiness, cell 3 `0x00D2FE00`, is in the
[readiness table](actor-work-apply-order.md#writer-readiness). Two details
are added here. An id that fails the predicate counts as ready without a
lookup (`0x00D2FE9D..0x00D2FEA4`). When `0x00CD81D0` returns 0 for an id, the
body calls `0x00CD80E0`. A nonzero return leaves the entry not ready. A zero
return leads to `0x00CDDE20` with a second argument 0, and its result is
tested like a resolved instance: nonzero with byte `+0x7D` nonzero sets the
ready byte (`0x00D2FF0D..0x00D2FF4A`). The first entry left not ready ends the
scan with 0.

Commit, cell 7 `0x00D30160`, runs once per queued entry, in order:

1. Reads the 4 bytes now in storage through handler cell 3 (`0x00CFD5E0`,
   which is access cell 2) at `0x00D301C3..0x00D301DC`.
2. When the predicate is true for that old id, calls `0x00CDB0E0` on E with it
   (`0x00D301F8..0x00D30209`).
3. Writes the queued id, 4 bytes, through handler cell 1
   (`0x00D3023D..0x00D30257`).

It then empties the queue through `0x00D30CD0`. The commit counter drops by
one per commit whatever the queue held.

### The id predicate

STATIC. `0x00CD80F0` jumps to `0x00D035D0` on the object at E `+0x1C4`. That
body takes `kind = (id >> 20) & 0xF` (`0x00D03340`), looks `kind` up in a
container at the object `+0x04` and requires `id & 0xF0F00000` to equal the
dword at the found entry `+0x0C` (`0x00D03540..0x00D035B9`). It then requires
`kind` to equal the byte at `0x0130D426`, which is `0x0F`.

`0x00CD80D0` (`0x00D037A0`) and `0x00CDB0E0` (through `0x00D03700`) add 1 to
and subtract 1 from a per-id count at entry `+0x0C` in a second container at
the same object `+0x2C`. Both depend on the object byte `+0x54`. While it is
0, `0x00D03700` returns 0 at once, and `0x00D037A0` skips the add for an id
that passes the predicate tests (`0x00D037A6..0x00D037D3`). The Actor apply
calls `0x00CD80D0` only for such an id, so on this path the count moves only
while byte `+0x54` is nonzero. INFERRED: with that byte nonzero, step 3 of
apply and step 2 of commit are a retain of the new id and a release of the
replaced one. What fills the container at `+0x04`, and the meaning of byte
`+0x54`, were not read.

The empty id is the dword at `0x0130C778`, `0xE0000000`. The resolver returns 0
for it without a lookup (`0x00CD81D6..0x00CD81E5`).

## ActorArray

STATIC. The constructor `0x00D30770` runs the Array constructor and adds E at
`+0x24`, a vector of child writer pointers at `+0x28` (begin `+0x2C`, end
`+0x30`) and the byte `+0x38`.

- Apply, cell 6 `0x00D30990`, calls the Array apply `0x00D30640` with its
  three arguments and then clears byte `+0x38`. The wire form is the Array
  form: the declared number of bytes, paged from 94 bytes up.
- Readiness, cell 3 `0x00D307D0`, first makes the Array test. Then:
  1. With an empty child vector it builds `declared size / 4` Actor writers
     (0x28 bytes each, `0x00D30110` with E). Child `i` gets the parent handler
     and the parent context plus `4 * i` (`0x00D30890..0x00D308A0`).
  2. With byte `+0x38` clear it calls cell 1 of child `i` with the buffer
     address plus `4 * i`, width 4 and a third argument 0, for every element,
     and sets byte `+0x38` (`0x00D308B1..0x00D3092D`).
  3. It calls cell 3 of every child and returns the conjunction. It does not
     stop at the first child that is not ready (`0x00D30950..0x00D30983`).
- Commit, cell 7 `0x00D30320`, calls cell 4 of every child, clears byte
  `+0x38` and empties the buffer.

So each element is a 4-byte id that takes the Actor path above, and the
element test that the readiness table lists as not read is the Actor test per
element. Each child commits its own 4 bytes at its own offset.

## ArrayPartial

STATIC. The object is 0x28 bytes: inner writer `+0x10`, accumulation vector
`+0x14` (begin `+0x18`, end `+0x1C`, capacity `+0x20`) and the element width in
bits as a byte at `+0x24`. The constructor `0x00D309C0` reserves the array
byte size in the vector. Its cells differ from every other writer:

| Cell | Body | Effect |
|---:|---|---|
| 1 | `0x00D30A70` | Accumulate. Does not touch counter `+0x0C` |
| 2 | `0x00D30AF0` | Place the accumulated bytes and apply them to the inner writer |
| 3 | `0x00D2FDC0` | Jump to inner cell 3 |
| 4 | `0x00D2FDD0` | Jump to inner cell 4 |
| 5 | `0x00D2FDE0` | Copy handler `+0x04` and context `+0x08` to the inner writer, then jump to inner cell 5 |
| 6 | `0x00A72A20` | `ret 0xC` |
| 7 | `0x006CE2E0` | `ret` |

Cell 1 and the one-bit arm of cell 2 are in the linked acquisition page. The
rest of cell 2:

- The byte offset is `first >> 3` when byte `+0x24` is 1. For any other
  width it is `(width >> 3) * first` (`0x00D30B19..0x00D30B35`). The second
  argument is not read.
- A new local vector is sized to the accumulation capacity, plus 1 when that
  capacity is at least the dword 94 at `0x0110E1A4`, with fill 0
  (`0x00D30B4A..0x00D30B6D`, resize `0x00CCB170`).
- The accumulated bytes are copied to the local vector at the offset. The
  only check is that the offset is below the local size
  (`0x00D30B9D..0x00D30BB5`).
- Inner cell 1 receives the whole local vector, its size and the third
  argument (`0x00D30BDF..0x00D30BED`). The accumulation vector is emptied.

INFERRED. The inner writer receives a full-size image that is zero outside
`[offset, offset + accumulated length)`, and its commit `0x00D302A0` passes
its whole buffer to handler cell 1. So an interval that covers part of the
array clears the rest of the array in storage. For an inner array of 94 bytes
or more the extra byte is the page marker position, the inner apply drops it,
and the inner buffer reaches the declared size only when the reserve equals
that size.

INFERRED. Inner counter `+0x0C` is raised only by inner cell 1, which only
cell 2 calls. Cell 3 forwards to the inner writer. So an ArrayPartial
property whose updater never gets the interval call stays not ready, and its
updater stays in the
[deferred queue](actor-work-apply-order.md#deferred-updater-queue).

## Interval call

STATIC. `0x00762D20` has one literal call site, `0x0077449D`, just before the
call of the updater run at `0x007744AE`. When updater byte `+0xC0` is nonzero it takes the
first pointer of the updater writer vector (`+0x08`) and calls its cell 2 with
the words at `+0xBC` and `+0xBE` and its own third argument
(`0x00762D60..0x00762D9D`). No other writer of the updater is called. The
linked acquisition page records that these three fields come from the `09`
range prefix of a target.

For every writer except ArrayPartial, cell 2 is `ret 0xC`. That includes
`SyncWriterWithSharedWorkType`.

## Shared-work wrapper

STATIC. Registration `0x00CFD610` builds the 0xC-byte wrapper when the word
its fourth argument points at is not `0xFFFE` (`0x00CFD69B..0x00CFD6D2`). The
wrapper holds the inner writer at `+0x04` and that word at `+0x08`. With
`0xFFFE` the listener receives the writer itself.

| Cell | Body | Effect |
|---:|---|---|
| 1 | `0x00CFECE0` | Jump to inner cell 1 |
| 2 | `0x00A72A20` | `ret 0xC` |
| 3 | `0x00CFECF0` | Jump to inner cell 3 |
| 4 | `0x00CFED00` | Handler cell 4 with the address of `+0x08`, inner cell 4, handler cell 4 with `0x0130D420` |

Handler cell 4 is `0x00CFF000`, which reaches container cell 13 `0x00CFD2B0`
and access cell 9 `0x00CFEBE0`, which copies the pointed word to the access index
word `+0x0C`. So the wrapper has no apply of its own. Its commit sets the
access index word to the wrapper word `+0x08`, runs the inner commit and sets
the index word back to `0xFFFE`.

## Access classes

STATIC. Container cell 12 `0x00CFD1E0` picks the access class from a selector
byte: the byte at `0x01377FB9` gives `SharedSaveAccess`, the byte at
`0x0130D422` (1) gives `SharedTempAccess`, anything else gives
`SharedSyncAccess`. `0x01377FB9` has no file backing and the reference search
finds no literal store to it. Eight of its 40 literal references take the
address as an immediate: `0x00CCB947`, which passes it to cell 12, and seven
`push` sites (`0x00CE4B3D`, `0x00CE4DBB`, `0x00CE5FD7`, `0x00CE622D`,
`0x00D165B1`, `0x00D174E8`, `0x00D1AB29`) whose callees were not read.
INFERRED: it stays 0, the save selector. The caller `0x00CCB920` uses each
selector byte value as the index into its container vector. It passes the
address of the save or temporary selector to cell 12 of the containers at the
first two indexes and the address of the sync selector `0x0130D423` to the
container at index 2 (`0x00CCB923..0x00CCB9C2`).

Each object is 0x10 bytes: vtable, backing object `+0x08`, index word `+0x0C`
that starts at `0xFFFE` (word at `0x0130D420`). The three vtables hold the
`SharedAccessBase` cells 0 to 10 unchanged and differ in cells 11 to 13:

| Class | Vtable | Cell 11 | Cell 12 | Cell 13 | Backing cells called |
|---|---|---|---|---|---|
| `SharedSaveAccess` | `0x0110ED48` | `0x00CFCB70` | `0x00CFCB90` | `0x00CFCBC0` | 19, 22, 25 |
| `SharedTempAccess` | `0x0110ED84` | `0x00CFCBF0` | `0x00CFCC10` | `0x00CFCC40` | 20, 23, 26 |
| `SharedSyncAccess` | `0x0110EDC0` | `0x00CFCC70` | `0x00CFCC90` | `0x00CFCCC0` | 21, 24, 27 |

Each adapter passes the address of the index word first and then its own
arguments. In the Group `SharedWork` vtable `0x00FD4334` the nine cells are:

| Lane | Coverage | Read | Write | Table at `SharedWork` | Record vector written |
|---|---|---|---|---|---|
| Save | `0x006C2D80` | `0x006C9930` | `0x006C9AB0` | `+0x14` | `+0x04` (`0x006C9AF6..0x006C9B1B`) |
| Temp | `0x006C2DD0` | `0x006C99B0` | `0x006C9B30` | `+0x24` | `+0x14` (`0x006C9B76..0x006C9B9B`) |
| Sync | `0x006C2E20` | `0x006C9A30` | `0x006C9BB0` | `+0x34` | `+0x24` |

The sync row is in
[shared sync staging](sync-writer.md#shared-sync-staging). All three coverage
cells return 0 for index `0xFFFF` (`0x006C2D87`, `0x006C2DD7`, `0x006C2E27`).

### Index word as the write discriminator

STATIC. Access cell 3 `0x00CFE960` receives `(local vector, offset, pointer,
length, mirror byte, sixth argument)`:

| Condition | Path | Returns |
|---|---|---|
| Index word is `0xFFFE` (`0x00CFE989..0x00CFE994`) | `0x00CFCDB0`: compare the local vector range, copy when different | 1 when different, else 0 |
| Cell 11 returns 0 for the offset (`0x00CFE9C0..0x00CFE9CF`) | The same local path | The same |
| Cell 11 true and index word is `0xFFFF` (`0x00CFE9F7..0x00CFEA02`) | Read `length` bytes through cell 12 and compare. Equal returns at once | 0 when equal |
| Cell 11 true, any other index, or the compare differs | Cell 13 with offset, pointer, length and the sixth argument. With a nonzero mirror byte also the local path | 1 |

The writer callbacks pass mirror byte 0 (`0x00CFD585..0x00CFD587`). With the
Group `SharedWork` backing, cell 11 is 0 for index `0xFFFF`, so the compare
arm is not reached. Any other index for which cell 11 returns nonzero writes
through cell 13 without a compare. The bit cell 5 `0x00CFE1A0` has the same four arms
(`0x00CFE1A4..0x00CFE29E`).

`SimpleAccess` (vtable `0x0110ECDC`), the access of the default actor
container, has only the local path. Its cell 9 is `ret 4` (`0x00776340`) and
its cell 10 returns the address of the `0xFFFE` word (`0x00CFEBD0`).

## Notification does not depend on a change

STATIC. The returns in the table above stop at the handler. The writer commit
cells do not read the handler result (`0x00D2F905..0x00D2F908`,
`0x00D302D7..0x00D302D9`, `0x00D30257..0x00D30259`), and the commit caller
`0x00D30C90` neither tests nor sets a return value. The updater run
`0x00773F10` calls cell 4 of every collected writer in a loop that tests
nothing but the end of the vector (`0x00774041..0x0077404D`). The next
instruction tests updater byte `+0xC4`, the callback byte, to choose between
the `_onUpdateWork` call at `0x00774156` and the ready-byte call at
`0x0077418B`. The only test ahead of the loop is the gate at
`0x00773FF1..0x0077401E`, which reads updater byte `+0xC7` and the result of
`0x0077C440` and can skip the loop and both calls together.

So a completion record that reaches the commit loop raises the Lua call
whether or not any committed value differs from storage. Nothing on this path names the member that changed: the
call carries the target strings of the record
([completion targets](actor-work-completion-targets.md)).

## MultiThreadContainer

STATIC. Vtable `0x0110EEC4`, 20 cells. The constructor `0x00CFE330` runs the
`ContainerBase` constructor `0x00CFE2B0` and clears a dword at `+0x28`. The
object is 0x2C bytes.

| Cell | Body | Effect |
|---:|---|---|
| 1, 2, 4, 7, 8, 9 | `0x00CFD3F0`, `0x00CFD410`, `0x00CFD440`, `0x00CFD460`, `0x00CFD480`, `0x00CFD4A0` | Forward to access cells 1, 2, 4, 6, 7 and 8 with the local vector `+0x10` |
| 3 | `0x00CFDBE0` | Access cell 3. When it returns nonzero, `+0x28` is set and the length is below 94, builds a record of container, offset, index word and length and passes it to `0x00CFD750` |
| 5 | `0x00CFDCE0` | Access cell 5, then the same record on a nonzero return |
| 10 | `0x00CFE350` | Copies another object's bytes through its cell 7 and returns whether size and bytes equal the local vector |
| 11 | `0x00CFE520` | Copies another object's bytes the same way and passes them to access cell 7 |
| 12, 13, 14 | `0x00CFD1E0`, `0x00CFD2B0`, `0x00CFE640` | Inherited from `ContainerBase` |
| 15 | `0x00CFCB40` | Stores its argument at `+0x28` |
| 16 | `0x00CFDDD0` | With `+0x28` set, builds the record from its arguments and passes it to `0x00CFD7C0` |

`0x00CFD750` calls `EnterCriticalSection` on listener `+0x0C`
(`0x00CFD787`, import cell `0x00F3E16C`), calls cell 1 of the object at
listener `+0x04` with the record and calls `LeaveCriticalSection`
(`0x00CFD7A5`, import cell `0x00F3E168`). So this container reports a changed write to a listener under
a lock, which `SingleThreadContainer` (vtable `0x0110EE6C`) and
`SyncContainer` do not.

STATIC. The only calls of `0x00CFE330` are at `0x00CCC3B1` and `0x00CCC3E3`,
both in the operator builder `0x00CCC370`. The reference search finds no
call, jump or address reference to `0x00CCC370`. The three other operator
builders, `0x00CCC200`, `0x00CCC480` and `0x00CCC590`, build
`SingleThreadContainer` pairs, and the first and last add a `SyncContainer`.
[SyncWriter property handlers](sync-writer.md) joins `0x00CCC200` and
`0x00CCC590` to the actor and group paths.

INFERRED. No writer on the `0x0137` or `0x017A` paths commits into a
`MultiThreadContainer`.

## Leads for a server

INFERRED from the STATIC reads above. None was observed at run time.

- An Actor property takes exactly 4 bytes. A larger width is copied past the
  4-byte local of `0x00D303C0`.
- A paged apply subtracts 1 from the width before the copy
  (`0x00D306F1`, `0x00D30AD3`) and reads the marker at `value + width - 1`
  (`0x00758B69`). Width 0 to an array of 94 bytes or more, or to any
  ArrayPartial property, gives a copy length of `0xFFFFFFFF`.
- An ArrayPartial property needs a target with the interval prefix, and its
  writer must be the first entry of the updater writer vector. Otherwise the
  interval call goes to another writer or is not made.
- An interval update should carry the whole array from index 0. A shorter
  window writes zero to the rest.
- Multibyte values and array elements are little endian with no swap.
- An unchanged value still raises `_onUpdateWork` when its record completes.

## Open

- The actor-path gate `0x0077C440` reads the container at manager `+0x18`
  with the updater pointer as key, and
  [its local condition](../script/work-callback-readiness-gate.md) is
  recorded. `0x007680D0`, the routine the `0x0007` arm calls, empties that
  container (`0x00768146..0x00768169`) after its send loop and then calls
  `0x00779710` on manager `+0x24`. What inserts into the container, and what
  raises the dword at manager `+0x38`, were not found.
- What fills the kind container at E `+0x1C4` `+0x04`, the meaning of byte
  `+0x54` there and the bodies of `0x00CD80E0` and `0x00CDDE20`.
- The object that `0x00CF3CE0` returns as E.
- Whether any code outside `0x00D2F8B0..0x00D31480` stores to writer byte
  `+0x0E`.
- Whether a callee of the seven `push` sites that pass the address
  `0x01377FB9` stores through it.
- What sets the object byte `+0x54` that enables the per-id count.
- Which order fills the updater writer vector whose first entry receives the
  interval call.
- Whether any registered property selects the Integer24 writer.
- Which property hashes select ActorArray or an endian-adjusting array, and
  whether any ArrayPartial has an element width other than 1 bit.
- The listener type behind `MultiThreadContainer` `+0x28` and whether
  `0x00CCC370` is reached through a computed call.
- Whether the group updater path makes an interval call of its own.
- A run-time observation of any consequence listed under the leads.

## Reproduction

```text
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00D2F8B0 --stop-address=0x00D31480 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00CFCB40 --stop-address=0x00CFF0D0 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00D22030 --stop-address=0x00D22660 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00762D20 --stop-address=0x00762DA4 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00773F10 --stop-address=0x00774210 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00D03340 --stop-address=0x00D03820 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00CCC200 --stop-address=0x00CCC680 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x006C2D80 --stop-address=0x006C9C90 ffxivgame.exe
```

Read the vtable cells at the VAs in the tables, the words at `0x0130D41C`
(`0xFFFF`) and `0x0130D420` (`0xFFFE`), the bytes at `0x0130D422`,
`0x0130D423` and `0x0130D426`, the dword at `0x0110E1A4` and the type
descriptor names at `0x0130D608`, `0x0130D920`, `0x0130D960`, `0x0130D9A8`
and `0x0130D9EC` from the file with the PE section table. Repeat the
reference search for `0x0134B368`, `0x01377FB9` and `0x00CCC370`.
