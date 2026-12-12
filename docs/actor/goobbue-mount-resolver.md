# Goobbue mount appearance resolver

The pinned client's native mount resolver receives a family and grade, but
does not use the grade to select a Goobbue model. This is a retail-client
selection limit, not an absence of other `m048` model assets.

At `0x0065E040` (RVA `0x0025E040`), the resolver reads the family and
selects a table pointer. The branch at `0x0065E068` enters the grade-key
search only for family 0. Any nonzero family proceeds with the first table
record. The Goobbue family-1 table at `0x00FC0CA8` contains one record,
`(grade=0, model=48, A=0, B=2, C=0)`, followed by a sentinel with grade
`0xFFFFFFFF`. Its packed graphic is 2048. A supplied family-1 grade of 2
therefore cannot select a second retail Goobbue record through this
resolver; it selects the same first record.

A separate numeric-return helper at `0x007055E0` first tests receiver byte
`+0x15D`. When nonzero, it zero-extends that byte into a stack dword and
passes its address to `0x00584F70` (`0x007055E1`-`0x00705602`). When
`+0x15D` is zero, it tests receiver byte `+0x15F` against `1`; equality
passes the address of a stack dword containing `0x101` to `0x00584F70`
(`0x0070560B`-`0x0070562D`), while the other branch
calls `0x00748920` (`0x00705636`-`0x0070563B`). These instructions do not
map a `+0x15F` value of 2 to `0x102`, identify the latter call's return
semantics, or change the separate model resolver's table.

A static trace follows opcode `0x01A0` grade through actor
and scene fields into this resolver, and identifies `m048/e001`
and `e002` models sharing a skeleton and bone palette. Those facts support
a possible alternate model asset but not a stock grade-to-asset mapping.
No retail capture here proves a grade-2 Goobbue was displayed, and no
client hook, client-file edit, or runtime probe was performed.

The resolver branch and 20-byte table records were checked directly in
`ffxivgame.exe` (image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`).
The listed model resources and native branch establish the bounded asset
and grade observations; they do not establish a runtime model swap.

## Resolved carrier association

STATIC. Let `R` denote the source character and `M` the separately created carrier.
`0x006667F0` reads family `R+0x2B9C` and grade `R+0x2BA0` and calls
`0x0065E040` at `0x0066688A`. It requests an actor through `0x007C9110`
with type `0x11` and ID argument `0xC0000000` at `0x006668CF`-`0x006668D7`.
Only a nonnull result reaches `0x006627E0` at `0x006668E9`. The following
copy installs the resolver's 29 dwords at `M+0x13C8`, then calls
`0x0065D730` at `0x00666901`. The fixed family-1 record supplies
the separate carrier's appearance.

`0x006627E0` stores `R+0x2B94=M` at `0x006627FC` and, for a nonnull `M`,
stores `M+0x2B98=R` at `0x0066281E`. It invokes `M` virtual slot `+0xC0`
with `R`, selector 0 and pointers to two zero four-float vectors
(`0x00662806`-`0x0066282E`). The call direction is carrier to source.
The joint meaning and local offset remain open.

The reciprocal getters check both sides. `0x00662880` returns `M` only
when it is nonnull and `M+0x2B98=R`. `0x0065E020` returns `R` only when
it is nonnull and `R+0x2B94=M`. A broken backlink returns null in either
direction. Replacement in `0x006667F0` first invokes the previous carrier's
virtual slot `+0xC4`, clears both links and submits that carrier to
`[R+0x118]` virtual slot `+0x08` (`0x00666832`-`0x0066686A`).
`0x00665FF0` performs the same detach, link clearing and owner call for
removal (`0x00665FF4`-`0x0066602E`). The timing of deallocation remains open.

To reproduce this association, disassemble `0x006667F0`, `0x006627E0`,
`0x00662880`, `0x0065E020` and `0x00665FF0` from the executable identified
above. Follow the nonnull creation branch and compare the two getter
predicates with the writes and removal order. The tracked primary
`CharaActor` table at `0x00FC0D34` places `0x00A60620` at slot 48
(`+0xC0`) and `0x00A603D0` at slot 49 (`+0xC4`), as indexed in
[`ffxivgame.vtable_slots.jsonl`](../../config/ffxivgame.vtable_slots.jsonl).
The constraint update at `0x00A5FF60` and the source's matrix accessor
`0x0065D480` are the next trace points.
Visible mounted pose selection, attachment evaluation order, carrier readiness
and a captured mounted frame remain open.
