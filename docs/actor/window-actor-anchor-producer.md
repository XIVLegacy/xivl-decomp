# WindowActor nameplate anchor producer

This note bounds the retail FFXIV 1.23b `WindowActor` path that produced the
captured local player's PrimaryLabel anchor. It does not identify a safe
correction seam.

## Binary and runtime specimen

- Image: `ffxivgame.exe`, image base `0x00400000`, SHA-256
  `9341F2B4567440B310A4D494F5CC5599CA334BA51C8042247317FF466492F2E9`.
- Capture:
  `primary-label-anchor-probe-downhill-complete-pid23884.bin`, SHA-256
  `5A24B2E2FD1A85CB6615588A8322A56323EB9A99BC7680E606B4A0DB07BDD3E7`.
  The preserved analysis set's `sha256.json` has SHA-256
  `50D40A65C7BA3914F785FC6C93F7845222B7CB6424902CD33E31EB7052473619`.
- The 20,009 ms run contained 43,166 core records, 1,199 joined placements,
  and 16,786 glyph calls, with no dropped records or pointer-read failures.
  The same `WindowActor` (`0x29800340`) and owner root (`0x29805AB0`) served
  every accepted sample.

The instruction observations were produced with the repository's Ghidra
`tools/ghidra_scripts/DumpFunctions.java` per-function disassembly export and
checked against the pinned PE. The operation and mode jump tables and literal
constants were independently decoded from the PE with a Python 3 standard-
library PE-section reader and Capstone 5.0.7. Capture counts and cadence came
from the preserved `analyze_primary_label_anchor.py`,
`analyze_primary_label_anchor_motion.py`, and
`inspect_anchor_transform_motion.py` outputs for the named specimen.

The runtime join observed the producer setter at `0x007F91CD`, the copy through
`0x00CA3E10`, and the accepted label consumer at return `0x00CA565E` from
`0x00CB9280`. The consumed four-float anchor equaled `WindowActor+0x190` in all
1,199 samples. `WindowActor+0x164` was zero in all accepted samples. During the
454-transition motion window, anchor Y and `+0x190` Y changed 454 times while
the actor-local Y changed 174 times and held 280 times. This proves that
`+0x190`, not actor-local Y, carried the per-Present label anchor motion in this
specimen. It does not identify which optional producer branch generated it.

## Construction and lifecycle

`WindowActor` construction at `0x007F95A0` installs vtable `0x00FF1CC4` and
initializes the following state:

| Offset | Size | Constructor value | Bounded meaning |
| --- | ---: | --- | --- |
| `+0x140` | `0x14` | empty string, trailing state `-2` | attachment-name selector used by the primary target path |
| `+0x180` | `0x10` | `(0,0,0,1)` | first retained target vector |
| `+0x190` | `0x10` | `(0,0,0,1)` | second retained/output vector copied to the global anchor |
| `+0x1AC` | `4` | `-1` | primary scene-actor registry key |
| `+0x1B0` | `4` | `-1` | optional secondary scene-actor registry key |
| `+0x1B8` | `4` | `0.0f` | previous selected-target-to-retained distance |
| `+0x1BC` | `4` | low ten bits cleared | producer option bits; inherited high bits are preserved |
| `+0x1C0` | `1` | low three bits cleared | initialization and deferred-state bits |

WindowActor vtable slot 157, `0x007FA2B0`, receives an operation, payload, and
payload size. The relevant branches first follow receiver `+0x1A0` to its
selected context and then context `+0x74`; they mutate that resolved owner
WindowActor, which is not necessarily the original receiver. The byte and
dword jump tables at `0x007FA950` and `0x007FA91C` resolve the writers exactly:

- operation `0x1B` replaces only the low ten bits of `+0x1BC` from payload
  `u32[0]` and clears `+0x1C0` bit `0x01`;
- operation `0x1C` writes `+0x1AC` from payload `u32[0]`; when the key changes,
  it sets `+0x1B8` to `99999.0f`;
- operation `0x1D` writes `+0x1B0` from payload `u32[0]`;
- operation `0x1E` first reads 16 payload bytes into a local record, then copies
  at most 15 bytes into `+0x140`, writes a NUL at byte 15, and restores the
  selector's trailing state to `-2` through `0x0061F4F0`;
- operation `0x29` sets `+0x1C0` bit `0x02`. Vtable slot 141 at `0x007F8C10`
  later queries the associated context through `0x008CDEA0`; on acceptance it
  emits operation `0x2A` and clears that bit.

