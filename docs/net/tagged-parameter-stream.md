# Clientbound tagged parameter stream

Several clientbound messages carry a list of tagged values. One decoder,
`0x007906C0`, reads all of them. This page covers the wire codec: where each
carrier puts the bytes, how many the client reads, and what each tag consumes.
It does not cover what an event, quest or log consumer does with a value.

The c2s writer tags are owned by
`xivl-client-structs:manifests/command_talk_native_call_contract.json` and
`xivl-client-structs:docs/command-talk-native-contract.md`, which defer the
general c2s layout to
`xivl-client-structs:manifests/player_command_wire_contract.json`. The completion
writer is owned by the
[delegateCommand producer](../script/delegate-command-producer.md#completion-reply-serializer).
The SendLog body shapes and visitor are owned by
[SL-06](../script/sendlog-sink-chain.md#sl-06-parameters).

## Artifact and method

Retail Windows 1.23b `ffxivgame.exe`, size `15996808`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. Evidence tiers:

- STATIC: instructions, decompiler output or table cells of this image, read
  with Ghidra 12.1.4, zword instruction decoding and a PE section reader.
- MEASURED: parsed from a tracked `xivl-captures` or `xivl-opcodes` artifact.
- INFERRED: a conclusion named in the text.

Payload offsets below start after the 16-byte header that precedes the
application body. All claims are static unless marked otherwise.

## Carriers and bounds

| Opcode | Stream starts at payload | Received bytes | Length the reader uses | Buffer |
| --- | --- | --- | --- | --- |
| `0x012F` KickEvent | `+0x30` | `0x40` | `0x80` | `LuaParamsContainer`, `0x80` bytes, zero filled, `0x40` copied in |
| `0x0130` RunEventFunction | `+0x49` | `0x40` | `0x40` | receiver vector of `0x40` bytes |
| `0x0133` GenericData | `+0x00` | `0xC0` | `0xC0` | `UserDataReceiver` vector of `0xC0` bytes |
| `0x00CC` actor instantiation | `+0x44` | `0xC0` | `0xC0`, less the fields read first | the packet body |
| `0x0157..0x016A` SendLog | per family | per shape | count byte, `0x10`, `0x20` or `0x40` | receiver vector |

The received lengths are constants in the client, except that SendLog shape 1
takes its length from a count byte in the message. None of these lengths is
derived from the size of the message that arrived. STATIC.

MEASURED: the clientbound `payloadLengths` of `xivl-opcodes:opcodes.json` are
`144`, `176`, `224` and `296` for `0x012F`, `0x0130`, `0x0133` and `0x00CC`.
These are subevent sizes. Less `0x20` of headers they give application bodies
of `0x70`, `0x90`, `0xC0` and `0x108` bytes, which hold each area above.

### 0x012F

Only the kick receiver uses `LuaParamsContainer` on the wire path. Its
constructor `0x0089EC30` takes a key, a source pointer and a length. It stores
the key at `+0`, sizes the vector at `+8..+0x10` to `0x80` zero bytes, copies
`min(length, 0x80)` bytes and clears the byte at `+0x14`. The kick constructor
`0x0089F180` calls it at `0x0089F22D`. The decoders `0x0076C0D0` and
`0x0076A1B0` supply payload `+0x30` and length `0x40`. The other two
constructor callers, `0x006E2E40` and `0x006E2FB0`, build the source in a local
buffer and are not packet paths.

The reader over this container runs to the end of the vector, so `0x40` zero
bytes follow the wire bytes (`0x008A0050`). The validator skips the decode when
container byte `+0x14` is set. The constructor sets it through `0x0089E200`
when the event type is 5 and the first stream byte is `0x03`. That routine also
clears the buffer and stores `0x01` in its first byte. The receive path calls
it on a separate branch too
([type-0 kick roles](../event/event-base-callback-arguments.md#type-0-kick-field-roles-and-outgoing-records)).
The
[kick offset map](kick-receiver-offset-map.md) owns this gate.

For event type 0 with an owner that passes the apply checks of `0x006EE680`,
apply decodes the stream to check it (`0x008A0050`). The values it builds are
destroyed inside that function. The
[type-0 kick roles](../event/event-base-callback-arguments.md#type-0-kick-field-roles-and-outgoing-records)
own what happens to the bytes afterwards.

### 0x0130

`0x0076C220` supplies payload `+0x49` and length `0x40`. The receiver vector is
exactly that long. The dependency collector `0x0089E320` reads the same
`0x40` bytes straight from the body before the receiver is queued, and
`0x00896F70` decodes the stored copy at execution. See
[the producer page](../script/delegate-command-producer.md#incoming-record-and-receiver).

Runtime-confirmed, recomp build: a server-sent `craftCommandUI` call whose
arguments took 67 stream bytes ended the client with an access fault when it
opened the command list. The same character received the call with 61 bytes and
saw the whole list. The retail Windows executable was not run. The fault path
was not traced, so the link to the `0x40`-byte vector is inferred from the two
lengths. A sender should keep the records of one call within `0x40` bytes.

### 0x0133

The stream starts at the first payload byte. The first byte is also tested by
`0x0078FA60`: tag `0x0D` there selects the server error route instead of the
data callback. See [UserData](../event/user-data-receiver.md#first-tag-and-materialized-arguments).

### 0x00CC

Before decoding values, the client reads a path string and control fields
through single-field readers on the same cursor. Those readers do not check the
tag byte. Guard `0x0078FA80` requires the last nonzero byte of
the `0xC0` area to be `0x0F` or `0xFF`. This carrier's layout, guard and reads
are owned by
[actor instantiation](../actor/actor-instantiation-and-self-player.md#stream-reads).
No such guard was found in the decode paths of the other carriers above.

### SendLog

Shape 1 takes its length from a count byte. The other shapes are fixed, and
shape 0 has no stream. [SL-06](../script/sendlog-sink-chain.md#sl-06-parameters)
owns the start offsets.

## Decoder loop

`0x007906C0` holds a cursor and a remaining length (`0x0078F810` stores
them). For each record (`0x00790707..0x00790728`):

1. It sign-extends the byte at the cursor. The byte is read before any length
   test.
2. It exits when the remaining length equals zero. The test is equality, not
   less than or equal.
3. It exits when the unsigned tag is above `0x0F`. Bytes `0x80..0xFF` are
   negative after sign extension and take this exit.
4. It dispatches through the table `0x007909E0`, indexed by tag plus one.

Tags `0x0D`, `0x0E` and `0x0F` point at the exit `0x007909B6`, the same target
as an unknown byte. The exit returns nothing. An unknown tag, a `0x0D` or a
proper `0x0F` terminator are indistinguishable inside the decoder, and it sets
no error for any of them. Values decoded earlier stay.

No reader compares its extent with the remaining length. The consequences:

- A record that overruns the area drives the remaining length negative. The
  zero test then never matches, and decoding continues into adjacent memory
  until it meets a tag byte of `0x0D` or higher.
- A stream whose records end exactly at the area end stops without a
  terminator.
- In the `0x012F` container, a stream with no terminator in its first `0x40`
  bytes continues into the zero padding. Zero bytes decode as tag `0x00`
  integers of value 0. Whether it stops at `0x80` depends on record alignment.

## Tag table

Widths include the tag byte. Every multibyte integer is big-endian. The readers
test the dword at `0x0134B368`, which starts as zero fill. Zero is replaced
with -1 and a negative value selects byte reversal. No store of a nonnegative
value was found (SL-06).

| Tag | Width | Fields after the tag | Reader |
| --- | --- | --- | --- |
| `0x00` | 5 | i32 | `0x00791CF0` |
| `0x01` | 5 | f32 | `0x00791CF0` |
| `0x02` | string length + 2 | bytes, then NUL | inline `0x007907A1` |
| `0x03` | 1 | none, value true | inline `0x0079072F` |
| `0x04` | 1 | none, value false | inline `0x0079072F` |
| `0x05` | 1 | none, nil | inline `0x0079081E` |
| `0x06` | 5 | u32 binding key | `0x00791CF0` |
| `0x07` | 8 | u32 R, u16 S, u8 P | `0x00791D60` |
| `0x08` | `3*N + 7` | u32 R, u16 S1, u8 P1, u8 N, `N-1` pairs of u16 S and u8 P, u8 trailer | `0x00793290` |
| `0x09` | 17 | two 8-byte values | `0x00791E00` |
| `0x0A` | 10 | u32, u32, u8 | `0x00791F10` |
| `0x0B` | 9 | 64-bit integer | `0x00791FC0` |
| `0x0C` | 2 | u8 | inline `0x0079098E` |
| `0x0D` | ends | none | exit |
| `0x0E` | ends | none | exit |
| `0x0F` | ends | none, terminator | exit |
| `0x10..0xFF` | ends | none | exit |

The reader output layout of tags `0x07` to `0x0C` is STATIC in
[reader output by tag](tagged-parameter-tags-07-0c.md#reader-output-by-tag).

### Strings

A string has no length prefix and no maximum. The decoder scans for NUL from
the byte after the tag without regard to the area end, then subtracts the
string length plus two from the remaining length. It copies the bytes into a
native string. The decoder copies the bytes unchanged (STATIC), and their
reading as UTF-8 is INFERRED ([Tag 0x02 text](tagged-parameter-tags-07-0c.md#tag-0x02-text)).

### Binding keys

Tag `0x06` carries only the four-byte key. The key is resolved by the visitor,
not by the decoder. Resolution rules are on the
[producer page](../script/delegate-command-producer.md#typed-values-and-bounds)
and in SL-06.

### Repeat run

Tag `0x08` is the only counted form. N is read at tag offset 8 and is not
checked against the remaining length. The reader takes the first pair from
offsets 5 to 7, then `N-1` pairs of three bytes from offset 9. It never reads
the trailer. The c2s writer sets the trailer to the record length `3*N+7` so it
can rewrite its own last record
([item control runs](../script/delegate-command-producer.md#item-control-runs)).
With `N` of 0 the reader yields no pair and advances 7 bytes, so the next tag
is read from offset 7, before the count byte.

## Visitor effects by carrier

The decoder passes each value to a visitor table slot. Table `0x00FE1178`
serves `0x012F`, `0x0130` and `0x00CC`. Table `0x00FE1140` serves `0x0133`.
Table `0x010574EC` serves SendLog, and table `0x01057438` serves the `0x0130`
dependency collector.

| Tag | `0x00FE1178` and `0x00FE1140` | `0x010574EC` SendLog | `0x01057438` dependencies |
| --- | --- | --- | --- |
| `0x00`, `0x02` | one argument | one argument | none |
| `0x01`, `0x03`, `0x04`, `0x05` | one argument | none | none |
| `0x06` | one argument | fixed slot | records certain unresolved keys |
| `0x07` | one nil and the error flag | none | none |
| `0x08` | N nils, error flag when N is above 0 | none | none |
| `0x09` | no argument, see below | none | none |
| `0x0A`, `0x0B` | none | fixed slot | none |
| `0x0C` | none | none | none |

"None" means the bytes are consumed and nothing else happens.

### Item tags do not decode in this image

Both function visitors resolve tags `0x07` and `0x08` through `0x0075B120`.
That routine zeroes its 9-byte result and returns (`0x0075B120..0x0075B172`,
`ret 0x14`). It reads none of R, S or P. The callers therefore always take the
failure arm: they set visitor byte `+0x1C` and append nil (`0x00793A40` and
`0x00793DB0` for tag `0x07`, `0x00793B60` and `0x00793ED0` for tag `0x08`).

The effect of the error flag depends on the carrier:

| Carrier | Effect |
| --- | --- |
| `0x0130` | `0x00790AA0` returns false. The function is not called and the [refusal reply](../script/delegate-command-producer.md#refusal-reply) is sent. |
| `0x012F` | When the type-0 validator runs, it reports failure and the kick takes its refusal arm. |
| `0x00CC` | The return value is not read. The nils are passed on. |
| `0x0133` | The flag is not tested. The nils are passed on. |

INFERRED: a server cannot deliver an item value to a function argument with tag
`0x07` or `0x08` in this build, although the client writes both tags c2s.

Tag `0x09` (`0x00792610`) attaches its two values to at most two entries saved
by earlier `0x07` or `0x08` records. The attach routine `0x0075B180` is
`ret 0x1c`, so nothing is attached. With no earlier entry the visitor reaches
the invalid-parameter routine `0x009D22B4`, which the
`command_talk_native_call_contract.json` `invalidParameterRoute` records as
ending in `TerminateProcess`. This page did not re-trace that routine.
INFERRED: a server should not send a `0x09` without a preceding item record in
`0x012F`, `0x0130`, `0x0133` or `0x00CC`.

## Retail observations

MEASURED: the four `0x012F` samples in
`xivl-captures:derived/payload_samples.json` (`samples.s2c`), read from payload
`+0x30`, use tags `0x00`, `0x04`, `0x05` and `0x06` and each ends at `0x0F`.

That file zero-fills ASCII runs that look like text or names, which can alter
stream bytes. It was not used for a tag census of the other carriers. SendLog tag use
is reported in SL-06 and the `0x00CC` census on the actor instantiation page.

## Not established

- The meaning of the tag `0x0C` byte and the server meaning of the two tag
  `0x09` values. INFERRED: R, S and P of an incoming `0x07` or `0x08` are the
  binding reference, slot and package that the c2s writer puts there
  ([Tag 0x07](tagged-parameter-tags-07-0c.md#tag-0x07)).
- Whether any retail server message carries `0x07`, `0x08`, `0x09`, `0x0B`,
  `0x0C`, `0x0D` or `0x0E`.
- Behaviour when a message is shorter than the constant length of its carrier.
- Readers reached only through indirect calls. The carrier list comes from
  direct call references to `0x007906C0`, `0x00790A30`, `0x00790AA0`,
  `0x0078F810` and `0x0089EC30`.
- What reaches `0x00790B20`, which runs the decoder with a `ReturnValueList`
  visitor. No direct reference to it was found. The other direct decoder
  caller outside the carriers, `0x00790BA0`, reads a c2s writer buffer
  ([item control runs](../script/delegate-command-producer.md#item-control-runs)).
- Which request reaches the second dependency collector `0x0089EB40`, which
  runs the same decoder over a parameter container.
- No runtime execution or live wire behaviour was observed.
