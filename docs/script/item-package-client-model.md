# Item package client model

The item natives read packages held by an `ItemManager` at owner `+0xD8`. This
page records where the client creates package records, which keys and
capacities it accepts, how a slot refers to a slot of another package and what
the second package tree at manager `+0x14` holds.

The manager getter, the package find, the slot lookup and the Lua item
contracts are in the
[scheduler and item contracts](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/scheduler-item-native-contract.md#item-packages)
and the
[item native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/item-native-contract.md).
Packet receipt, publication order and dirty slots are in
[retainer item storage](../net/retainer-item-storage.md#refresh-and-packet-ordering)
and
[player trade item publication](../net/player-trade-item-publication.md).

Labels: STATIC means read from instructions or data in the pinned executable.
INFERRED means a consequence or a name that the cited instructions do not state.

## Inputs

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, 1.23b `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000`. Addresses below are VAs |
| Native tools | ghidra-cli 0.2.2 decompile and references, zword instruction rows. Constant dwords are file reads at the stated VA |

A reference census below is the reference list of the analyzed program. It does
not cover a computed call.

## Manager and package records

STATIC. The manager constructor `0x006F5100` builds two maps keyed by a dword.
The map at manager `+0x08` is the one the chara natives search. The map at
`+0x14` is called the staged map here. Manager `+0x64` holds the staged package
of the current update and `+0x68` the update mode byte, both reset or set by
`0x006DD8C0` when an update starts.

STATIC. The package constructor `0x006EF0D0` stores the owner control at `+0`,
the key at `+4`, the capacity at `+8` and an actor dword at `+0x0C`, sizes the
slot vector at `+0x10` to the capacity with null entries (vector begin `+0x14`,
end `+0x18`) and zeroes the bytes `+0x20` and `+0x21`. The later use of the actor
dword is in
[received package keys](../net/player-trade-item-publication.md#received-package-keys).

A package enters either map through the map subscript `0x00725DD0`. Its
references are the following three functions.

| Function | Map | What it installs |
|---|---|---|
| `0x006F41A0`, the package start of an update | staged, `+0x14` | A new package from `0x006EF0D0` (`0x006F426E`, `0x006F4387`) or a copy from `0x006EF160` (`0x006F4411`) |
| `0x006F19D0`, from the virtual item body `0x00702A20` | `+0x08` | A new package with key `0xFF`, with byte `+0x21` set to 1 |
| `0x006F7880`, publication | `+0x08` | Each staged package, with byte `+0x21` set to 1 |

### Package start

STATIC. `0x006F41A0` takes the key from byte `+6` of the decoded record, zero
extended, and the capacity from the u16 at `+4`. No instruction in it compares
the key with a list of admitted keys or bounds the capacity.

| State for the key | Result |
|---|---|
| Not in `+0x08` | A new package is built and stored in the staged map. The staged map is not searched first |
| In `+0x08` and in the staged map | The staged package becomes current |
| In `+0x08` only, mode 2 | A new package is built. Old occupied slots are marked dirty (`0x006F40E0`) |
| In `+0x08` only, another mode | The committed package is copied and the copy gets byte `+0x21` 0 |

In the three rows where the key is in `+0x08`, a capacity that differs from the
record is changed by `0x006EF2D0`. Growth appends null slots. A shrink is
refused, and the capacity left unchanged, when any slot at or past the new
capacity is occupied.

The copy constructor `0x006EF160` copies each occupied slot wrapper through
`0x006E0AA0`, including the link fields described below.

`0x006F7880` inserts a staged package whose key is new, replaces and destroys
the committed package whose key exists, and then clears the staged map. It does
not remove a committed key that the update did not name.

### Removal

STATIC. `0x006F9040` compares the current trade peer identity, read through
`0x00714270`
([callback receivers](../net/player-trade-item-publication.md#callback-receivers-and-stack)),
with the identity that its second argument points to. On a match it erases key
`0xFC` from both maps of the manager that `0x00758E70` returns for the control at
`+0x0C` of the world context object (`0x006F90B8`, `0x006F90C5`). It then erases every package of its own
manager from both maps (`0x006F90FE`, `0x006F8F40`, `0x006F8E40`).

## Keys and capacities

The dwords from `0x00FE0508` hold `0xFF`, `0xFE`, `0xFD` and `0xFC`. The dword
at `0x00FE052C` is `0x23` and the dword at `0x00FE0530` is 4. A Lua package
number is the key plus 1.

| Key | Lua number | Capacity set by | Client scan bound | Source of the package |
|---|---:|---|---:|---|
| `0xFF` | 256 | Client, `0x20` | none | Virtual item creation |
| `0xFE` | 255 | Package start record | `0x23` | Package start record, including key `0xF9` rewritten by the [decoder](examine-equipment.md#remote-gear-cache-and-publication) |
| `0xFD` | 254 | Package start record | 4 | Package start record |
| `0xFC` | 253 | Package start record | 4 | Package start record with key `0xFD` rewritten by the [trade route](../net/player-trade-item-publication.md#received-package-keys) |

The registration and yield of the creation native are in the
[virtual item creation contract](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/chara-world-native-contract.md#virtual-item-creation).

STATIC. The `0xFF` capacity is the dword at `0x0134B788`, which the initializer
`0x00F17F90` loads from `0x00FD87C0`, value `0x20`. `0x00702A20` creates the
package only when `0x006E5BA0` finds none (`0x00702B69` to `0x00702BF7`). Each
virtual item takes the first null slot, found by `0x006DF900` at `0x00702C00`,
which returns -1 when none is free. That number is passed to the resume checker
and later to the slot setter `0x006EE0F0`.

INFERRED. A creation with all 32 slots occupied reaches the checked vector index
with -1 and raises `invalid vector<T> subscript`. It was not run.

STATIC. No package start path supplies a capacity of its own for `0xFE`, `0xFD`
or `0xFC`. Three natives scan fixed slot counts with no size test. `_isEquipping` (`0x00702280`,
loop `0x007022C0` to `0x007022F5`) and `_getEquippingSlot` (`0x00702330`) look up
slots 0 through `0x22` of key `0xFE` until a match. `_isTrading` (`0x00702120`)
looks up slots 0 through 3 of `0xFD` and then of `0xFC`. The slot lookup raises
the vector subscript error for an index at or past the capacity, and returns 0
for an absent package.

INFERRED. A scan that finds no earlier match throws when a present `0xFE` package
has fewer than 35 slots, or a present `0xFD` or `0xFC` package has fewer than 4.

The retail `0x0146` rows in
[`payload_samples.json`](https://github.com/XIVLegacy/xivl-captures/blob/49e41749e693c6ed06b29b4694b4ddc3baad42a2/derived/payload_samples.json)
give capacity 35 for `0xFE` (6 of 60 rows), as does the
[ordinary gear change](equipment-soulstones.md#ordinary-gear-changes) capture. No
row of that sample set names `0xFD` or `0xFC`.

`0x00577F40` searches key 99, the dword at `0x00FA6F10`, for the item with
catalog id `0xF4241` (1000001) and returns its stack count. Its loop bound is
capacity minus the null slot count. It therefore reads only that many slots from
index 0, and returns 0 for a matching item at a higher index.

## Slot wrappers and links

STATIC. Each occupied entry of the slot vector points to a `0x14` byte wrapper.

| Wrapper offset | Direct item, `0x006E0A30` | Link, `0x006DF820` |
|---|---|---|
| `+0x00` | Holding package | Holding package |
| `+0x04` | Slot index | Slot index |
| `+0x08` | Item record | 0 |
| `+0x0C` | -1 | Source package key |
| `+0x10` | -1 | Source slot index |

The setter `0x006EE0F0` frees the old wrapper and item of a slot, builds a direct
wrapper and stores the wrapper address at item `+0x08`.

### Who writes a link

STATIC. `0x006DF820` has one caller, `0x006EE2E0`. `0x006EE2E0` has two call
sites, both in `0x006F46C0` (`0x006F4750`, `0x006F47E0`), and `0x006F46C0` is
called by the link update command `0x0089B2D0`. It writes into the staged package
at manager `+0x64` and only when that package's key is `0xFD` or `0xFE`. Each six
byte entry gives the destination slot u16 at `+0`, the source slot u16 at `+2`
and the source package u8 at `+4`, all zero extended (`0x006F47CB` to
`0x006F47D7`). The `0xFD` branch marks the destination dirty and the `0xFE`
branch does not. The wire variants are in the
[incoming package operations](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/bazaar-native-wire-contract.md#incoming-package-operations-and-publication).

The source fields are not validated at installation. A value from a link entry
cannot equal -1, so the reader follows every installed link.

### How a link is read

STATIC. `0x006EE3E0` returns wrapper `+0x08` when it is not 0. Otherwise, when
neither `+0x0C` nor `+0x10` is -1, it calls itself with that key and slot on the
same map. `0x006EE480` does the same on the staged map. The recursion has no
depth limit and no cycle test. A source package that is absent gives 0, an empty
source slot gives 0 and a source slot at or past the capacity raises the vector
subscript error.

A link names a position and not an item. Replacing or clearing the source slot
leaves the link in place, and a later lookup returns whatever the source position
holds then. Clearing the linking slot with `0x006EE220` frees the wrapper and so
removes the link.

### What a linked item reports

STATIC. A lookup through a link returns the source record, whose `+0x08` is the
source wrapper. The control builder `0x006E2770` takes the owner, key and slot
from that wrapper. An `ItemBase` obtained through `_getEquippingItem` or
`_getTradingItem` on a linked slot therefore carries the source package and
source slot, not `0xFE` or `0xFD`. `_isEquipping`, `_getEquippingSlot` and
`_isTrading` compare record pointers, so they recognize the same item whether it
is reached through the source slot or the link.

## The staged map and the ItemBase variant byte

STATIC. Both item control builders, `0x006E2770` and `0x006E2970`, set
`ItemBase` `+0x70` to 1 when byte `+0x21` of the wrapper's package is 0, and to 0
otherwise. That byte is 0 from construction or copy until publication, or until
`0x006F19D0` for the `0xFF` package. A value of 1 therefore means that the
control was built from a staged package, and lookups with it use `0x006EE480` on
manager `+0x14`.

One traced route produces such a control. The full item update `0x006F4490`
queues a load request that keeps the current staged package (`0x006F45CD`,
`0x006E0F20`). The completion callback `0x006F7A60` installs the item into that
package (`0x006F7B89`, `0x006F7C3F`) and then calls `0x006F7800`. Where that
function initializes the item, `_onInit` is dispatched by `0x006F7000` with a
control from `0x006E2970` while the package is still staged. The order of loads
and publication is in
[order of construction and destruction](item-modifier-work.md#order-of-construction-and-destruction).

### What `_getPackage` returns

STATIC. `_getPackage` (`0x00701A30`) pushes nil when the receiver key is `0xFF`.
Otherwise it looks the record up in the map selected by `+0x70`
(`0x00701A6F` to `0x00701A7F`), follows record `+0x08` to the wrapper and the
wrapper to its package, and pushes package key plus 1 (`0x0078BCA0`). The result
is the key of the package that physically holds the item, from either map. It
does not apply the `-1` substitution that the update callback makes for package
byte `+0x20`
([examine equipment](examine-equipment.md#remote-gear-cache-and-publication)).

### Which lookups use which map

STATIC. The twelve `ItemBase` callbacks of the
[item reference contract](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/item-native-contract.md#item-reference-and-lookup)
select the map by `+0x70`. `_getItem`, `_getExtendedTemporaryItem`,
`_getEquippingItem`, `_getTradingItem` and the package capacity, free space and
presence natives (`0x00702740`, `0x007027E0`, `0x00702880`) search only the
committed map.

A link is resolved inside one map. The staged map holds only packages named by
package starts since the last publication, so a staged `0xFE` link to a bag that
has no staged package resolves to 0 through `0x006EE480`.

INFERRED. After publication the staged map is empty, so a lookup through a
control that still has `+0x70` equal to 1 returns 0. No script that keeps such a
control was observed. The handling of a 0 record by each native is in the
[item native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/item-native-contract.md#item-reference-and-lookup).

## Not established

- The capacities that retail sent for `0xFD` and `0xFC`.
- The names and roles of keys beyond what the cited natives do with them.
- Whether a retail update linked a `0xFE` slot to a bag, or sent direct records.
- Whether any installed script calls `_getPackage`, an equipment scan or another
  item native from an item `_onInit` while its package is staged.
- Whether a link chain or cycle can arise from retail server output.
- The behavior when two virtual item creations are pending at once. Each reads
  the first free slot before its item is installed.
- The effect of a second package start for a key that has no committed package,
  on item requests already queued for the first staged package.
- Every consumer of package byte `+0x20` and of the actor dword at `+0x0C`.
- Run-time behavior. No client was run.
