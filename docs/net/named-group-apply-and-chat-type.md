# Named group apply and group chat display type

This page records what a named group record (`0x0188`, `0x0189`) does to the
client group store, and how the client derives the display type of a group chat
line, which numbers a player's linkshells. It extends
[Named group record routes](named-group-record-routes.md) and the
[chat tokens](group-store-transaction.md#chat-tokens) lookup.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs, read with `objdump`. The
`_group` rows are those of the 1.23b client sheet. STATIC means read from
instructions or data. INFERRED is a conclusion whose use was not traced. NOT
TRACED is not established. Nothing here was run on a live client.

## Record fields the client reads

STATIC, from `0x006CC390`. Offsets are within one `0x40` byte record.

| Offset | Width | Use |
| --- | --- | --- |
| `+0x00` | u64 | Group id |
| `+0x08` | u32 | Group type |
| `+0x0C` | i32 | Name id. Zero leaves the name id at its default of -1 (`0x006CC3F7..0x006CC48F`) |
| `+0x10` | 4 u32 | Chat tokens (`0x006CC4AE..0x006CC4B7`) |
| `+0x20` | text | Name, read to the first NUL |

The record names no member, member count, rank or crest. It is turned into an
`EntryLinkShellBuilder` (`0x006CBFB0`, vtable `0x00FD447C`) whose child group
record has an expected member count of 1 and a zero occupancy pair
(`0x006CC025..0x006CC035`, pair source `0x00FD4000`).

## Apply

STATIC.

| Step | Sites |
| --- | --- |
| Readiness, slot `+0x20` (`0x006CD690`): appends the local player as a member entry once (byte `+0x3C`), then runs the ordinary readiness test `0x006CB5F0`. With no local player it answers false | `0x006CD6B9..0x006CD775` |
| Stage and apply: for a staged entry with no second builder (`[entry+4]` zero), `0x006CDA80` calls slot `+0x30` first | `0x006CDAE6..0x006CDB00` |
| Slot `+0x30` (`0x006C5750`), group id already stored: builds a `PropertyUpdater` from the record's name and the zero pair, calls `0x006C0080`, answers true. The builder is then deleted | `0x006C579F..0x006C57EA`, `0x006CDB02..0x006CDB0F` |
| Slot `+0x30`, group id not stored: answers false, and the request goes through the ordinary [store apply](group-store-transaction.md#what-the-apply-does-to-the-store) | `0x006C57A8`, `0x006CDB45` |

So the two cases differ.

- **Stored group.** `0x006C0080` writes the occupancy pair at record `+0x68`
  and, when the name text differs, the name id, name text and the two name
  flags (`0x006C00A6..0x006C00F7`). It writes no member, member count, group
  type or chat token. The record's type and tokens have no effect, and a name
  id change with unchanged text is not taken. A stored occupancy pair is set to
  zero. If the pair or the name changed and the work context state `+0x4C` is 2,
  the same routine raises `_onUpdateGroupInformation` through `0x00709CA0`
  (`0x006C00F9..0x006C012E`).
- **Unknown group.** The record inserts a group whose only member is the local
  player, with the record's type, name and tokens. INFERRED: a later `0x017C`
  transaction for the id replaces it whole.

A named record is therefore not a way to publish a roster, to change the chat
tokens of a held linkshell or to remove anything.

## Chat display type

The [token lookup](group-store-transaction.md#chat-tokens) `0x006C7B80` adds a
value from the group type's table to the group's rank and to 9 for a current
group. The table is four u16 filled from columns 24 to 27 of the `_group`
sheet, one per token position (`0x006CA046..0x006CA100`).

STATIC, sheet rows:

| Group type | Kind | Columns 24 to 27 |
| ---: | --- | --- |
| 10001 | Player party | 4, 0, 0, 0 |
| 20001, 20002 | `CommunityGroup/CompanyGroup` | 5, 0, 0, 0 |
| 90004 | `SimpleGroup` | 5, 0, 0, 0 |
| All others | | 0, 0, 0, 0 |

The result is `table[position] + rank + 9 if current`.

- `position` is where the token sits in the first matching group's four
  tokens (`0x006C13D0`).
- `rank` is zero based: the position of that group's id among the ids of all
  stored groups of the same type that list the local player, in ascending u64
  order (`0x006C7BD9..0x006C7D3D`, `0x006C7DA5..0x006C7EC5`).
- "current" means the id is any value of the `0x018A` map (`0x006C0E00`).

A table value of 0 makes the lookup return 0 (`0x006C7D57..0x006C7D5D`) before
rank and current are added. The first group that lists the local player and holds
the token, in ascending
id, decides: once it is found, later groups are not tested for the token even
when its table value is 0 (`0x006C7C7F..0x006C7C89`).

Consequences, STATIC from the table and the two rules above:

| Player's group | Display type |
| --- | ---: |
| Party, not in the `0x018A` map | 4 |
| Linkshell of rank `r`, not current | `5 + r` |
| Linkshell of rank `r`, current | `14 + r` |

- A party or linkshell token works only in the first of the four positions.
- A token shared with a group of another type with a zero table and a lower id
  makes the lookup fail. A send is then not emitted and a received line is
  dropped.
- A token shared by two linkshells always resolves to the lower id.

INFERRED: 5 to 12 are the eight linkshell chat numbers and 14 to 21 their
current forms. The log categories behind the values were not traced here.

## List order

STATIC. `CharaBaseClass.getCommunityGroup(type, n)` returns element `n` of
`_getAllExtendedTemporaryGroup(type)` (shipped `chara/charabaseclass`). That
native (callback `0x00708450`, body `0x00701250`, call `0x0070132B` through
`0x006C5850`) walks the same group store map from its lowest key (`0x006C47B0`,
`0x006C47C6..0x006C487C`), keeping the groups of the type that list the given
identity. For the local player, linkshell `n` of the Lua list therefore has
rank `n - 1` in the chat lookup. Neither order depends on the order in which the
groups arrived.

INFERRED: a server that numbers linkshells itself, for example on a chat route
that carries the display type, should number them by ascending group id and
allocate ids so that the order is stable across sessions.

## Not traced

- Whether any retail server sent `0x0188` or `0x0189` for a group it had not
  published with `0x017C`.

## Reproduction

```text
objdump -d -M intel --start-address=0x006CC390 --stop-address=0x006CC5B0 ffxivgame.exe
objdump -d -M intel --start-address=0x006CD690 --stop-address=0x006CD790 ffxivgame.exe
objdump -d -M intel --start-address=0x006C5750 --stop-address=0x006C5830 ffxivgame.exe
objdump -d -M intel --start-address=0x006C0080 --stop-address=0x006C0140 ffxivgame.exe
objdump -d -M intel --start-address=0x006C47B0 --stop-address=0x006C4890 ffxivgame.exe
objdump -d -M intel --start-address=0x00701250 --stop-address=0x00701340 ffxivgame.exe
objdump -d -M intel --start-address=0x006C7B80 --stop-address=0x006C7F40 ffxivgame.exe
objdump -d -M intel --start-address=0x006C9CF0 --stop-address=0x006CA1C0 ffxivgame.exe
```
