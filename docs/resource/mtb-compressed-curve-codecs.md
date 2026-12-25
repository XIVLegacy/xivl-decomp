# MTB curve codecs

An MTB container stores animation curves in two separate id spaces. A `Curve`
property record has a type byte that selects a curve class. A `SpuBinary`
channel has a kind byte that selects a decoder inside one function and no
class. This page records the class and evaluator for each property type, the
dequantization and interpolation rules, the end behavior, and the use of the
first dwords of a Curve section.

The [container framing](mtb-container-framing.md) page owns the section walk
and record sizes. The [FixedCurve](mtb-fixed-curve.md) page owns type 2. The
[motion blob](mtb-fixed-motion-calculator.md) page owns the channel layouts,
the 48-bit quaternion key and the blob samplers.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. All addresses are VA. Results are static.

Instructions were read with Capstone in x86-32 mode, with `ghidra` CLI
decompilation as a guide. Class names come from the RTTI locator before each
vtable. Direct callers come from a scan of the first PE section for `E8`
rel32 encodings, and pointer references from a scan of the PE sections for
the address value. Such scans do not exclude computed addresses.

T is the address of the type byte. Multi-byte fields of property records are
little-endian. Times are floats in the unit of the stored key times.

## Property type to class

`ParseMTB_` (`0x00a30910`) dispatches the type byte through a twelve-entry
table at `0x00a313ec` for the single-clip route (`0x00a30d09`) and through one
at `0x00a3141c` for the group route (`0x00a310c9`). Both tables select the
same loaders. A type above 11 takes the same assertion as types 1 and 9.

| Type | Class | Vtable | Evaluator |
|---:|---|---|---|
| 0 | `ConstantCurve` | `0x01098d34` | `0x00a2e8e0`, scalar |
| 1 | none, assertion | | |
| 2 | `FixedCurve` | `0x01098c88` | `0x00a320b0`, scalar |
| 3 | `FixedCurve16` | `0x01098cc8` | `0x00a32f10`, scalar |
| 4 | `LinearCurve16` | `0x01098cec` | `0x00a33610`, scalar |
| 5, 6 | `FixedQuantizedQuaternionCurve` | `0x01098d10` | `0x00a34590`, quaternion |
| 7 | `StepCurve` | `0x01098d58` | `0x00a35ce0`, scalar |
| 8 | `FixedQuaternionCurve` | `0x0109990c` | `0x00a362e0`, quaternion |
| 9 | none, assertion | | |
| 10 | `FixedCompressedCurve` | `0x01099be4` | `0x00a37800`, scalar |
| 11 | `FixedCompressedQuatCurve` | `0x01099a14` | `0x00a36840`, quaternion |

Types 5 and 6 share one loader and one decoder, and the type byte is not
passed on. Constructors `0x00a37060` and `0x00a36790` store the vtables for
types 10 and 11.

Slot 2 of these vtables returns a constant: 0 for the scalar classes
(`0x00ab7340`) and 1 for the quaternion classes (`0x007254a0`). The scalar
evaluator is slot 3 and the quaternion evaluator is slot 4.

### Float3 curve without a type

A third constant, 2 (`0x00b8d680`), belongs to `FixedFloat3Curve` (vtable
`0x01099ae4`, slot 5 evaluator `0x00a36a10`). Its constructor `0x00a36d60`
reads a u16 count at T+2, `n` s16 frames at T+4, two pad bytes when `n` is
odd, and then three arrays of `n` f32. That extent equals the skipper's size
for type 9. The constructor has one direct caller, `0x00a2e2bb` in
`0x00a2e270`. That loader has no direct caller and no pointer reference.
INFERRED (link: the equal extent): type 9 is this layout. The parser cannot
load it. The evaluator is linear on each of the three arrays.

### Classes that no found route creates

`CompressedCurve`, `CompressedQuatCurve`, `QuantizedQuaternionCurve`,
`QuaternionCurve` and `Float3Curve` (vtables `0x0113b808`, `0x0113b900`,
`0x0113b610`, `0x0113b514`, `0x0113b71c`) are not in either dispatch table.
Outside destruction, their vtables are stored only by code in these functions:

| Class | Constructor code |
|---|---|
| `CompressedQuatCurve` | `0x00e08a90` |
| `CompressedCurve` | `0x00e06ef0`, called only from `0x00e08a90` |
| `QuantizedQuaternionCurve` | `0x00e05030` |
| `QuaternionCurve` | `0x00e03090`, `0x00e03410`, `0x00e03670` |
| `Float3Curve` | `0x00e065b0` |

Except for `0x00e06ef0`, none of these functions has a direct caller or a
pointer reference. The scalar evaluator of `CompressedCurve`, `0x00e06ee0`,
only returns zero. No route found here builds one of these classes from a stored
motion.

