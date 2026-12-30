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
blacklist and support requests blocked until something else clears A, such as a
reset of R ([state lifetime](friend-and-blacklist-replies.md#state-lifetime)) or
the per frame step below. The reply handlers that write A do so without checking
which request was pending.

STATIC. The per frame step
[`0x004CDE10`](party-root-edit-state-entry.md#per-frame-step) sets A to 0 and
the entry state to 1 when it finds the window of an entry, bit 0 of the form
object byte `+0x135` is clear and the entry state is not already 1
(`0x004CDF36..0x004CDF4C`, `0x004CE048..0x004CE07F`). The three support desk
windows are entries of that walk. INFERRED: hiding one of them therefore
unblocks a request that got no reply, including `0x01D5`. UNKNOWN: whether
closing a support desk window hides its form or destroys it, and the step skips
a window that it does not find. No timeout for a pending A was found in the
step or the three window handlers.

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

The `0x01D4` handler zeroes the `0x880` bytes at `R+0x1748`, then copies `0x80`
and `0x800` bytes from the payload (`0x004B6165..0x004B6199`).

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
  category, with a running index and `kindtext` = the name
  (`0x004C2D28`, `0x004C2D6B..0x004C3150`). After the maker Update
  (`0x004C31D5`), the handler writes `Button_Send.IntData.Value2=2`
  (`0x004C321F..0x004C3271`) and clears A.
- A = `0x26`. `Button_Send.IntData.Value2` is set to `0x16` for either result,
  A is cleared and the entry goes to 4. A result of 1 with `R+0x3C` = 101 also
  zeroes the `0x880` bytes at `R+0x1748` and `R+0x14`, and puts entry 6 in
  state 5.

A result of 1 in `0x01D5` does not set `R+0x14`. The client learns of the call
from a later `0x01D3` with value 1.

### Category and Information script handoff

The standard HD Information and GM Call buttons select the authored
`IntData.Value2` trigger that requests `UILuaCommands.PropertyChanged`.
[Installed signal trigger declarations](https://github.com/XIVLegacy/xivl-client-data/blob/c02661ff3eea7eb0b44b3dc564d56b80709b71d6/docs/sqwt-support-desk-categories.md#signal-trigger-declarations).

When that command reaches Information with signal 2, the shipped Lua
sets `work.uieventok` true and requests signal 10. The Information
`Button_Call` Operate path checks the flag before requesting the GM Call
child. In GM Call, the same signal invokes `makeKindmenu` to read the
updated `Kind_Maker`, write and show the populated category items,
then permit input and request signal 10. These are script requests.
[Information and GM Call callbacks](https://github.com/XIVLegacy/xivl-client-scripts/blob/411737e3d65574803a59fb91c9181cf4f49034ab/docs/support-desk-category-handoff.md).
[Native property-change path](../resource/sqwt-property-change-delivery.md).

## Strings

STATIC. The topic, category, header and body blocks are read with no length
limit, so each needs a NUL inside its block
([detail](wire-text-encoding.md#support-desk-replies)). Entry 7 reads the
`0x01D4` body at `R+0x17C8` this way for selection 101
(`0x004C22BA..0x004C22D6`) and writes it to `TextBlock_Content.Text` through
`0x00537DE0` (`0x004C233B`). A full body with no NUL continues into the category
names at `R+0x1FC8`. The `0x01D1` body is written through the same function
(`0x004C287A`).

STATIC. `0x00537DE0` calls the generic property setter `0x00912850` with flag 0
(`0x00537F55..0x00537F63`). For a property that it resolves under that flag, the
setter passes a nonempty value that starts with `{` to the
[binding pre-parser](../resource/sqwt-binding-source-arms.md) `0x00911890`
(`0x00912960..0x009129E7`). INFERRED: a body write passes the gates of both
functions, so a body that starts with `{` reaches the pre-parser and is not only
plain text. UNKNOWN: what the pre-parser makes of it, the resulting display, and
whether either body passes through the character counter `0x00445E50` after the
write.

## Retail observations

MEASURED. `xivl-captures:derived/payload_samples.json` holds one c2s and one s2c
`0x01D3`, both from `login.pcapng` with 8 application bytes. The request has 0
at `+0x00`. The reply is all zero. The file holds no sample of `0x01D0` to
`0x01D2` or `0x01D4` to `0x01D6` in either direction.

## What remains

- UNKNOWN: how the combo value maps to the server category list when a category
  string is empty, since `Kind_Maker` rows are numbered without the gaps.
- UNKNOWN: full native trigger installation and delivery in these windows,
  including the remaining result and close signals.
- UNKNOWN: any retail reply content, including the meaning of the leading dword
  of `0x01D1`.

## Reproduction

1. Check the executable digest.
2. Decompile the builders, reply handlers and window handlers named above, and
   `0x004CFE10`.
3. Disassemble `0x004CD9F0..0x004CDB34`, `0x004C335D..0x004C3786`,
   `0x004C22B1..0x004C2340`, `0x004C2800..0x004C287A`,
   `0x004CDF36..0x004CE07F`, `0x004B6160..0x004B61A5`,
   `0x00537F3B..0x00537F63` and `0x00912921..0x009129E7`.
4. Read the control and property literals the three handlers push.
