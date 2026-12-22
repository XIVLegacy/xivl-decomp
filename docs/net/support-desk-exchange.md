# Support desk requests and replies

The three support desk windows exchange Map `0x01D0` to `0x01D6` in both
directions. This page gives the payload of each message, the control that sends
it, and what the windows do with the reply. The reply stores are detailed in
[record consumer sites](record-consumer-sites.md#0x01d0-and-0x01d2), the string
limits in [wire text encoding](wire-text-encoding.md#gm-ticket-0x01d5), and the
tray icon in
[System tray support icon](../resource/system-tray-support-icon.md).

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI decompilation, disassembly, cross references and
literal strings read from the image. No client ran. Tiers are STATIC
(instructions or data), MEASURED (retail capture), INFERRED and UNKNOWN. Offsets
are application offsets (IPC `+0x10`). R is the social state object at module
`+0x18`, and A is its operation word `R+0x10`.

## Windows

STATIC. The module constructor `0x004CAA80` references the three names, and
the step dispatch (table at `0x004CDAA4`, and `0x004CDB38` for a state 3 entry)
runs one handler per entry index.

| Entry | Handler | Window |
| ---: | --- | --- |
| 6 | `0x004C0AF0` | `Window_SupportDeskWidget` |
| 7 | `0x004C2170` | `Window_SupportDeskInformationWidget` |
| 8 | `0x004C2A20` | `Window_SupportDeskGMCallWidget` |

The names of entries 7 and 8 are INFERRED from constructor order and from the
controls each handler writes. The entry byte `+0x40` is the entry state: 2 on
first display, 3 while waiting or idle, 4 when done, 5 to clear the call rows.

A is shared with the friend list and blacklist
([replies](friend-and-blacklist-replies.md)). Each sender does nothing while A
is nonzero. Each except `0x004B8180` sets A, and only after a successful send.
So a request from one of those senders that gets no reply keeps friend,
blacklist and support requests blocked until R is reset
([state lifetime](friend-and-blacklist-replies.md#state-lifetime)). The reply
handlers that write A do so without checking which request was pending.

## Requests

STATIC. Each builder writes the size word `0x18`, or `0x898` for `0x01D5`, so
the application is 8 bytes or `0x888` bytes. "Language" is the dword returned by
virtual slot `+0x18` of the sheet module (`0x004D74C0`), identified in
[record consumer sites](record-consumer-sites.md#support-desk-faq-boot-and-conditional-0x01d4).
Bytes not listed for an 8 byte application are not written by the builder.

| Opcode | Builder | `+0x00` | `+0x04` | A after send | Sent when |
| --- | --- | --- | --- | --- | --- |
| `0x01D0` | `0x004B7F90` | u32 language | | `0x1B` | entry 6 state 2 |
| `0x01D1` | `0x004B8030` | u32 topic index | u32 language | `0x1D` | entry 7 state 2 with a topic value 1 to 5 |
| `0x01D2` | `0x004B80E0` | u32 language | | `0x1F` | entry 8 state 2 |
| `0x01D3` | `0x004B8180` | u32 0 | | unchanged | A is 0 and byte `R+0x15` is nonzero, see below |
| `0x01D4` | `0x004B8210` | u32 0 | | `0x23` | entry 6, after the topic reply, when byte `R+0x14` is nonzero |
| `0x01D5` | `0x004B82A0` | u32 language | u32 category | `0x25` | entry 8 send button |
| `0x01D6` | `0x004B8370` | u32 0 | | `0x27` | entry 7 call button |

`0x01D3` has two callers: the `0x01CE` reply handler `0x004CA7E0`, and the
module step at `0x004CE11E`, which repeats it on the interval described in
[friend list rows](friend-and-ignore-list-rows.md#what-remains).

### `0x01D5` layout

STATIC. Handler `0x004C2A20` zeroes `0x888` bytes and sends when
`Button_Send.IntData.Value2` is `0x15`.

| Offset | Size | Field |
| --- | --- | --- |
| `+0x00` | u32 | language |
| `+0x04` | u32 | category: `ComboBox_Kind.IntData.Value2` minus 1, plus 100 when `R+0x3C` is 101 |
| `+0x08` | `0x80` | title from `TextBox_Header`, zero filled. Left all zero when cleaning fails or the length is `0x80` or more |
| `+0x88` | `0x800` | body from `TextBox_Content`, zero filled. Left all zero when cleaning fails or the length plus `0xB4` is `0x800` or more |

The body is the cleaned text followed by a string formatted `\n%u,` and one
formatted `%f,%f,%f`. The three floats are at `+0x9C`, `+0xA0` and `+0xA4` of
the object `0x004D9970` returns for the current id. INFERRED: they are the
player position. UNKNOWN: the meaning of the `%u` number, which comes from
`0x004CFF40` on the object `0x004D7390` returns. Both appended buffers lack an
initializing store on a failed lookup
([detail](wire-text-encoding.md#gm-ticket-0x01d5)).

## Replies

STATIC. The [selector](message-id-dispatch-and-create.md#selector-at-0x004ce190)
passes each body to one handler. No handler checks a length.

| Opcode | Handler | Payload | Stored at | A after |
| --- | --- | --- | --- | --- |
| `0x01D0` | `0x004B6030` | 5 topic strings of `0x80` | `R+0xCC0` | `0x1C` |
| `0x01D1` | `0x004CA9D0` | dword, then a `0x800` body at `+0x04` | `R+0xF40`, `R+0xF44` | `0x1E` |
| `0x01D2` | `0x004B60C0` | 5 category names of `0x40` | `R+0x1FC8` | `0x20` |
| `0x01D3` | `0x004B6140` | byte | `R+0x14`, `R+0x15` | unchanged |
| `0x01D4` | `0x004B6160` | header `0x80`, then body `0x800` at `+0x80` | `R+0x1748`, `R+0x17C8` | `0x24` |
| `0x01D5` | `0x004CAA30` | result byte | `R+0x2108` | `0x26` |
| `0x01D6` | `0x004B61B0` | result byte | see below | `0x28` |

### Byte values

| Message | Value | Effect |
| --- | --- | --- |
| `0x01D3` | 1 | `R+0x14` = 1 |
| `0x01D3` | 2 | none |
| `0x01D3` | any other | `R+0x15` = 0, so no further `0x01D3` is sent |
| `0x01D5` | 1 | `R+0x15` = 1, text id `0x0F17` |
| `0x01D5` | any other | text id `0x0F16` |
| `0x01D6` | 1 | `R+0x15` = 0, `R+0x14` = 0, the `0x880` bytes at `R+0x1748` are zeroed |
| `0x01D6` | any other | none |

`R+0x15` is 1 after a reset of R. INFERRED: `R+0x14` marks an open call, and a
`0x01D3` value of 0 tells the client that there is none.

A `0x01D1` body whose first byte (`+0x04`) is 0 queues text id `0x0F15`. None
of the three window handlers reads the dword at `+0x00`.

## What the windows do with the replies

STATIC. All rows below except the state 5 row need the entry in state 3.

Support desk, entry 6:

- A = `0x1C`. `Info_Maker` is cleared and gets one row for each nonempty topic,
  in order, with a running index, `kind` = 2 and `header` = the string. With
  `R+0x14` zero, `Info_Maker` and `Call_Maker` are updated,
  `TextBlock_TopicTitle.IntData.Value2` is set to 2, A is cleared and the entry
  goes to 4. With `R+0x14` nonzero, A is cleared and `0x01D4` is sent.
- A = `0x24`. A nonempty header rebuilds `Call_Maker` with one row, index 0,
  `kind` = 3 and `header` = the string. Both makers are updated, the same
  property is set to 2, A is cleared and the entry goes to 4. The body is not
  used here.
- State 5 clears and updates `Call_Maker`, sets the property to 2 and goes to 4.

Information window, entry 7. On state 2 it reads
`Button_Call.IntData.Value3` into `R+0x3C`:

- 1 to 5: the topic is value minus 1. A topic string that starts with `@`
  collapses `Button_Call`, another nonempty one shows it, and an empty one
  changes neither. `0x01D1` is sent and the entry goes to 3.
- 101: `TextBlock_Content.Text` is set to the `0x01D4` body,
  `Button_Call.IntData.Value2` to 2 and the entry to 3. Nothing is sent.
- Any other value: A is cleared and the entry goes to 4.

Then, in state 3:

- A = 0 and `Button_Call.IntData.Value2` = `0x15`: `0x01D6` is sent.
- A = `0x1E`: a nonempty body is written to `TextBlock_Content.Text`, `Value2`
  is set to 2 and A is cleared. An empty body also sets 2 and clears A, and the
  entry goes to 4.
- A = `0x28`: `Value2` is set to `0x16` for any result byte, A is cleared and
  the entry goes to 4.

GM call window, entry 8:

- A = `0x20`. `Kind_Maker` is cleared and gets one row for each nonempty
  category, with a running index and `kindtext` = the name. It is updated,
  `Button_Send.IntData.Value2` is set to 2 and A is cleared.
- A = `0x26`. `Button_Send.IntData.Value2` is set to `0x16` for either result,
  A is cleared and the entry goes to 4. A result of 1 with `R+0x3C` = 101 also
  zeroes the `0x880` bytes at `R+0x1748` and `R+0x14`, and puts entry 6 in
  state 5.

A result of 1 in `0x01D5` does not set `R+0x14`. The client learns of the call
from a later `0x01D3` with value 1.

## Strings

STATIC. The topic, category, header and body blocks are read with no length
limit, so each needs a NUL inside its block
([detail](wire-text-encoding.md#support-desk-replies)).

## Retail observations

MEASURED. `xivl-captures:derived/payload_samples.json` holds one c2s and one s2c
`0x01D3`, both from `login.pcapng` with 8 application bytes. The request has 0
at `+0x00`. The reply is all zero. The file holds no sample of `0x01D0` to
`0x01D2` or `0x01D4` to `0x01D6` in either direction.

## What remains

- UNKNOWN: how the combo value maps to the server category list when a category
  string is empty, since `Kind_Maker` rows are numbered without the gaps.
- UNKNOWN: the roles of the script signal values written to the buttons and
  title, and what returns an entry from state 4 to state 1.
- UNKNOWN: any retail reply content, including the meaning of the leading dword
  of `0x01D1`.

## Reproduction

1. Check the executable digest.
2. Decompile the builders, reply handlers and window handlers named above, and
   `0x004CFE10`.
3. Disassemble `0x004CD9F0..0x004CDB34` and `0x004C335D..0x004C3786`.
4. Read the control and property literals the three handlers push.