## Scalar codecs

Let `x` be the requested time and `(t0,v0)`, `(t1,v1)` the bracketing keys.

| Type | Key layout from T+4 | Value | Interior rule |
|---:|---|---|---|
| 0 | f32 | the value | constant |
| 3 | f32 value, s16 frame, s16 slope | value as stored | cubic Hermite |
| 4 | f32 value, s16 frame, two bytes not read | value as stored | linear |
| 7 | f32 time, f32 value | value as stored | value of the left key |
| 10 | record below | `A + B * fraction` | linear |

Type 0 does not read T+1 through T+3 (`0x00a2ded9`). The key copies for types
3, 4 and 7 are at `0x00a2e060..0x00a2e096`, `0x00a2e130..0x00a2e157` and
`0x00a2e356..0x00a2e38b`. `0x00a35e70` stores a type 7 time at key `+4` and
its value at key `+0`.

**Type 3.** The slope is `(s16 / 32767.0) * (pi/2)`, in value per time unit
(`0x00a3300d..0x00a33045`, constants `0x010997f0` and `0x00f62ff8`). No
tangent function is applied, so slopes are limited to about `pi/2` in
magnitude. Each key has one slope, used on both sides. With `u=(x-t0)/(t1-t0)`,
helper `0x00a32e20` returns:

```text
v0 + (3u^2 - 2u^3)(v1 - v0) + (x - t0)(u - 1)((u - 1)*slope0 + u*slope1)
```

**Type 4.** Helper `0x00a33590` returns `v0 + (v1-v0)*(x-t0)/(t1-t0)`.

**Type 10.** The record starts at q = T+2:

| Offset | Field |
|---|---|
| q+0 | u16. Bits 0 to 14 are the segment count `m`. Bit 15 selects wide values |
| q+2 | f32 `A` |
| q+6 | f32 `B` |
| q+10 | `m` sample counts, one byte each |
| q+10+m | per segment: its frame bytes, then its values |

Values are one byte, or two in the wide form. The low 7 or 15 bits are divided
by 127.0 (`0x01099bd8`) or 32767.0 (`0x010997f0`), and the top bit is the sign
(`0x00a37870`, `0x00a37820`). The frame of a sample is `255*segment` plus its
frame byte. Segment addresses come from `0x00a378c0` and `0x00a37910`. This is
the quantizer of blob kinds 4 to 9. Here the count word is directly before `A`,
without the blob channel's two unread bytes.

The sampler `0x00a370b0` picks segment `min(trunc(x)/255, m-1)`. It compares
the frame bytes with the float remainder `x - 255*segment`, and does not
truncate that remainder (`0x00a37131..0x00a3713f`). It takes the first sample
whose frame is above it, moves to the next segment when there is none
(`0x00a3727c`), and pairs it with the sample before it. That sample is the
last one of the preceding segment when needed (`0x00a37333`). The result is
linear between the two dequantized values (`0x00a3740d..0x00a3744f` wide,
`0x00a376ff..0x00a37744` narrow). The segment steps cited at `0x00a3727c` and
`0x00a37333` are on the wide path. The narrow path has the same steps from
`0x00a37457`.

## Quaternion codecs

**Types 5 and 6.** The byte at T+1 holds the 32-frame group count in bits 0
to 6 and a form flag in bit 7. The group sizes follow, and the 6-byte keys
start at `align4(T + 2 + g)` (`0x00a345a8..0x00a345d1`). A key is the 48-bit
key of the motion blob, stored little-endian. Bit 7 set selects
`w = 1 - t*t`, and clear selects `w = t` (`0x00a34739`, `0x00a35491`). The
search helper is `0x00a34050`. It takes the first key at or after `x` as the
right key.

**Type 8.** A u16 count at T+2 is followed by five arrays of `n` f32: times,
x, y, z and w (`0x00a361a0`). No dequantization applies.

**Type 11.** Four type 10 records give x, y, z and w. The first starts at T+2
and each later one starts two bytes after the end of the one before it
(`0x00a367c2..0x00a367f1`). The evaluator samples each lane with
`0x00a370b0` and stores the four results (`0x00a36850..0x00a3689a`). It does
not normalize them.

### Quaternion interpolation

Types 5, 6 and 8 and the blob quaternion channels interpolate with
`0x00a35180`. It negates the first input when the dot product is negative. Let
`d` be the absolute dot product.

- For `d < 0.9990000128746033` (`0x01099800`) the weights are
  `sin((1-t)*a)/sin(a)` and `sin(t*a)/sin(a)`, with `a = acos(d)`.
- Otherwise the weights are `1-t` and `t`.

The result is not normalized in either case. In exact arithmetic with unit
inputs, the linear branch can shorten the result to
`sqrt((1 + 0.999)/2)`, about 0.99975, at `t = 0.5`.

