# Chat send gates and refusals

This page records when the client refuses a typed chat line or keeps it off the
wire. The main finding is that say, shout and emote are not sent while the
current area answers `_isInn`. The line is still stored in the sender's own
log.

It resolves the control byte that
[Sent chat lines in the local log](../net/chat-sent-line-local-log.md#sl-03-say-shout-and-emote)
and
[Map serverbound 0x0003 emitter](../net/map-0003-emitter.md#conditional-upstream-selector-one-route)
record as having no established meaning.

## Inputs and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Native
statements are read from disassembly. Script statements are read from the
Lua 5.1 bytecode of the installed scripts, whose bodies are not tracked.

| Complete body, half-open | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x006E91F0,0x006E9427)` `_chat` | 567 | `c25e9ef201fab33ef27ba7a13defbad5d112c2ffddd34b0e32bd617d0e44d184` |
| `[0x00763030,0x00763058)` byte reader | 40 | `e4a7ef572763cf5a91852bdc48ee84543025a6b73a3936469ea21063e8fff29a` |
| `[0x006F97A0,0x006F97BB)` `_isInn` | 27 | `36ba5276c562b1477cd888aae20c882e27f869568bf711f94ce3cb1e347c0565` |

| Decoded chunk | Bytes | SHA-256 |
| --- | ---: | --- |
| `widget/desktopwidget_connector` | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |

Prototype labels name direct children of the chunk root in listing order. PCs
are zero based and count instructions.

## Inn areas: say, shout and emote stay local

STATIC.

1. In the `say`, `shout` and `emote` branches, `_chat` loads the same object
   chain that the current-area natives use: `0x00CC7510`, `[R]`, `[[R]+4]`
   (`0x006E92AE..0x006E92B8`). Call the last value Y.
2. It calls `0x00763030` on Y (`0x006E92D6`, `0x006E9310`, `0x006E934A`) and
   passes `AL` to the wrapper `0x0075BEF0`, `0x0075BFD0` or `0x0075C0B0`.
3. `0x00763030` returns zero when the dword at Y `+0x20` is zero. Otherwise it
   takes the first node after the sentinel at Y `+0x1C`, takes the object at
   node `+0x08`, and returns its byte `+0xBA`, or zero for a null object.
4. Y `+0x18` is the
   [current area master list](../actor/current-area-master-list.md#the-list).
   Its sentinel is at list `+0x04` and its count at list `+0x08`. The first
   node is the area that `_getCurrentAreaMaster` returns.
5. `_isInn` (`0x006F97A0`) pushes byte `+0xBA` of its `AreaBase` receiver. That
   byte is the second Boolean of the
   [area setup bundle](../actor/actor-instantiation-and-self-player.md#area-setup-bundle).

So the control byte of the three wrappers is the `_isInn` value of the current
area. When it is nonzero, each wrapper cleans the text, stores the local log
line with display type 1, 2 or `0x19` through `0x004D6D90`, and calls no
emitter. The wrapper branches are recorded in SL-03 of the local log page. No
message or refusal row is shown on this path.

The `tell` and `group` branches of `_chat` do not call `0x00763030`
(`0x006E937B..0x006E93ED`), so this test does not apply to tell, party or
linkshell lines.

INFERRED. A server does not receive say, shout or custom emote text from a
client whose current area was set up with a true second Boolean. No run or
capture was made.

## Script refusals before `_chat`

OBSERVED. These are in `widget/desktopwidget_connector`. `DesktopWidget.chat`
is `main/f126` and `DesktopWidget.chatDirect` is `main/f127`.

| Condition | Modes | Effect | Locator |
| --- | --- | --- | --- |
| Text is nil or empty (`checkText`) | all | Return, no message | f127 PCs 0-5 |
| `isDead()` of the local player is true | say, shout, emote | Return, no message. Tell, party and linkshell continue | f127 PCs 9-22 |
| Tell with no address | tell | Return, no message | f126, f127 PCs 41-43 |
| `isJoinedPartyMyPlayer()` is false | party | `worldMaster:alert(worldMaster, 30502)`, return | f127 PCs 56-65 |
| `checkActor` of the current group of kind 20002 answers nil | linkshell | Return, no message | f127, mode 5 branch |

The modes are 1 say, 2 shout, 3 tell, 4 party, 5 linkshell and 6 emote.
`checkText` tests only nil and the empty string. A line of spaces passes it.

`DesktopWidget.chatCommand` (`main/f473`) answers false when a tell address is
empty or contains `/`, and when the mode is emote and there is no text. A text
command whose clause answers false reaches `errorText`, which prints error row
25301 with the typed line
([caller](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/text-command-clause-census.md#caller)).

## Command words

MEASURED, from the installed `xtx/_textCommand` sheet, SHA-256
`1c67abe0af10f211761a2211d928a5a49bf5a5d02445797be6fd5729fd911660` of the
extracted CSV. The English words are below. The
[command lookup](text-command-parser.md#command-lookup) owns the match rule.

| Row | Words | Request |
| ---: | --- | --- |
| 101 | `/say`, `/s` | mode 1 |
| 102 | `/shout`, `/sh` | mode 2 |
| 103 | `/tell`, `/t` | mode 3 |
| 104 | `/party`, `/p` | mode 4 |
| 105 | `/linkshell`, `/l` | mode 5 |
| 242 | `/emote`, `/em` | mode 6 |
| 287 | `/chatmode`, `/cm` | set or print the mode |

No command word in any language column is `/yell` or `/reply`. Reply is a key
command, recorded in
[tell chat mode, history and reply](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/tell-chat-mode-and-reply-contract.md#reply-and-send-keys).

OBSERVED. The `/chatmode` clause of `executeTextCommandLocal` maps its
sub-command id to a mode. `getSubCommandID` first subtracts 1 from an even id.
The results 63, 71, 65, 67 and 69 select modes 1 to 5. It calls `chatCommand`
with no text, so it sends nothing. With no sub-command it prints row 25305 with
the current mode.

## Limits and send rate

The editor limit is 512 bytes
([chat window resources](../script/chat-log-window-and-nameplate.md#2-chat-window-resources))
and each sender truncates its text field
([outbound fields](../net/wire-text-encoding.md#outbound-fields)).

No send-rate test or cooldown appears in the script methods above or in the
`_chat` dispatcher. The transport routines below the three chat senders were
not read for this question, so a lower-level throttle is not excluded.

## Open

- Which server or script data sets the second setup Boolean for each area.
- Whether the inn rule has any effect on emote commands, which do not use
  `_chat`.
- Whether a lower transport layer limits the chat send rate.
- Rendered behaviour. No client was run.

## Reproduction

Verify the executable hash. Disassemble the three bodies of the first table and
the wrappers `0x0075BEF0`, `0x0075BFD0` and `0x0075C0B0`. Read the list
constructor at `0x00773335`. Decode the connector chunk with
`tools/decode_lpb.py` and disassemble it.
