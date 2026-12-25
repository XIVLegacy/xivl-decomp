# Actor work property stream (Map 0x0137)

This page records the byte grammar that the retail actor work parser applies to
the application payload of clientbound `0x0137`, what it does with a property
it does not know, and what each scalar writer does with a value width.

[SyncWriter property handlers](sync-writer.md) owns handler registration and
the typed callbacks. [Actor work completion targets](actor-work-completion-targets.md)
owns the record processor, actor state and Lua notification.
[Work request queue](work-request-queue.md) owns the requests the client sends
back. [Receiver dispatch](actorimpl-receiver-dispatch.md#native-0x0137-syncmemory-route)
and [combat result admission](combat-result-element.md#admission) own the route
and the element gate.

## Identity and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, build `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Tools | `ghidra` CLI disassembly. The cited vtable cells and tag bytes were read from the file-backed PE sections with Python |

All addresses are VAs. STATIC is read from instructions or data. INFERRED is an
interpretation. MEASURED is counted from a tracked capture-derived file. This
was static analysis, without client execution.

## Payload

STATIC. Offsets are from the application payload, after the 16-byte message
header.

| Offset | Width | Field |
|---:|---:|---|
| `+0x00` | u8 | Stream length `N` |
| `+0x01` | `N` bytes | Stream |

`0x00759ED0` reads `N` as an unsigned byte at `0x00759EFA` and passes
`(payload+1, N)` to the receiver constructor `0x0089F4C0`, which copies the
`N` bytes. The wrapper does not take the packet size, so it does not compare
`N` with it. Bytes after the stream are not part of the copy.

## Stream records

The parser `0x00775180` reads one tag byte at a cursor that starts at 0 and
continues while the cursor is below `N`, unsigned (`0x0077567F..0x00775683`).
An empty stream skips the loop. The three band bytes are `0x60` at
`0x00FE059B`, `0x82` at `0x00FE05A0` and `0xA4` at `0x00FE05A1`.

| Tag `t` | Record | Bytes after the tag |
|---|---|---|
| `0x00..0x5F` | Property with value width `t` | 4-byte property hash, then `t` value bytes |
| `0x60..0x81` | Target, then the client requests it | `t - 0x60` target bytes |
| `0x82..0xA3` | Completion target | `t - 0x82` target bytes |
| `0xA4..0xFF` | Target, then the client requests it | `t - 0xA4` target bytes |

Target bytes carry no terminator. They go to the target decoder `0x00CCAC60`
with that length.

### Property record

STATIC. The hash is read little-endian through `0x006BF0B0`, which reverses
the four bytes only when the dword at `0x0134B368` is positive. That dword has
no file backing and the reader stores -1 when it finds 0. The parser looks the
hash up in the context map at `+0x0C` with `0x0071D420`.

- A hash that is not in the map is skipped. The cursor advances by `t`
  (`0x007755F4..0x007755F8`, `0x00775674..0x00775677`) and parsing continues.
  No writer is called and the property is not added to the applied list.
- A found hash calls slot 1 of the writer at map node `+0x10` with three
  arguments: a pointer to the value, `t` zero-extended to 16 bits and the
  address of context `+0x08` (`0x007755FA..0x00775652`). The writer pointer
  then goes into the applied list (`0x0077566F`).

So an unknown property does not desynchronize the stream, and the value width
is what frames each record.

### Target records and the applied list

STATIC. Each target record stores the current applied-list count together with
the target (`0x007765B0`). After the loop the parser calls the record processor
`0x00774220` once per record, in stream order. Each call takes the previous
record's count and the record, so a target covers the known properties applied
since the target before it (`0x007756B5..0x00775713`).

When known properties remain after the last record, which includes a stream
with no target, the parser builds one more record from the target global at
`0x0134BB08` with both record flags zero and processes it
(`0x0077572A..0x0077578B`). With no applied property left over, no extra record
is built. The global is built from
[`/__continue`](actor-work-apply-order.md#continuation-key-of-an-actor).

All property values are applied during the loop, before any record is
processed. That apply stages the value in the writer.
[Apply order and readiness](actor-work-apply-order.md) records when it reaches
the work storage.

The record flags are completion byte `+0xB4` and callback byte `+0xB5`. Bands
`0x60..0x81` and `0xA4..0xFF` set both to 0 and call the request sender
`0x00767C00` at `0x00775531`. Band `0x82..0xA3` sets completion 1 and callback
1, except for the initialization case that the
[completion page](actor-work-completion-targets.md#actor-state-and-updater)
describes.

### Out-of-range input

STATIC. The parser does not check that a whole record fits in `N`.

| Condition | What the parser does |
|---|---|
| Cursor at or past `N` when a hash is about to be read | Calls `0x009D22B4` (`0x00775598..0x007755A5`) |
| Cursor at or past `N` when a value pointer is about to be formed, including a zero-width property that ends the stream | Calls `0x009D22B4` (`0x0077562A..0x00775635`) |
| Cursor at or past `N` when a target pointer is about to be formed, including a zero-length target that ends the stream | Calls `0x009D22B4` (`0x007752B2..0x007752BF`, `0x0077547E..0x0077548B`) |
| Hash, value or target that starts below `N` and runs past it | No check. The read continues past the copied stream |

`0x009D22B4` passes five zero arguments to `0x009D2290`. STATIC: it reaches
`TerminateProcess` with exit code `0xC000000D` when its handler cell decodes
to null. INFERRED: the cell is null and the call does not return
([`0x009D22B4`](../script/native-argument-failure-routes.md#0x009d22b4)). A server must therefore keep every record inside
`N`.

## Writer apply and width

STATIC. The scalar writers share slot 1 `0x00D30C70`, which increments the
counter at writer `+0x0C` and jumps to slot 6. Slot 6 receives the value
pointer and the width. None of the slot-6 bodies below compares the width with
the size of its type. "Swap" is a byte reversal applied when the writer byte
at `+0x0E` is nonzero. INFERRED: that byte is 0 in every writer, so no swap
arm is taken ([Writer byte +0x0E](sync-writer-classes.md#writer-byte-0x0e)).

| Writer | Slot 6 | Bytes read | Stored | Swap |
|---|---|---|---|---|
| Boolean | `0x00D2F8B0` | 1 | `+0x11`, 1 when the byte is nonzero | none |
| Integer8 | `0x00D2F8E0` | 1 | `+0x10` | none |
| Integer16 | `0x00D2F910` | width | from `+0x10` | 2 bytes |
| Integer24 | `0x00D2F970` | 3 | `+0x10..+0x12` | none |
| Integer32 | `0x00D2F9B0` | width | from `+0x10` | 4 bytes |
| Float | `0x00D2FA20` | width | from `+0x10` | 4 bytes |
| IndividualIndex | `0x00D2FA90` | width | from `+0x10` | 8 bytes |
| String | `0x00D30550` | width | vector at `+0x10` resized to width | none |

The copy is `0x009D4600(writer+0x10, value, width)`.

- A width below the type size overwrites only the low bytes. The other bytes
  keep their earlier content.
- A width above the type size writes past the typed storage of the writer.
- Boolean, Integer8 and Integer24 read their fixed size whatever the width
  says. The cursor still advances by the width.
- A String width of 0 reaches the empty-vector call to `0x009D22B4`
  ([String value apply](sync-writer.md#string-value-apply-and-lua-read)).

STATIC. The slot-6 cells of the Array, ActorArray, Actor and
endian-adjusting array writers are listed in
[Writer interface and vtables](sync-writer-classes.md#writer-interface-and-vtables).
The ArrayPartial slot 6 is a bare `ret 0xC`, and the shared-work vtable has
no slot 6.

A server must send each property with the width of its registered type. Arrays
of 94 bytes or more are the exception and arrive in
[pages](actor-work-apply-order.md#paged-arrays).

## Retail observations

MEASURED. `xivl-captures:derived/payload_samples.json` at commit
`49e41749e693c6ed06b29b4694b4ddc3baad42a2` (SHA-256
`2f790fb4045b0772d049a8b4957f67fd530b4b7bb89967e0e08ccee94b3134e6`), key
`samples.s2c.0x0137`, holds 60 retained samples. Every sample has 136
application bytes. `N` runs from 13 to 114 and all bytes after the stream are
zero. All 60 streams parse to exactly `N` with the grammar above. The property
widths are 1, 2, 4, 11 and 95. The target tags are in the `0x82` and `0xA4`
bands. Their target bytes are zero in this file, so the samples do not show
which targets a retail server named. No retained sample ends with a property
record.

## Not established

- Whether a retail server sent a property hash that the client did not
  register.

## Reproduction

```text
ghidra disasm 0x00759ED0 -n 40
ghidra disasm 0x00775180 -n 420
ghidra disasm 0x006BF0B0 -n 30
ghidra disasm 0x00D2F8B0 -n 25
ghidra disasm 0x00D2F910 -n 34
ghidra disasm 0x00D2FA90 -n 34
ghidra disasm 0x00D30550 -n 34
```

Read slot 6 of each writer vtable from VA `0x011101CC` through `0x01110358`
(`config/ffxivgame.rtti.json` names them) and the band bytes at `0x00FE059B`,
`0x00FE05A0` and `0x00FE05A1`.