The two helpers are ordinary approximations:

| Function | Operation | Constants |
|---|---|---|
| `0x00a34260` | arccosine: `sqrt(1-abs(v))` times a degree 7 polynomial in `abs(v)`, then `pi - result` for negative `v` | `0x01099804..0x01099820`, `0x010997fc` |
| `0x00a34340` | sine: reduction by `pi/2` in two steps, then a sine or cosine polynomial chosen by quadrant | reduction `0x01099824`, `0x010d3000`, `0x0113b500` |

A float32 re-expression of both was compared with double-precision library
functions at 2000001 even steps. The largest absolute error was 3.0e-7 for the
arccosine over 0 to 0.999, and 1.2e-7 for the sine over 0 to `pi/2`.

### Paired key decoder

The blob path decodes an interior key pair with `0x00a38770`. Its operations
match the scalar decoder `0x00a35460` with one difference. It always applies
`w = 1 - t*t`. The caller passes the bit 7 flag as the fifth argument
(`0x00a3944b..0x00a3945a`), and the function body never reads that argument.
The scalar decoder tests its flag at `0x00a35491`. A blob channel with bit 7
clear would thus use `w = t` at its ends and `1 - t*t` between keys. No sampled
channel has bit 7 clear. The type 5 evaluator holds an inline copy of the
paired decoder that does test the flag.

The remaining differences are in precision. The paired form works in float32
throughout and multiplies by reciprocals (`0x010998d0`, `0x01099d10`). Over
1000000 random keys, a float32 re-expression of the paired form and a double
re-expression of the shared formula differed by at most 2.3e-4 in a component.
The norm of the float32 form differed from 1 by at most 2.9e-7. This was not
an execution of the client code.

## SpuBinary channel kinds

These kinds have no class. The conversion, size and scalar sampling code
tests the kind byte directly.

| Kind | Decoder |
|---|---|
| 0, 1 | same size rule (`0x00a38fda..0x00a38fe1`) and same byte swap. The quaternion path does not read the kind byte |
| 4 to 9 | `0x00a38140` |
| 11 to 16 | stored f32 |
| 17 to 19 | `0x00a37c40`, linear through `0x00a33590` |
| 2, 3, 10, above 19 | assertion in `0x00a38fd0` |

Kind 1 is therefore a quaternion channel that decodes exactly as kind 0. It is
unrelated to property type 1, and channel kinds 10 and 11 are unrelated to
property types 10 and 11.

## Key search and ends

Types 2, 3, 4, 7, 8 and `FixedFloat3Curve` share one search shape. It starts
at `n/2` and halves a step while the step is at least 4. It then scans one key
at a time toward `x`. A pair matches when `left <= x < right`. The type 3 form
is `0x00a32f9a..0x00a33114` and the type 7 form is `0x00a35d69..0x00a35e64`.

| Type | At the start | At the end | Empty curve |
|---:|---|---|---|
| 3, 4 | `x <= first` gives the first value | `x >= last` gives the last value | returns 0 |
| 5, 6 | `x <= first` gives the first key | `x >= last` in the last group gives the last key | not tested |
| 7 | `x <= first` gives the first value | `x >= last` gives the last value | not tested |
| 8 | `x < first` gives the first key | `x >= last` gives the last key | not tested |
| 10 | `x < first` gives the first value | remainder at or above the last frame byte, in the last segment, gives the last value | not tested |

Only types 3 and 7 can loop. A nonzero byte at T+1 sets the loop flag, stored
at object `+0x18` for type 3 (`0x00a2e037`) and as bit 31 of the count for type
7 (`0x00a2e328`, `0x00a2e937`). The evaluator then subtracts the last key time
from `x` while `x` is at or above it (`0x00a32f1e..0x00a32f54`,
`0x00a35ce9..0x00a35d29`). The period is the last key time and not the key
span. A negative `x` is not wrapped and clamps to the first value. A looping
curve whose last time is zero would not leave that loop for `x >= 0`. The
loaders for types 2 and 4 do not read T+1.

## Leading dwords of a Curve section

V is the Curve payload of the framing page. V+0 is a u32 that identifies the
section, and V+4 of the wide form is a second name index.

- Reader `0x00a2d930` returns the dword at V+0. Reader `0x00a2d940` returns the
  dword at V+4.
- `MotionCurveContainer` (vtable `0x01098b7c`) stores one entry per section,
  with V as its first dword (`0x00a2b420`).
- Slot 5, `0x00a2b4e0`, returns V+0 when bit 31 is clear. It returns `0xffff`
  when bit 31 is set or the entry is missing.
- Slot 6, `0x00a2b4a0`, passes V+0 to `0x00a2d470`, which masks bit 31 off and
  returns that entry of the group-name table. Slot 10, `0x00a2b720`, finds the
  entry of a clip whose name equals a given string.
