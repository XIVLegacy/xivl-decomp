# Player trade item publication

The 1.23b executable dispatches `_onUpdateTradingItem(slot)` after publishing
dirty trade package slots. Both native leaves pass one Lua integer. The
package key selects the receiver: internal `0xFD` uses the committed package's
control, and internal `0xFC` looks up a character by the peer key held in the
trade context. A nonlocal received `0xFD` package can reach that `0xFC` lane
through a rewrite at the enclosing update's End.

## Received package keys

The [incoming package command family](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/bazaar-native-wire-contract.md#incoming-package-operations-and-publication)
frames `0x0146` PackageStart and its item records with `0x016D` Begin and
`0x016E` End. PackageStart reads a separate application actor dword at `+0`,
capacity u16 at `+4` and package byte at `+6` (`0x0076BC4C-0x0076BC62`,
`0x0076BC71`).

The batch actor key comes from the [dequeued sub-event source](combat-result-element.md#element-resolution).
`0x004E21E8` reads the source at record `+0x14`. When the key has all bits
in mask `0x5FF80000` set, `0x004E21EF-0x004E2205` replaces it with
`0x5FF80002` minus its low bit. `0x004E221D` passes that normalized key
by value as the first stack argument to `0x004DC690`, alongside the message
view. Its PackageStart, Begin and End cases pass the address of that key at
`[EBP+8]` to their wrappers (`0x004DD1CE`, `0x004DD30E`, `0x004DD31E`).
PackageStart and Begin additionally pass the application payload at view
`+0x10`. The wrappers use the separately supplied key for the batch
(`0x005763E3-0x00576404`, `0x00576455-0x00576485`,
`0x005764E5-0x0057651A`).

1. The PackageStart builder compares its decoded `+6` byte with `0xFD` and
   sets the per-batch `+5` flag on a match (`0x0075F889-0x0075F895`).
2. After enqueuing End, `0x0076BB00` compares the current batch actor key with
   local character identity from `0x0057AB60` (`0x0076BB35-0x0076BB83`). Only
   a nonlocal key reaches `0x007649A0`, which requires that `+5` flag before
   calling the command-list walk `0x0077BAD0`.
3. For each command, the walker ORs the return from `0x0089B450`. That leaf
   requires virtual `+0x1C` to return true before taking the decoded payload
   pointer from `+0x20`. The PackageStart vtable at `0x01057130` maps those
   slots to constant true `0x00B73290` and object `+4` accessor `0x005B1A60`.
   The leaf rewrites that payload's `+6` from `0xFD` to `0xFC` and returns 1
   (`0x0089B46F-0x0089B487`). The constants are at `0x00FE0510` and
   `0x00FE0514`. The application actor dword is unchanged.
4. When any command was rewritten, End substitutes the local identity for the
   destination queue key (`0x0076BB85-0x0076BBA3`). It selects the queue with
   `0x0076BA10`, appends the completed batch through `0x00768B10`, and removes
   the active batch under its original key through `0x007840D0`
   (`0x0076BBB5-0x0076BBF0`). Without a rewrite, the destination key stays
   the batch key established before the comparison.

PackageStart's execution leaf `0x0089B3F0` passes its character control and
decoded application payload to `0x006F41A0`. On the fresh and mode-2 replacement
routes that construct a package, `0x006EF0D0` stores that control at package
`+0`, the package key at `+4`, the capacity at `+8`, and the application actor
dword at `+0x0C` (`0x006F4245-0x006F426E`, `0x006F4359-0x006F4387`,
`0x006EF103-0x006EF117`). The clone route preserves the stored actor dword
(`0x006EF1A1-0x006EF1A4`). The batch actor key selects the destination queue
above, while package `+0x0C` provides a separate input to the peer callback.

## Dirty slot publication

`0x007034E0` walks the package-keyed dirty sets at ItemManager `+0x6C` and
looks up each package in the committed map at `+8`. Missing entries and null
package pointers skip callback dispatch (`0x00703534-0x0070358D`). Its callers
`0x007036E0` and `0x00703700`'s immediate End path both call `0x006F7880`
before `0x007034E0` (`0x007036E9-0x007036F1`, `0x007037BB-0x007037C3`).
End reaches `0x00703700` through `0x0089B5F0`. Full item updates set
ItemManager byte `+0x61` (`0x006F4691`, `0x006F4697`). If that byte is set,
End queues an `0x00FD556C` terminator through `0x006F1B70`
(`0x00703725-0x00703789`, `0x00714345`). The
[shared deferred-load path](../script/equipment-soulstones.md#ordinary-gear-changes)
checks pending loads and the head terminator, consumes it, and calls the
ItemManager load-finished slot (`0x006EFA67-0x006EFB5C`). Cell `0x00FD761C`
selects `0x007036E0`. Receiving End can therefore precede dispatch.

The following writes insert the zero-based affected slot into the package's
dirty set via `0x007213F0`.

| Operation | Slot source and insert |
|---|---|
| Full item update `0x0148`-`0x014C` | Record `+0x10` u16 becomes decoded `+0x14` (`0x0076B7AE-0x0076B7B2`). The item writer records that slot at `0x006F4638-0x006F4651`. |
| Clear `0x0152`-`0x0156` | For a current package other than `0xFE`, clear the indexed slot with `0x006EE220`, then insert that same decoded u16 index (`0x006F480C-0x006F4818`, `0x006F48AA-0x006F48E5`). The `0xFE` route clears without this dirty insertion (`0x006F481A-0x006F486D`). |
| Link `0x014D`-`0x0151` in current package `0xFD` | The one-record form reads destination u16, source index u16 and source package u8 at `+0/+2/+4` (`0x00768D35-0x00768D54`). The `0xFD` branch writes the link and marks its destination dirty (`0x006F4736-0x006F476A`). `0x006F46C0` gates this branch on `0xFD`, with a separate `0xFE` branch and no `0xFC` branch. |
| Mode-2 replacement | `0x006F40E0` inserts an old slot if its wrapper is present and has either a direct item pointer at `+8` or both stored link fields `+0x0C/+0x10` unequal to `-1` (`0x006F43E1`, `0x006F4158-0x006F417D`). This test does not follow the link. A fresh empty package supplies no old indices. |

Internal `0xFD` goes directly to `0x007030D0` (`0x0070359D-0x007035BE`).
Internal `0xFC` first runs `0x006EE550` and then `0x00703280`
(`0x007035E3-0x00703624`). The former checks the dirty index against the
replacement vector at package `+0x14/+0x18`. A null vector or invalid index
reaches `0x006EE62E -> 0x005CF390`. A valid empty slot is distinct from a
missing vector or invalid index. The committed dirty sets are cleared after
the walk (`0x00703699-0x007036B3`).

## Callback receivers and stack

Both leaves invoke the literal `_onUpdateTradingItem` through
[`0x00CC7A90`](../event/event-base-callback-arguments.md#operator-vector).
Each admitted dirty index produces one request. The integer helper `0x0078BCE0`
adds 1 to the dirty key before `0x00585020` appends its operator to the
argument vector. The receiver is passed separately. No package, item,
quantity or actor argument is appended.

| Leaf | Receiver | Integer, literal and request locators |
|---|---|---|
| `0x007030D0` (`0xFD`) | The control at committed package `+0`, loaded at `0x00703111-0x0070311A`. | `0x007031C7-0x007031E1`, `0x007031ED` (`0x00FD49E0`), `0x0070321C` |
| `0x00703280` (`0xFC`) | A control resolved by `0x00CC7A50` from the peer key, cast to `CharaBase` and admitted when its `+0x5C` byte is nonzero (`0x00703347-0x00703370`). Missing lookup skips dispatch. | `0x00703413-0x0070342D`, `0x00703438` (`0x00FD49F8`), `0x0070346A` |

The `0xFC` leaf gets the current context with `0x00CC7510` and calls
`0x00759410` on the pointer loaded from context object's `+0x124` before
checking for dirty slots (`0x007032B6-0x007032D0`). The writer moves current
`+4` to previous `+8`, then computes capacity minus the null slot count from
`0x006E5A90`. It uses package `+0x0C` as current when that difference is nonzero
and otherwise writes `0xE0000000` from `0x0130C778`
(`0x00759435-0x00759463`, `0x0075948C-0x00759491`). The callback reads current
via `0x00714270` and reads previous via `0x007142C0` only when current is the
sentinel. Both sentinel or no dirty slots suppress the request
(`0x007032DC-0x0070333A`).

## Offered quantity

The [stock offer UI](https://github.com/XIVLegacy/xivl-client-scripts/blob/48b39ae298deb3265d10d30acf8ddb898e3c9140/docs/player-trade-lifecycle.md#local-offer-editing)
polls the user's `chosenStack` in the operation-3 request. Later the stock
widget updates from `_getTradingItem` and displays the second result of
[`_isTrading`](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/item-native-contract.md#equipment-and-trade-queries).
`_isTrading` searches the four slots of `0xFD` then `0xFC` for the resolved
item pointer. On a match, it reads the item dword at `+0x1C`
(`0x007021BF`, `0x0070223E`). For a full incoming item record, wire `+0x1C`
becomes decoded `+0x0C` (`0x0076B7A2-0x0076B7A5`). The item creation call
passes it separately from decoded `+8`, and the constructor writes it to
item `+0x1C`, separately from the ordinary stack dword at item `+0x18`
(`0x006F4557`, `0x006F457D-0x006F4589`, `0x006EF520 -> 0x006DF580`,
`0x006DF5D0-0x006DF5D7`).

A local link record has no quantity field. The link writer stores the source
package and index, and the slot reader follows them when there is no direct
item pointer (`0x006EE2E0 -> 0x006DF820`, `0x006EE449-0x006EE465`). The
selected `chosenStack`, the synchronized quantity field, and the callback's
slot number are separate values. This trace stops at the native publication
edges. The retail server's source-stack update order, selected packet variant
for an ordinary offer, and settlement remain open.

## Executable identity

`ffxivgame.exe`, build `2012.09.19.0001`, image base `0x00400000`,
15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Function and data locators above are virtual addresses. The native paths
were checked with `llvm-objdump -d --x86-asm-syntax=intel` on bounded address
ranges. Constants, vtable cells and callback literals were read from the PE
sections at their declared virtual addresses. The observations are static
behavior of this build.
