# Repeated SetMap and the layout loading byte

A SetMap `0x0005` that names the region already held can stage no layout. It
does so only while one byte on the layout element is clear. This page records
that early return, who sets and clears the byte, the two client `0x0007`
emitters around it, and what remains unproved for a seamless map crossing.

## Tiers

| Tier | Meaning |
| --- | --- |
| STATIC | Read from instructions or data at a cited address |
| INFERRED | A consequence of cited facts. The unproved link is stated |
| UNKNOWN | No evidence closes the question |

## Input and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Rows were read with `ghidra disasm` on Ghidra 12.1.4. The
project holds no instructions for the `0x0059CED0` arm and some other ranges,
so those were read with LLVM objdump 21.0.0 (`objdump -d
--x86-asm-syntax=intel`). Table cells were read from the file-backed PE
sections.

Direct call sites below come from a scan of `.text` for `E8` relative calls
that resolve to the target. `ghidra x-ref` listed only some of the sites for
`0x00586F40` and `0x00586FB0`.

## Layout element

The dispatcher arm `0x004DCBF7` takes the pointer at dispatcher object
`+0x4E0` and calls its slot 9 for opcodes `0x0005`, `0x000D`, and `0x0010`.
`0x0059CED0` is in slot 9 of the MapLayoutElement table `0x00FAAD88`, at cell
`0x00FAADAC`. The constructor `0x0059EE50` stores that table. The getter
`0x004D7390` returns the `+0x4E0` field of its receiver.
[Map loading state and writers](../event/airship-scene-sequence.md#map-loading-state-and-writers)
gives the construction chain from the factory callback to that field of the
element container. It also records the `+0xB9` writers, including the store at
`0x0059CF66` in the staging branch below and the reset `0x0059C8F0`.
[Reset inputs](../event/airship-scene-sequence.md#reset-inputs) records the
same container as the receiver of the main command dispatcher `0x004DC690`.
This page calls the element L.

## STATIC: repeated SetMap

The `0x0005` arm of `0x0059CED0` starts at `0x0059CEF9`. R is the u32 at
application `+0x00`.

1. It stores application `+0x04` at L `+0x98` and calls `0x00560FC0` with the
   byte at application `+0x08`, raised to at least 1.
2. If R is zero it stores 1 in byte L `+0xBA` and returns.
3. It calls `0x00586F40` with R OR `0x400` (`0x0059CF36`).
4. At `0x0059CF3E..0x0059CF4D`, if byte L `+0xBC` is zero and dword L `+0x94`
   equals R, it jumps to `0x0059CF72` and returns.
5. Otherwise it calls `0x00586F40` with `0x4FF`, stores R at L `+0xAC`, and
   stores 1 in bytes L `+0xB9` and `+0xBA`.

The early return therefore stages nothing at `+0xAC` and sets neither
`+0xB9` nor `+0xBA`. Steps 1 and 3 still run.

## STATIC: who sets +0xBC

The CharaElement `0x00E2` arm stores 1 at `0x0058CDC3` through `0x004D7390`.
It does so for every case except a self actor with selector `0x15` or `0x16`.
A non-self actor also reaches the store. The
[selector page](e2-selector-state.md#conditional-effects) owns that arm.

## STATIC: who clears +0xBC

| Store of zero | Routine |
| --- | --- |
| `0x0059E4BA` | The consumer `0x0059E3C0`, on both of its branches |
| `0x0058A759` | Stage 15 of the arrival tick `0x0058A090`, for the local element |
| `0x0059C935` | A field reset at `0x0059C8F0` that also zeroes `+0x94`. Its direct callers are `0x004DAFA2`, inside `0x004DAF00`, and `0x0059EAB4` |
| `0x0059D11A` | `0x0059D0D0`, which also zeroes `+0x94`. Its direct callers are `0x006AF403` and `0x006B24D2` |
| `0x0059EF19` | The constructor |

The `0x000E` dispatcher arm at `0x004DCC65` calls `0x004DAF00` at
`0x004DCC73`, and the `0x0011` arm calls it at `0x004DCCA0`. The call sites
`0x004DB5D5`, `0x004DB657`, and `0x004DB676` are three arms of `0x004DB5B0`,
slot 1 of the dialog event at container `+0x49C`. They serve values 2, 1, and 0
of its second argument byte. With a non-null phase controller pointer at
container `+0x4BC`, they request phases `0x18`, `0x0A`, and `0x0B`. The
[dialog callback arms](zone-link-loss-error.md#button-handler-and-the-screen-after-it)
record these effects.
[Reset inputs](../event/airship-scene-sequence.md#reset-inputs) traces the
message-dialog producer chain into the callback and reads that byte from
message metadata, apart from the dialog result.

At `0x004DAF91` the reset routine `0x004DAF00` loads the receiver of
`0x0059C8F0` from container `+0x4E0`, and it calls at `0x004DAFA2` when that
pointer is not null. Reset
inputs records the same call. That the receiver on the `0x0059EAB4` path and
the receivers of `0x0059D0D0` are the layout element is INFERRED from the
shared field offsets. No producer of a particular `0x000E` or `0x0011`
record is identified. Whether a dialog completes at a map change, and the
conditions for the `0x0059EAB4` and `0x0059D0D0` calls, are not traced.

The consumer takes a region as its first stack argument. When it is nonzero it
writes it to L `+0x94`. A zero region leaves `+0x94` unchanged. Both branches
reach the `+0xBC` store.

The consumer has three direct call sites: `0x0059E6F7` in `0x0059E6D0`,
`0x006A7970`, and `0x006B0A34`. The contexts of the last two are not traced.
`0x0059E6D0` passes L `+0xAC` as the region. Its one direct caller is
`0x0058A383` in stage 6 of the arrival tick. Stage 6, at `0x0058A345`, reaches
it only for the local element, only when the arrival type at element `+0xE4`
is 1 or the zoning flag at `+0xE6` is 1 (`0x0058A35C..0x0058A36C`), and only
after `0x0059C960` returns true.

Stage 15 stores zero for the local element without testing the type. The
[arrival stage table](../actor/animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
owns the stages and their waits. The tick runs stages for types 1 to 10 and 15
to 24.

### Writer search limits

Two searches support the setter and clear rows.

- A byte scan of `.text` from `0x0055C000` to `0x00600000` for the byte store
  forms `C6 /0` and `88 /r` with a 32-bit displacement of `0xBC` and no SIB
  byte. Its hits are the set and the five zero stores above.
- For each direct call of the getter `0x004D7390` anywhere in `.text`, the 64
  bytes that follow were read. The only stores to `+0xBC` there are
  `0x0058CDC3` and `0x0058A759`.

Neither search covers other addressing forms, wider or overlapping stores,
block copies, indirect calls, a saved or inline-loaded layout pointer used
outside the scanned range, or runtime writes. The table is not a writer
census.

## INFERRED: effect on later SetMap records

After a self `0x00E2` sets the byte, the next SetMap stages even the same
region unless a clear runs first. An arrival that reaches stage 15 leaves the
byte clear. A self `0x00CE` of type 11 to 14 or above 24 starts no arrival
stage. Type 0 starts none when the flag is not 1. For the local element, which
`0x004D86B0` returns, a flag of 1 rewrites type 0 to 1, and that takes the
arrival arm. The
[receive case and arrival stages](../actor/animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
record this rewrite. A self type `0x16` leaves its case early. A record that
starts no arrival stage leads to none of the arrival clears, so the byte stays
set unless another writer or an earlier arrival clears it. The unproved links
are the writer search limits, the untraced consumer callers, and which reset
routes run at a map change. What a staged same-region load does when no arrival
reaches the consumer is UNKNOWN.

## STATIC: arrival records on the wire

Both emitters build a Map serverbound `0x0007` record of size `0x18`
(`xivl-client-structs:manifests/symbols.json#BCS-Y-0330`). The value below is
the application u32 at `+0x04`.

| Emitter | Gate and value | Direct call sites |
| --- | --- | --- |
| `0x00586F40` | Only while byte `0x01338D28` is zero. The caller supplies the value | `0x0058A160` arrival tick report. `0x0058CDB3` self `0x00E2`, `0x4FE`. `0x0058CF1C` self `0x00CF`, `0x4FD`. `0x0059CF36` and `0x0059CF58` SetMap, as above. `0x0059CF8E` and `0x0059CFA3` the `0x000D` arm |
| `0x00586FB0` | No test of that byte. The value is `0xFFFFFFFF` | `0x0058A778` stage 15, local element. `0x0058CE2A` self `0x00CE` of type `0x16` |

The tick report at `0x0058A110..0x0058A174` runs for the local element when
the stage, bits 1 to 5 of `+0xE8`, differs from dword `0x01270B8C`. Its value
is the stage, OR `0x100` when the type is 1, OR `0x200` when the flag is 1.

Stage 15 stores 1 in byte `0x01338D28` at `0x0058A730`. `ghidra x-ref` also
lists writes at `0x00565ABD`, which stores zero when its argument is 10, and at
`0x0058A806` in `0x0058A7F0`, which stores 1.

`xivl-captures:studies/seam-self-position-block/README.md` records which of
these records follow self position blocks. It holds no `0x4xx` value, although
the SetMap arm calls the gated emitter with one. The gate byte at those calls
was not observed, so the reason is UNKNOWN.

## Seam join

INFERRED. DeleteAllActors does not remove the self element.
[Elements deleted before the trim](../actor/current-area-master-list.md#elements-deleted-before-the-trim)
records that the `0x0007` loops keep a key that the guard accepts, which is
STATIC. That one accepted key is the self player key is INFERRED there.

Two joins are needed before the static routes describe a seamless crossing,
and neither is proved.

1. At the repeated self `0x00CA`, slot 2 of the implementation that the self
   element's holder contains returns true. The
   [rebuild gate](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/client-architecture.md#the-per-actor-rebuild-transaction-s2c-0x00ca-opens-only-0x00cc-closes-it)
   depends on it. A retained LuaActorImpl is one sufficient way. A NullActorImpl
   whose byte `+0x50` is set also returns true, and the
   [appearance admission trace](../resource/attribute-resource-and-scene-binding.md#appearance-admission-before-binding)
   records its setter. The
   [holder trace](../input/chara-selection-producers.md#selected-actor-implementation-handle-and-slot23)
   names routes that can replace the implementation. The timing of these routes
   at a map change is not traced.
2. When the seam SetMap arrives, L `+0x94` holds the incoming region and byte
   `+0xBC` is clear.

INFERRED. With the second join, a seam SetMap for the loaded region takes the
early return and stages no layout. With the first join, the closed gate drops
a self `0x00CE` that sits between that `0x00CA` and its `0x00CC` and whose
application `+0x04` is not `0xFFFFFFFF`, so it neither moves the actor nor
starts an arrival.

Neither a static read nor the capture study shows these values in client
memory. The camera at a seam and the layout streaming that follows are not
traced.