- Slot 8, `0x00a2b560`, finds the entry of a clip whose V+0 equals a u16
  argument and returns the V+4 name. Slot 7, `0x00a2b510`, returns the V+4 name
  by entry. Both return an empty string unless Header `+0x0c` bit 3 is set.

So bit 31 of V+0 set marks a name index, and clear marks a numeric index.
INFERRED (link: the slot 5 and slot 6 results): the numeric form identifies the
animated target without a name.

The sign test after the last property (`0x00a30ef0`, and `0x00a3129f` on the
group route) reads V+0. It does not read the dword at the record cursor. The
call passes the context at `ESP+0x14`, whose first dword is V, while the cursor
is at `ESP+0x18`. Both outcomes call `0x00a2b420` with the same arguments, so
the test has no effect. The wide form also resolves the V+4 name there
(`0x00a30ed8..0x00a30ee2`), and the result is not used.

No reader was found for the u16 at B+0x0c, the f32 at Header `+0x00` or
section bytes S+4 to S+0x0f. The container slots and stream accessors named on
this page do not read them.

## Installed file check

A Python walk applied these rules to two file sets of one install, whose
`ffxivgame.exe` has the SHA-256 above. Set D is all 140180 files under `data/`.
Set C comes from the 51772 files under `client/` whose names do not start with
a dot. They are sorted by path in byte order, and every eighth file is taken
from index 3, which gives 6472 files. Containers were found by signature. All
have version `0x43` except 28 of version `0x42` in set C.

| Observation | D | C |
|---|---:|---:|
| files with a container | 395 | 2229 |
| containers | 10998 | 10018 |
| type 0 | 141502 | 87676 |
| type 2 | 21064 | 7696 |
| type 3 | 336 | 245 |
| type 4 | 8176 | 729 |
| type 5 | 135 | 1327 |
| type 7 | 0 | 2117 |
| type 10 | 5 | 260 |
| types 1, 6, 8, 9, 11 | 0 | 0 |
| nonzero T+1 on types 2, 3, 4 or 7 | 0 | 0 |
| type 5 records with bit 7 of T+1 clear | 0 | 0 |
| type 5 keys | 735 | 11300 |
| blobs walked | 116 | 6564 |
| blob quaternion keys, all kind 0 with bit 7 set | 54466 | 19989667 |
| blob channels of kind 1 | 0 | 0 |
| blob channels of kinds 17, 18, 19 | 0, 0, 0 | 7, 8, 2 |

The 17 key-list channels are in three cutscene files:
`client/cut/man40640/man40640`, `client/cut/sum6m000/sum6m000` and
`client/cut/zep0u010/zep0u010`. They hold 156 to 448 keys each, starting at
frame 0. Their values are finite and their frames do not decrease. In set C
every descriptor's stored track length matched its summed channel sizes, up to
three bytes of padding, so the size rule for these kinds holds there.

In every section the last property record ended 0, 4, 8 or 12 bytes before the
next section or the first name. Every property curve had nondecreasing key
times. No sampled curve loops.

All stored and dequantized property values were finite. So were the Hermite
midpoints of types 2 and 3, the blob constants, and the `A` and `B` of blob kinds
4 to 9. Decoded in double precision, every type 5 key and blob quaternion key
had a norm within 5e-8 of 1. Type 5 results halfway between neighboring keys had
norms within 2.5e-4 of 1, which agrees with the linear branch. These checks cover
the layout and formulas. They do not compare with client output.

Section leads in the same walk:

| Observation | D | C |
|---|---:|---:|
| narrow sections, V+0 bit 31 set | 50718 | 57378 |
| narrow sections, V+0 bit 31 clear | 44 | 1157 |
| wide sections, V+0 bit 31 clear | 0 | 21580 |
| wide sections, V+0 bit 31 set | 0 | 0 |
| V+0 bit 31 clear and value not below the name count | 5 narrow | 2238 wide |
| u16 at B+0x0c equal to 0 | 10998 | 3454 |
| u16 at B+0x0c equal to 0x200 | 0 | 6564 |
| Header `+0x00` equal to 30.0 | 10998 | 10018 |
| sections with a nonzero byte in S+4 to S+0x0f | 0 | 0 |

Every V+0 with bit 31 set has a low part below the name count, and so does
every wide V+4. Values past the name count occur only with bit 31 clear, which
supports the numeric reading.

## Open

- The meaning of property type 1 is not established. Only its skip size is
  known.
- Channel kind 1 and property types 1, 6, 8, 9 and 11 did not occur in the
  checked files, so their readings rest on code alone.
- The callers of container slots 5 to 10 were not read, so what a numeric V+0
  indexes is not established.
- The meaning of 0x200 at B+0x0c and of the constant 30.0 is not established.
- The client's own results for these codecs were not observed.
