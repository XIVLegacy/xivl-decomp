# Friend list and blacklist text rows

The friend list and blacklist code queues text ids that select rows of
`xtx/_text_ui`. This page records what those rows say. The code that queues
each id is in
[Friend list and blacklist add and remove](friend-and-blacklist-edits.md#queued-text-ids)
and
[Friend list and blacklist requests and replies](friend-and-blacklist-replies.md#request-producers).

## Input and method

The rows are those of the `xtx/_text_ui` extraction that `xivl extract` of
[XIVLegacy/xivl-tools](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/cli.md)
writes for a FINAL FANTASY XIV 1.23b (`2012.09.19.0001`) install whose
`ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. MEASURED.
Row bodies are not tracked. The meanings below paraphrase the English column.

## Rows

| Id | Row | Meaning of the row | Queued by |
| --- | ---: | --- | --- |
| `0x0E91` | 3729 | Added to the friend list | `0x01CC` result 1 |
| `0x0E92` | 3730 | Adding to the friend list failed | `0x01CC` result 0 |
| `0x0E93` | 3731 | The friend list is full | local add check |
| `0x0E94` | 3732 | Removed from the friend list | `0x01CD` result 1 |
| `0x0E95` | 3733 | Removing from the friend list failed | `0x01CD` result not 1 |
| `0x0E96` | 3734 | Friend list data cannot be accessed | failed `0x01CE` send |
| `0x0E97` | 3735 | Already on the friend list | local add check |
| `0x0E98` | 3736 | Nobody of that name is on the friend list | no producer traced |
| `0x0E99` | 3737 | Added to the blacklist | `0x01C9` result 1 |
| `0x0E9A` | 3738 | Adding to the blacklist failed | `0x01C9` result 0 |
| `0x0E9B` | 3739 | The blacklist is full | local add check |
| `0x0E9C` | 3740 | Removed from the blacklist | `0x01CA` result 1 |
| `0x0E9D` | 3741 | Removing from the blacklist failed | `0x01CA` result not 1 |
| `0x0E9E` | 3742 | Blacklist data cannot be accessed | failed `0x01CB` send |
| `0x0E9F` | 3743 | Already on the blacklist | local add check |

No row of the range carries an argument token in any column, so none of these
lines names the character concerned. The only markup is soft hyphens.

The failure rows are generic. Results 0 and 1 of the two adds carry no reason,
so a plain refusal cannot select a different text for an unknown name, a full
list or a duplicate. The client checks the last two itself before it sends, and
a result 2 makes it run the same checks again on the name in the reply
([Clientbound results](friend-and-blacklist-edits.md#clientbound-results)).

## What remains

- UNKNOWN: a producer of `0x0E98`. None of the eight list routines named in the
  edits page queues it. STATIC: a byte scan of `.text` for the dword `0x0E98`
  finds five matches, all of them stack or field displacements or jump offsets,
  so no instruction holds the id as an immediate. A computed id was not ruled
  out.