Two DrawingToolContext dirty-bit paths produce part of this operation set.
Vtable slot 47 at `0x0055A5A0` writes a bounded selector into record `+0x388`
and sets record byte `+0x5A` bit `0x08`; the cached-record publisher at
`0x0054E890` submits that record as operation `0x1E` with length `0x10`.
Vtable slot 41 at `0x0055A650` sets record byte `+0x5B` bit `0x02`; the same
publisher submits operation `0x29` with no payload. The PrimaryLabel
constructor at `0x006A34B0` is only statically joined to DrawingToolContext
slot 49 at `0x0055A620`, which marks record byte `+0x5A` bit `0x20` and later
produces the separate operation `0x20`. Generic emitters at `0x0055EE60`,
`0x0055C970`, and `0x0055C980` submit operations `0x1B`, `0x1C`, and `0x1D`
through the cross-actor broadcaster at `0x004D7980`; no recovered static edge
binds their payloads to the captured PrimaryLabel owner. These producers
identify available state-selection mechanisms, not the active captured values.

Vtable slot 135 at `0x007F9D00` derives the producer's integer time argument
from the current timer minus `WindowActor+0x130`. It invokes `0x007F8D20` only
when lookup of `+0x1AC` succeeds. Vtable slot 42 at `0x007F8C60` computes the
boolean `WindowActor[+0xE8] == 0`; when that boolean differs from the low byte
of its argument, it clears `+0x1C0` bit `0x04` and zeroes `+0x1B8`, then
continues into the base implementation.

These are object-generic construction and operation paths. Static code does
not establish the operation values or flags selected for the captured local
PrimaryLabel instance.

### Stock NamePlate option request

STATIC. The actor helper `0x0065FDA0` can post local event `0x55` at
`0x0065FF37` after checking actor flag `+0x2B70` mask `0x400000` and a
zero clamped decrement result at `0x0065FDCA..0x0065FDDC`. The helper
passes 7 to the count setter at `0x0065FF22` before the post. On admitted
keyed delivery, the CharaElement case `0x0058E3EC` passes the current actor key to its
inline NamePlate slot 11 at `0x0058E405`. The slot selects `0x006A28F0`.
The call at `0x006A290B` passes form root `+0x194`, actor key, selector
`+0x13C`, null offset and literal mask `0x51` to `0x0054AF00`.

On the admitted DrawingToolContext path, `0x0055A580` stores that mask
at cache `+0x35C` and `0x0055A540` stores the actor key at `+0x36C`.
The writes set their dirty bytes at `+0x364` and `+0x374`. Cache
construction at `0x0054D45D..0x0054D497` assigns operation `0x1B`
to the typed record starting at `+0x358` and `0x1C` to the next
record at `+0x368`. Both enter the six-pointer array at `+0x3D4`.
The ordinary flush sends the proxy selector `0x22` at `0x0054E8FB`
before visiting the vector at `0x0054EBCE..0x0054EBF7`. Virtual method
`0x005563E0` can send the four-byte mask and then the actor key through
`0x0054B0D0`. Each admitted send clears that record's dirty byte.

