# Qix effect runtime

This page follows an effect from the routes that create it through the load of
its data to the per frame update. The tables the update uses are on the
[control module registry](vfx-control-module-registry.md) page and the arrays it
walks are on the [effect data body](vfx-effect-data-body.md) page. The draw
side is on the [DrawResource and shader](vfx-drawresource-and-shaders.md) page.

The machine-checked form of every STATIC fact below is
[`vfx_effect_runtime.json`](../../config/vfx_effect_runtime.json), checked by
`tools/verify_vfx_effect_runtime.py`. The identity and method section of the
[container page](vfx-qix-resource-container.md#identity-and-method) applies here
unchanged, and so do its tier labels.

## Spawn routes

EffectCreator::CreateEffect at `0x00b99e40` is the shared entry. It tests the
creator word at `+0x10` and calls `0x00b97d30` when it is set, which asks the
leaf-instance resource path `0x00bc0ba0` for an effect. Otherwise it tests the
word at `+0xc` and calls `0x00b9e980`, which asks the leaf path `0x00bca850`.
When neither word is set it raises the `EffectCreator.cpp` assertion at line
`0x59`. STATIC.

EffectFactory::Create at `0x00b95a60` (vtable `0x010b5dac`, slot 1) takes a
kind. Kind 0 builds a CDevUnconformableEffect of 0x21c bytes through
`0x00b9c4b0` and kind 1 builds a CDevEffect of 0x234 bytes through `0x00b9d5e0`.
Any other kind logs `unhandled`. STATIC.

Two callers of the creator were traced.

| Route | Entry | Reaches the creator |
|---|---|---|
| Cut scheduler | `CutEffectListener` vtable `0x00fbe71c`, slot 0 at `0x00a06500` | tests the creator pointer at `+0xc0` of its argument and calls `0x00b99e40` |
| Layout object | `LayEffectManipulator` vtable `0x010a1abc`, slot 4 at `0x00a87510` | calls `0x00b99e40` at `0x00a87546` and stores the result at `+0xc` |

STATIC. The scheduler side starts at an `EffectClip`. The base clip begin at
`0x00a16f50` obtains the listener object through the clip's object at `+0x24`,
requires the creator at `+0xc0` of the clip owner and calls the listener. The
`RaptureActionClip` routines at `0x0082fd20` and `0x0082fe70` walk the clips of
the same block and act on those named `EffectClip`, which they test with a
15 character compare against the string at `0x010339dc`. The data side that names the effect, the action bank and
instance links, is on the
[bg object scheduler](bgobj-embedded-schedulers.md) and
[monster action scheduler](monster-action-scheduler-corpus.md) pages. No action or
combat effect id was followed to a veff name here.

## Veff version gate and fallback

ExEffectResource::Build at `0x00bc2c40` calls `0x00bc2810`, which hands the veff
root to Data::Effect::Create_Static through `0x00bac7a0`. STATIC.

- Create_Static accepts only a root whose u16 at `+0x00` is `0x1d`. Any other
  value logs `[Data::Effect] veff version error !!! yours(%d) now(%d)` and the
  rid line and returns null.
- It also returns null when a control declaration fails the compliance check
  described on the registry page.
- When it returns null, `0x00bc2810` retries through `0x00bac7c0`, which calls
  `0x00bd4760`. That routine builds the data effect again from the context default
  root at context `+0x24`, the built-in record described on the data body page.
  When the failed root has version `0x1d` it then applies the failed root's bounds
  and lifetime to the default. Otherwise it stores the lifetime 3000000 ticks
  (`0x2dc6c0`) at `+0x44`.
- Only when both attempts fail does the build return false.

So an effect with an older root version plays the built-in default for 3000000
ticks. The 12 installed effects of version `0x1b` and `0x1c` take this path. The
version `0x1d` effects all pass the compliance check, see the registry page.

## Time and the clock constants

The pinned image holds the doubles 5000.0 at `0x00fa9598` and 300000.0 at
`0x00f67020`. STATIC. The flipbook code divides a tick word by 5000.0 to get a
frame index and the resource kind 7 code divides a tick delta by 300000.0 to get
seconds. With one tick equal to 1/300000 second, 5000 ticks are one 60 Hz frame
and a lifetime word of 600000 is two seconds. INFERRED.

### Measured scene count at the VFX root

STATIC, from the identified PE32 and LLVM objdump 21.0.0 x86-32 decoding.
On the successful, nondecreasing counter path with positive frequency
and representable intermediate products, `0x00A4FDD0` divides the
counter difference times 1000000 by the frequency using unsigned integer
division. It advances the baseline, caps that whole-microsecond result
at 1000000 and converts it to whole units at 300000 per second by a second
integer division through `0x009D5880`. Both truncations matter.
The [scene clock](../actor/character-movement-displacement.md#selected-scene-clock-input)
owns the remaining scheduler configuration branches.

At `0x00A49EE1..0x00A49F23`, the scheduler adds the measured count to
its signed 64-bit carry. A negative total emits zero. A nonnegative
total emits the first multiple of 1000 strictly above the total.
The next carry is the total minus the emitted count. This write
precedes the optional cap, fixed-count selection, zero gate, addend
and scale that can change the outgoing count.

For VFX root R, constructor `0x00A4BAE0` builds callback record
B=R+`0x130` at `0x00A4BBAF..0x00A4BBF3`. Its adapter at B+`8` is
`0x00A68EF0`. B+`0x0C` holds R, B+`0x10` holds `0x00A4B5A0` and
the receiver adjustment at B+`0x14` is zero. Cells
`0x01093640/0x01093644` supply group 424 and the name
`UPDATE_VFX_QIX_ROOT`. The zero shift at B+`0x1C` gives index
`2 * 424` at insertion `0x00A4BEFB..0x00A4BF21`.

Group 424 is inside the normal inclusive 100..499
[framework callback walk](action-queue-scheduler-handoff.md#framework-callback-entry).
The `0x00A4A118` call supplies a pointer X to the processed count.
The shared pointer reaches the adapter, so prior callbacks may alter
its value. `0x00A4B5A0` takes a private copy of the current dword and
calls `0x00BAB260`, which stores that copy at R+`0x74`. With a
nonnull R+`0x6C`, slot 2 at `0x00BAB2DD` receives the count. An
ordered positive rate at `0x01367F48` substitutes 300000.0 divided
by that rate and converted by signed `CVTTSD2SI`. A finite quotient
with a representable truncated result gives that signed integer.
The rate override leaves R+`0x74` holding the copy from the callback.
Module cell `0x010B78DC` selects `0x00BAF8F0`.
Current counter values, configuration, earlier callback writes, root
membership and downstream effect scaling remain runtime conditions.

Reproduce with `0x00A4FE36..0x00A4FEF4`,
`0x00A49EE1..0x00A49F26`, the constructor and insertion windows,
`0x00A4A0FD..0x00A4A11D`, `0x00A4B5A0..0x00A4B5B6`, and
`0x00BAB295..0x00BAB2DF`. Read the group, module and scale cells
through the file-backed PE sections.

## Group child admission to context updates

The selected Limsa rain group has one authored child. The mode-2
layout route follows the constructed group and a nonnull child,
conditional on the cache result and factory products.
See the [selected rain VINS group](limsa-rain-presentation.md#selected-vins-group-and-effect-child).

The first source child's slot 4 supplies context M at `0x00B9E422`.
Group base constructor `0x00BC8510` retains M at G+`0x14` and
calls `0x00BAEB80` at `0x00BC8611`. The constructed list at M+`0x88`
has table `0x010BBB8C` and head at M+`0x8C`. Its slot 0
`0x00BAFE90` appends the G+`0x34` node before child construction.
After successful child construction, `0x00B9E4E7 -> 0x00BC7EC0`
appends the child S to G's `+0x18` array and increments its word
count at `+0x0C`. Both single-effect tables use slot 0
`0x00BB7310` to retain the G+`4` association in S's `+0xD8` vector.

The child constructors separately register S with the context returned
by its source child's slot 4. The two mode-2 child factory arms use
the context root effect at M+`0x20` through `0x00BAC8B0`.
The scene startup call at `0x004E8898` reaches the root-effect store
at `0x00BAE272` through `0x00BAECE0 -> 0x00BAE0A0`. With the
same M retained and normal construction, `0x00BB7009` inserts
S+`0x2C` in category 0. The nonnull root-effect guard at `0x00BB722C`
admits category-1 insertion of S+`0x34` at `0x00BB7277`.
The category-1 head is M+`0x38`. The post-construction checks at
`0x00B9D698/0x00B9C551` require global `0x01367F7C` clear for
the child to survive the factory return. Later cleanup can also
affect membership.
See the [context list insertion contract](ambient-garlean-fleet.md#registered-effect-lists-and-aggregate-notification).

On the continuing nonzero LayEffectManipulator setup, slot 6 at
`0x00A875FD` reaches `0x00A87670` through table `0x010A1ABC`.
It requires the retained group interface J=G+`0xC4`, false J slot
42 and manipulator `+0x1C != 3` before testing J slot 11. The
slot-11 predicate at `0x00BC7470` returns false if any nonnull
child returns false from slot 13. Both single tables read
S+`0x18` bit 7 for that test. A false slot-11 result calls J
slot 3 at `0x00A876B2`. With group interface table `0x010B8C8C`
retained, that reaches `0x00BC7270`. G+`8` bit 0 must be set to
call slot 5 on each current nonnull child. Both single tables reach
`0x00BB42D0`. That method requires S+`0x1C` bit 0 set, false child
slot 13, and S+`0x18` bits 26 and 3 clear. After `0x00BCC550`
returns, `0x00BB4314/0x00BB4318` set bit 3 in both flag dwords.

The module's frame entry `0x00BAF8F0` calls `0x00BAEFD0` at
`0x00BAF994` to walk category 1. The gate at
`0x00BAEFF2..0x00BAF003` requires S+`0x18` mask `0x040404C2`
clear and bit 3 set. A nonzero modern-child delay at S+`0xC8` is
reduced by the frame delta. A positive remainder skips promotion
at `0x00BAF02F`. With bit 17 set, `0x00BAF064/0x00BAF076` clear
it and set bit 12 in both flag dwords. The no-delay arm seeds
elapsed S+`0xC4` and the unit root's `+0x8C` with minus the frame
delta at `0x00BAF080/0x00BAF085`.
The accepted path removes the category-1 node if found and inserts
S+`0x3C` at `0x00BAF0F6` in category 2, whose head is M+`0x44`.
With the same unscaled delta, the compensated first calc can leave
elapsed zero even when the supplied delta is positive.

The module receives the [scene count](#measured-scene-count-at-the-vfx-root).
A zero delta can reach the bit-12-gated root calls at
`0x00BAF9E3/0x00BAFA15`. With
the current worker object at M+`0xCC` and its `+0x3A` bit 0 clear,
`0x00BAFA4F` calls `0x00BAF3B0`. Successful initialization at
`0x00BAF3F7` copies the category-2 head to the work pointer at
`0x01367F6C`. The claimed node supplies its S payload to
`0x00BAF280` at `0x00BAF450` with the frame delta. The root call
at `0x00BAF2C2` selects vtable offset `+0x118`.
The retained CDevEffect table `0x010B892C` selects `0x00BC6E30`.
The retained CDevUnconformableEffect table `0x010B8484` selects
`0x00BC60E0`, whose unit advance requires true slot 8.

The later category-2 walk in `0x00BAF3B0` requires the successful
initialization branch at `0x00BAF7E4..0x00BAF7F6`. It can append
S+`0x44` to category 3 at `0x00BAF86E`. After `0x00BB4050`,
the append requires bit 12 in S+`0x18`, or bit 21 clear there
with nonzero frame delta and S+`0x1C` bit 3 set. The later nonzero
delta pass at `0x00BADDB0` reaches `0x00BAD1B0` at `0x00BADDEE`
on the clear worker-bit branch.
With successful initialization from head M+`0x50`, the dispatch
at `0x00BAD266` reaches `0x00BB4930` through single-effect table
offset `+0xD8`. It walks S+`0x128` to the unit path `0x00BCC1E0`
at `0x00BB4986`.

These VAs and table cells were checked in the identified PE32 with
Apple LLVM `llvm-objdump` 21.0.0 and little-endian PE table reads.
Worker-mode delivery, retained live children and flags, and actual phase
delivery remain open.
The selected unit also has a [separate conditional draw dispatch](limsa-rain-presentation.md#selected-drawresource-dispatch) through the renderer.

### Calc after the selected group stop

The [owned block release](limsa-rain-presentation.md#owned-block-release-and-selected-effect-stop)
can write 1 to the selected child S+`0x1E4`. An admitted, still retained
CDevEffect child reaches the ordinary Calc gate independently. The call
window `0x00BAF2B3..0x00BAF2C2` dispatches S+`0x118` without reading
that field. Cell `0x010B8A44 -> 0x00BC6E30` adds the effective delta
to S+`0xC4` at `0x00BC6E7E`. After state evaluation the calls at
`0x00BC6F05/0x00BC6F12` reach unit time advance and a type-4 control
pass. The latter goes through `0x00BCDD91 -> 0x00BCD650` and calls
each admitted current descriptor's nonnull `+0x78` at `0x00BCD743`.
This requires the expected tables, populated controls and admission
through the preceding callbacks.

The separate completion arm at `0x00BC6FF2..0x00BC7044` uses a false
result from `0x00BDA470`, calls current child slot `+0x18` and returns 1
after setting `0x40` in flag dwords S+`0x18/0x1C`. On return 1,
`0x00BAF34B` tests S+`0x18` bit 30 through `0x00BB3C20`. With the
bit clear, `0x00BAF1B0` sets `0x400` in both flag dwords and
removes found category-2, 3 and 4 nodes. The call at `0x00BAF257`
requests a category-1 insertion through
`0x00BAEEB0 -> 0x00BAEE10` if S is absent from that list.

The selected group receiver's callback cell
`0x010B8D74 -> 0x00BC8360 -> 0x00BC7F00` removes an exact matching
child pointer. The body shifts later entries, clears the tail, and
decrements the words at G+`0x0C` and S+`0x1B8`. The dispatch from
the queued child to that callback and the final child and group frees
remain open.

STATIC from LLVM objdump 21.0.0 x86-32 decoding and PE table reads.
Reproduce with the named call and store windows and the complete
`0x00BAF1B0`, `0x00BAEEB0` and `0x00BC7F00` bodies. The stop
field is an ordinary presentation gate. It supplies no Calc refusal
on this path.

### Selected LeafLife completion query

STATIC, from LLVM objdump 21.0.0 x86-32 decoding and PE section reads.
After the root Calc calls, `0x00BC6F79..0x00BC6F89` resolves signed
key -3 through `0x00BCD2A0` on the root at S+`0x14`. The nonnull
node reaches `0x00BDA470` at `0x00BC6FEA`. That helper builds
message 0 with an initially clear result byte at message+`4` and
calls `0x00BDA3E0`. Its admitted descriptor `+0xA8` dispatch at
`0x00BDA465` takes the current node work and message.
The helper returns the message byte loaded at `0x00BDA48A`.

For the retained base LeafLife descriptor, cell
`0x01300FB8 -> 0x00BA45A0` takes message-0 jump cell
`0x00BA4740 -> 0x00BA45BB`. It compares the stored scalar at
work+`0x10` against binary32 zero at `0x01086650`.
An ordered zero writes false at `0x00BA45CD`. Binary32 1
writes true at `0x00BA45D3`. Both branches return directly.
For the [selected finite mode-1 scalar](limsa-rain-presentation.md#selected-base-leaflife-mode-1),
a stored zero therefore admits the false-result completion arm at
`0x00BC6FF2`. With stored unity that arm is skipped, and the
separate flag and elapsed-limit checks still run.

This query samples the stored value. The separate direct draw
query can refresh that value while returning unity. The current
key binding, retained mode, preceding Calc and later cleanup
delivery remain conditions. Reproduce with the named PE cells and
`0x00BDA470..0x00BDA491`, `0x00BDA457..0x00BDA46C`,
`0x00BA45A0..0x00BA45D8`, and `0x00BC6FE9..0x00BC7044`.

## Direct world fire placement

OBSERVED. The Limsa interior layout `data/29/D9/00/02.DAT` is 728976
bytes, SHA-256 `c6d86bfea2692e612464e7e08f6604df4f26fc1ea99da16727e824c920a693d8`.
The DivideMap folder `Bk_isgrp_007120` at file `0x8C490` has byte
`+0x62` zero. Its member slot 194 at `0x7D090` selects wrapper `0x8F030`,
whose first reference selects the direct Instance at `0x6D700`. The
Instance byte `+0x14` is `0x05`. Its definition at `0x89324` is
`vfx_fire001` and its setup record at `0x7982C` supplies `0x004600CB`
at `+4`. Bit 1 of Instance byte `+0x14` is zero, so the automatic Instance
branch at `0x0064F4E8..0x0064F4EC` skips it. Bit 0 of folder byte `+0x62`
is zero, which admits the separate [deferred block route](layout-block-activation.md).

STATIC. With the ordinary Rapture manager retained, its primary cell
`0x00FBFEEC` selects `0x00640870` for block state 1 and interface cell
`0x00FBFE58` selects `0x00A8BD40` for the state-5 parent translation.
State 5 calls the direct instance at `0x0064D6A9`. When the fresh
instance and base guards reach `0x007FF776`, RaptureVfx cell `0x010622FC`
selects `0x008D4FA0`. Serialized Instance bit 2 supplies the slot-50
setup gate through `0x007FE9C5..0x007FE9EF`, `0x00800430` and `0x00800420`.
Serialized bit 0 supplies a different retained bit, which instance
slot 37 reads at `0x00AA4860` on the fresh property path. The
manipulator uses that result at `0x00A8753F` to admit effect creation
at `0x00A87546`. With a nonnull creator, the zero-byte arm can return
success at `0x00A8760B` while bypassing creation and the start call.
The selected `0x05` supplies both inputs. Binding, property admission and
group creation retain the [separate native guards](limsa-rain-presentation.md#state-5-vfx-activation-and-qix-group-request).

MEASURED. The definition's references at file `0x8933C/0x89340/0x89344`
select group entries `0x6800/0x67E0/0x67C0`. Their names match the
16-byte Qix identifiers, including padding. The offsets below are
absolute DAT file offsets.

| DAT | Size | SHA-256 | Selected link |
| --- | ---: | --- | --- |
| `data/89/8C/00/0B.DAT` | 209284 | `622f304478880886f006ad26104a56c29ddd1222306aae6067d3adea29b52e9d` | VINS group 179 at `0x30870` has key `0x004600CB` and one child `0x004400DD`. Single 196 at `0xA068` selects LEAF key `0x00400007`. |
| `data/89/8B/00/08.DAT` | 19660 | `b1cc423d9864e45335e48160a498e62e38f61971a61f83f74c1ff3227ef24ffd` | LEAF row 7 at `0x1210` selects the VEFF name `2kYbMHi0fire001`. |
| `data/89/8D/00/31.DAT` | 26608 | `79324debf74d0613834913fc88e65bf7453c9abb812e6de8f46254c4a522ce87` | VEFF root `0x1600` is version `0x1D`. Its little-endian dword at file `0x1650` (root `+0x50`) is 300000 effect ticks. Root schedule row 2 at `0x3700` has tick zero and child-list index 2. |
| `data/89/8A/00/40.DAT` | 19980 | `92027eca87a3aafc4c526049b6461a85424d05b1b432923cc2626ddf1399528d` | VMDL root `0xA0` matches the DrawResource reference `1NNwpFgrlglo01i` and has zero texture references. |

The schedule selects instance 3 at `0x4EB0`, then unit 5 at `0x34D0`.
Unit byte `+0x35` is `0x03` and instance byte `+0x29` is zero.
The unit's DrawResource control 0 at `0x188C` links its own ColorRGBARoot
and MatrixRoot. Its kind-1 parameter block at `0x5C60` selects the VMDL
above through the definition's dependency group.

STATIC. The successful VEFF build calls `0x00BD3D20` at `0x00BD4747`,
which stores 1 in Data::Effect `+0x38` at `0x00BD3D4C`. With that value
retained, group child setup selects `0x00B9D5E0` at `0x00B9E4D1`.

INFERRED. With the selected root running and its unit time at least zero,
`0x00BCE808..0x00BCE843` can request the scheduled child. Its bytes pass
the authored portions of the drawable and tag gates. The AddObject call
at `0x00BCE3BA` separately requires the current single-effect bit 9 and a
valid draw manager. A dispatched tag can reach DrawResource through
descriptor cell `0x013116EC -> 0x00D667F0`. Current cache readiness, unit
allocation, draw state and actual submission remain UNKNOWN.

Reproduce with the layout census reader in `xivl-tools`, the local
[Qix container reader](../../tools/vfx_qix_resource.py) and
[effect body reader](../../tools/vfx_effect_body.py), and PE file-backed
instruction and table reads for the cited VAs.

## Per frame update

STATIC, from the routines named here.

1. The frame driver `0x00baf3b0` claims a category-2 entry and calls
   effect slot `0xd4`, then Context::UpdateRoot_ at `0x00baf280`.
2. UpdateRoot_ calls effect slot `0x118` (`0x00baf2b9`). On CDevEffect
   this is Effect::UpdateCalcRoot_ at `0x00bc6e30`. A returned status of 1 ends the
   effect and 3 logs a memory drain error and clears it. Any other nonzero status
   hits the `Context.cpp` assertion at line `0x565`.
3. UpdateCalcRoot_ replaces the delta by the delta times the float at effect
   `+0xd4` when bit 11 is set and bit 5 is clear in the flag word at `+0x18`. It
   adds the delta to the
   elapsed word at `+0xc4`, stores it at `+0xd0` and compares the state that
   effect slot `0x13c` returns with the one saved at `+0x1e0`.
4. It runs the unit time advance `0x00bce890`, then the control calc pass
   `0x00bcdd80`, which is UnitNode::UpdateControl_ at `0x00bcd650` with type 4.
   That pass calls descriptor slot `+0x78` of every control node of the unit that
   has one, through `0x00bdbd80`, with the work buffer, the control parameter
   block and the delta.
5. The routine looks up the life control with id `-3` and logs `missing Id_Life`
   when it is absent. It ends the effect when the life control reports done. An
   effect that has bit 0 of the byte at `+0x28` set is also ended once the
   elapsed word exceeds `0x337f980` ticks, with the log line
   `[Effect(x%08x)] qix engine killed this effect. %s` that prints the veff
   source path.

UnitNode::GenerateChildUnit_ at `0x00bce770` walks the unit's schedule records.
For each record whose start tick is not after the unit time it creates the child
unit node from the child instance list entry through `0x00bcdda0`. A schedule of
more than `0x7ffe` records raises the `UnitNode.cpp` assertion at line `0x6c5`.
Which spawned child unit nodes enter the unit pass remains unresolved.

## Control node phases

ControlNode calls these descriptor slots with the work buffer as the first
argument and the control's parameter block pointer as the second. Each phase
tests and sets a bit of the node word at `+0x1c` and logs `multi ... error` when
it runs twice. STATIC.

| Phase | Routine | Slot |
|---|---|---|
| construct | UpdateConstruct_ `0x00bdc690` | `+0x68` |
| leaf construct | UpdateLeafConstruct_ `0x00bdc760` | `+0x98` |
| draw construct | UpdateDrawConstruct_ `0x00bdc810` | `+0xcc` |
| destruct | UpdateDestruct_ `0x00bdc8d0` | `+0x6c` |
| draw destruct | UpdateDrawDestruct_ `0x00bdc990` | `+0xd0` |
| calc | `0x00bdbd80` | `+0x78` |
| type 0x12 | `0x00bdb6b0` | `+0xb0` |

CreateUnitNode_Static at `0x00bcdda0` creates the control nodes of a unit, resolves
their links through `0x00bdbf10` and runs construct for each node whose
descriptor has a construct slot. A failed construct logs
`[CreateUnitNode_Static] control construct error.` and sets the creation status to
2.

## Boundaries

- No effect was played back. Nothing here shows what a rendered frame looks like.
- The upstream tick-delta source, the time scale at effect `+0xd4` and
  the registration of selected child unit nodes for the unit pass are UNKNOWN. The
  [emitters page](vfx-generate-emitters.md) records the spawn of child units and
  the graph time.
- The action and combat effect names, the instance link and the order in which
  the Qix manager builds resources are not followed.
- The calc bodies of the control modules are not read except for the DrawResource
  module on the next page and the emitter and receiver modules on the
  [emitters page](vfx-generate-emitters.md).

## Verification

```text
python tools/verify_vfx_effect_runtime.py --exe orig/ffxivgame.exe
python tools/test_vfx_effect_runtime.py
```
