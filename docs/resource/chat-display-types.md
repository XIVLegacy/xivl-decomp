# Chat display types and the spam categories

The display type stored with a log line is the log filter category. This page
ties the chat values to their channel names, including separate categories for
say, shout, tell and emote lines classed as spam.

The stored line and row rule are in
[LogControl line format and category filter](logcontrol-line-format.md), which
leaves the category to channel join open.

## Inputs

| Input | Identity |
| --- | --- |
| `xtx/logCategory` | extracted CSV, 10629 bytes, SHA-256 `28be159a4c2d4cf090d6494faa28026c0c081505933080dcc925636262f8f541` |
| `xtx/_text_ui` | rows 2254, 2401 to 2427 and 74801 to 74833 of the installed client |
| `widget/logsettingwidget` | decoded Lua 5.1 chunk, 12101 bytes, SHA-256 `d9d6db86d21e8c91302a4b293026905be25a15a50743505ed51c3a363921ef74` |

The client build is retail 1.23b `2012.09.19.0001`. Row text is paraphrased.

## The join

OBSERVED. `LogSettingWidget.createFilterList` (`main/f19`) offers these
category ids, in this order: 1 to 12, 27, 25, 22, 23, 24, 26, 80 to 109, 66,
70 to 73, 68, 69, 32 and 33. `LogSettingWidget.addListItem` (`main/f20`) labels
id N with row 2254 and argument N, stores N as the list item's `CategoryID`,
and uses row `74800 + N` as its help text.

MEASURED. Row 2254 is a reference into `xtx/logCategory` by its argument.

| Category | `xtx/logCategory` name, paraphrased | Line row |
| ---: | --- | ---: |
| 1 | say | 2401 |
| 2 | shout | 2402 |
| 3 | tell, received | 2403 |
| 4 | party | 2404 |
| 5 to 12 | linkshell 1 to 8 | 2405 to 2412 |
| 22 | say judged as spam | 2422 |
| 23 | shout judged as spam | 2423 |
| 24 | tell judged as spam | 2424 |
| 25 | custom emote | 2425 |
| 26 | emote judged as spam | 2426 |
| 27 | standard emote | 2427 |
| 32 | system message | |
| 33 | system error message | |

Categories 28 and 29 are named urgent and general information in the same
sheet. Category 13, the sent tell line, has no name in it.

MEASURED. The help rows 74822 to 74824 and 74826 say that the category holds
lines judged to be spam and that switching it off hides them.

The line row is `LogFormat` 2400 plus the display type
([LF-04](logcontrol-line-format.md#lf-04-the-row-is-the-property-value-plus-the-category)).
INFERRED for the pairing of each name with its line row.

## Who sets the value

STATIC. The client's own send paths store 1, 2 and `0x19` for say, shout and
emote and 13 for a tell
([local log](../net/chat-sent-line-local-log.md)). None of them stores a spam
category. A Chat `0x00CB` record supplies its own display type, used as given
apart from 0, which becomes 3
([record layout](../net/chat-clientbound-records.md#0x00cb-line-with-a-display-type)).

INFERRED. A server can classify a line as spam by delivering it with category
22, 23, 24 or 26, and the player's log filter then decides whether it is shown.
No client routine that assigns one of these categories was traced, and no
capture holds one. Whether a retail server used them is UNKNOWN.

INFERRED. The received-tell trigger of the log window matches category 3 only
([received names](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/tell-chat-mode-and-reply-contract.md#received-names)),
so a line delivered as category 24 would not enter the reply history or play the
tell sound.

## Open

- The default filter state of categories 22 to 26.
- Whether Map `0x0003` lines with a spam category were ever sent by a server.
- The names of the ids from 66 to 109 offered by the same list.

## Reproduction

Decode `widget/logsettingwidget` with `tools/decode_lpb.py`, disassemble
`main/f19` and `main/f20`, and read the named sheet rows from an extraction of
the installed client.