When the operations reach the receiver in order and the same proxy
still selects the stock root context, `0x1B` sets the owner's low ten
option bits to `0x51` and `0x1C` sets its primary key to the actor.
That mask selects the final [parent scale family](#context-parent-scale)
with the `0.0075` base and bit `0x40` set. The live delivery order,
subsequent writes and first presented position remain open.

## Target production

At `0x007F8D20`, both keys are looked up through `0x007A0150`.
Instruction `0x007F8D46` passes `*(WindowActor+0x118)+0x54` as the wrapper
receiver. Instruction `0x007A0156` adds another `0x30` before calling tree
lookup `0x0071D420`, so the final tree receiver is the scene pointer plus
`0x84`. The `+0x54` wrapper and `+0x84` tree are different native bases.
The [mesh input finding](mesh-matrix-input.md#delivery-lifetime-and-admission)
separates this keyed identity path from complete body/equipment admission:

```text
pA = registry_lookup(WindowActor+0x1AC)
pB = registry_lookup(WindowActor+0x1B0)

U = pA->vtable[91](out, WindowActor+0x140)
if pB != null and pB != pA:
    V = pA->vtable[94](out, pB, pA).translation
    target = V + 0.4f * (U - V)
else:
    target = U
```

The wrappers are `0x007CCAF0` for `U` and `0x007CCBC0` for `V`. The calls are
virtual: the registry can hold scene-actor subtypes, so the selected runtime
vtable remains significant.

The [retained key/type finding](body-resource-identity.md#retained-key-coverage-and-result-type)
bounds the available key 1000476 data and replays the native lookup without
a pointed-object type read. It does not recover the actual Scene result/type
or admit the intended body/pass before submission.

For `CharaActor`, slot 91 is the shared actor implementation `0x007CCFC0`.
It calls CharaActor slot 21 at `0x0065D420` to resolve the bounded attachment
name from `WindowActor+0x140`, then passes the returned index to slot 92 at
`0x007CCFF0`. A nonnegative index uses CharaActor slot 25 and returns the
selected node transform's translation; a negative index instead returns the
actor slot-34 output. Slot 21 itself returns `-1` when CharaActor slot 171 is
false. The nonnegative resolver uses the character helper at
`CharaActor+0x143C`; `0x00854F10` includes the literal attachment names
`EID_R_FOOT`, `EID_L_FOOT`, `EID_%c%01d_FOOT`, `EID_CURRENT`, and
`EID_CRAFT_MAT`. This establishes the guarded name-based mechanism and its
fallback, not which path or name was active in the capture.

For `CharaActor`, slot 94 is `0x0065D500`. It enters the same
`CharaActor+0x143C` helper and selects mode `-9` through `0x008558F0` and
`0x00855790`. Mode `-9` dispatches to `0x008553F0`, after dynamic-casting both
inputs. Null-cast cases fall back to the available actor world position or the
zero/default result. With both actors present, a distance below `0.001f`
selects primary CharaActor slot-95 index 0. Otherwise the function samples indices 0
through 15, explicitly zeros the Y delta, selects the attachment nearest the
other actor in horizontal XZ distance, and builds a translation-only result.
Thus `V` is a guarded secondary-actor-relative CharaActor result when `pA` is
a `CharaActor`; it is not unconditionally a nearest-3D attachment result or a
direct read of either registry key or actor-local Y. The capture did not record
`pA`, `pB`, or their vtables, so this specialization remains a statically
supported candidate rather than the captured runtime identity.

The generic actor implementations are different. Slot 94 at `0x007CD090`
dispatches slot 25 with index 0 and ignores the secondary actor arguments;
slot 95 at `0x007CD1A0` obtains the generic index-0 transform through
`0x00A5FEF0`. Thus a non-Chara runtime subtype need not follow the secondary-
actor search described above.

The Chara attachment helper has an explicit owner and update path.
`0x00855150` stores its owning `CharaActor` at helper `+0xE4`.
`0x00664890` refreshes the resolved attachment tables and the owner's
`+0x1960` attachment records. The static tables consumed by `0x00855160`
contain 16 directional `EID_DAM_*` names and 41 entries comprising
`EID_NONE`, ten foot names, and `EID_V01` through `EID_V30`. For a positive
attachment index,
`0x00855070` consults the owner and can dispatch a selected record through its
slot 25; a failed test returns to the generic actor path through `0x007CCF70`.
This establishes attachment ownership and refresh relationships without
identifying the selector, record, or runtime subtype used by the capture.

## Retention filters and publication

The optional first stage writes `+0x180` and marks `+0x1C0` bit `0x01`:

- option `0x20` blends all four lanes toward the target by `0.16f` after the
  first sample;
- otherwise option `0x40`, after initialization and only when
  `abs(targetY-oldY) < 1.0f`, updates only Y as
  `oldY + 0.800000011920929 * (targetY-oldY)` while X, Z, and W remain the raw
  target lanes;
- an uninitialized selected option, or initialized option `0x40` with
  `abs(targetY-oldY) >= 1.0f`, copies the target directly. When neither `0x20`
  nor `0x40` is selected, execution skips the `+0x180` store and passes the raw
  stack target directly to stage two.

The second stage is controlled by option `0x200` and consumes the selected
first-stage value, which is either the raw target or the value stored at
`+0x180`. Without `0x200`, that value is copied to `+0x190` and initialization
bit `0x04` is cleared. With it, the
timer delta is divided by `33.33333206176758`, converted to integer through
`0x009D6600`, and clamped to at least one iteration. The visible SSE conversion
path truncates toward zero at `0x009D6615`. Its first sample copies the selected
value to `+0x190`, sets bit `0x04`,
and seeds `+0x1B8` with `99999.0f`. Later samples compare the XYZ distance
between the selected value and `+0x190` with `+0x1B8`: a nondecreasing distance
snaps to the selected value and clears `+0x1B8`; a decreasing distance performs
up to the computed number of four-lane `0.7f` blends, repeating the comparison
each iteration and stopping early on a snap. Each blend stores that iteration's
pre-blend comparison distance in `+0x1B8`.

The producer loads `+0x190` at `0x007F913E` and the stack-built `+0x164`
vector at `0x007F9175`, adds them at `0x007F917A`, forces W to `1.0f`, and
calls `0x00CA3E10`; that function
copies the four lanes to global
`0x0130BBC4`. The accepted consumer reads that publication.

The capture's short decay tails include successive-delta ratios compatible
with the `0x40` first-stage residual factor of about `0.2`, but the specimen
did not record `+0x1BC`, `+0x1C0`, the raw target, `+0x180`, `pA`, or `pB` at
producer entry. Therefore neither the active filter nor the selected target
source is proven. The unrecorded discriminating state comprises those fields,
the `+0x140` selector, timer delta, both resolved pointers and vtables, raw `U`
and conditional `V`, and the entry and exit values of `+0x180`, `+0x190`, and
`+0x1B8`. No additional retail observation is possible. The active filter and
target source are therefore irreducible historical unknowns. Static analysis
and emulator comparisons may rank hypotheses, but cannot promote either choice
as a retail fact.

The smallest historical observation that would have distinguished the branches
was one accepted-label-correlated entry/exit tuple at `0x007F8D20`. The ABI is
`ECX=WindowActor`, one explicit integer time argument at entry stack `+0x04`,
and callee cleanup by `RET 4` at `0x007F9201`. The tuple would have needed the
`+0x140` selector, `+0x1AC/+0x1B0` keys, `+0x1BC/+0x1C0` branch state, timer
delta, resolved `pA/pB` pointers and vtables, raw `U` and conditional `V`, and
entry/exit `+0x180/+0x190/+0x1B8`. Ownership would have required the same
`WindowActor`, `+0x1A4` context/root association, and accepted glyph-consumer
join. This describes the unavailable evidence boundary; it is not a pending
capture request.

## Context parent scale

STATIC. On the admitted update with a nonnull `+0x1A4` context, a
nonzero context `+0x12B` and a successful actor lookup at `0x007F992E`,
`0x007F9948` calls the matrix helper `0x007F9210`. The call at
`0x007F997C` supplies its result as the incoming parent matrix of that
context. Failed actor lookup supplies a null matrix.

The helper transforms `+0x190` plus `+0x164` with matrix slot 1 at
`0x007F9340` and forms `d = -0.0 - viewZ` at `0x007F9345..0x007F934D`.
For finite `d`, define `b` as the binary32 value `0.0075` at `0x00FF1480`.
Define `P(d,b)` as `b*d/10` for `0 < d < 10`, `b*d/17.5` for
`d > 17.5`, and `b` otherwise. The first matching option at `+0x1BC`
selects the scale below.

| Option | Pre-camera scale | Instruction span |
| --- | --- | --- |
| Bit `0x02` | `d*b/6.4` | `0x007F9358..0x007F937F` |
| Bit `0x04` | `P(d,b)` | `0x007F9384..0x007F93F1` |
| Bit `0x08` | `1.5*P(d,b)` | `0x007F93F6..0x007F9469` |
| Otherwise | Start with `0.006` when bit `0x100` is set, or `b` otherwise. Apply the `d/10` factor for `0 < d < 10`. Apply the `d/17.5` factor for `d > 17.5` only when bit `0x40` is set. | `0x007F946E..0x007F951C` |

The divisors are loaded as binary64 and equal the widened binary32 values.
The alternate base is binary32. These formulas describe data flow without
fixing the intermediate rounding. With the
camera pointer at `[WindowActor+0x118]+0x64` nonnull, the common tail
multiplies the scale by `tan(camera[+0x40C]) / 1.016795039176941`
at `0x007F952F..0x007F954C`. The output at `0x007F9588` is a diagonal
scale `(s,-s,s,1)` with zero translation.

Four option bits also act outside the scale. Bit `0x01` requests the depth test
(`0x007F91DB`). Bit `0x10` lets the window draw in screenshot mode
(`0x007F980B`). Bit `0x80` requires the primary actor to be visible
(`0x007F9785`). The arm for bit `0x40` also stores the character's fade alpha at
root context `+0x11C` (`0x007F94FC`). Their effect on a name plate is on
[range, overlap and draw order](nameplate-range-and-overlap.md#draw-gates-of-the-plate).

Context composition at `0x008CD90D` combines its translation with the
parent matrix. The optional local visual matrix enters at `0x008CDA43`.
Child recursion at `0x008CDD75..0x008CDDAE` can carry the accumulated
matrix to descendants. Under the matching view transforms in the
[world icon shader](../resource/sqwt-icon-control-textures.md#world-iconcontrol-projection),
depth-linear scale can compensate for perspective shrink. The exact
option payload for the live NamePlate and final viewport placement
remain open.

## Boundary

The evidence proves that the accepted local PrimaryLabel consumed the
WindowActor publication and that `+0x190` carried its per-Present anchor
motion. It does not prove which flag branch was active, which scene actors or
attachment name supplied the target, GPU placement, a feedback boundary, or a
render-only correction seam.
