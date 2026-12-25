# Scene resource nodes, deferred steps and memory budgets

This page records how the retail 1.23b client turns one loaded resource into a
tree of scene graph nodes, how it resolves references between nodes, how it
spreads node work over frames, when it releases nodes, and what its memory
balancers do. The reviewed `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
15996808 bytes and image base `0x00400000`. All addresses are virtual
addresses in that image.

Class names come from the image's RTTI. Statements marked I are inferences and
statements marked U are unknown. Every other statement was read from
instructions. All results are static. No client was run.

Related pages own the parts that this page does not repeat:

- [RES directory semantics](res-directory-semantics.md) owns the container
  directory, child names, skipped entries and ID replacement data.
- [BGChip instance resource setup](bgchip-instance-resource-setup.md) owns the
  packed construction call chain and the layout acquisition states.
- [Resource factory registration](resource-factory-registration.md) owns the
  factory map and five of its keys.
- [Resource load queue](resource-load-queue.md) owns the file thread.
- [Frame task phase table](../script/frame-task-phase-table.md) owns the frame
  phases named below.

## Entry points

`ResourceSceneGraph` has vtable `0x0109D174`. `RaptureResourceSceneGraph` has
vtable `0x00FE96FC` and shares these slots:

| Slot | Function | Role |
|---:|---|---|
| 1 | `0x00A63840` | Build from a memory handle and return a status |
| 2 | `0x00A642F0` | Build from a memory handle and return the root node |
| 3 | `0x00A63A80` | Copy caller bytes, or wrap them in place when attribute byte `+0x15` is set, then call slot 1 with async handle 0 |
| 4 | `0x00A63760` | Copy caller bytes, then call slot 2 |
| 6 | `0x00A63590` | Open an async handle |
| 7 | `0x00A635B0` | Close an async handle |

Slot 1 returns 0 for success, 1 for pending and 2 for an error. It returns 1
when slot 2 gave no node and the async handle has no error flag
(`0x00A6388E..0x00A638A0`).

## From bytes to nodes

`0x00A642F0` tests for a PWIB wrapper at `0x00A6446F` and continues with the
wrapped first block when it finds one. The data must then start with `SEDB`
(`0x00A64525..0x00A64547`). Other data gives a null result (`0x00A64898`).

The next four bytes select the path:

| Input | Result | Locator |
|---|---|---|
| Type starts with `RES` or `res` | Container tree | `0x00A64552..0x00A64575` |
| Any other type | One node from the factory for the lowercase packed tag | `0x00A646E0..0x00A6470E` |
| Null address or zero size | One plain `ResourceRoot` | `0x00A6489F..0x00A64919` |

A null parent argument selects the graph root at graph `+0x08`
(`0x00A643E6`). A container root is appended to the parent as soon as it is
created, through `0x00A440F0` inside `0x00A44220`. The other two results are
appended by `0x00A649E0` at `0x00A64814` and `0x00A64919`.

### Two passes over a container

The container is walked twice when a resource attribute record is present. The
caller can supply that record. For a PWIB input whose second view is created,
`0x00A644BB..0x00A644C9` substitutes a local one. The passes are:

1. The first pass at `0x00A645D4` uses a `ResourceNodesAllocator` (vtable
   `0x0109D078`) that only adds up sizes. Its node is released at `0x00A645DE`.
2. One block of the total size is allocated with the tag
   `CDev.Engine.Fw.ResourceNodes` (`0x00A645E7..0x00A6460E`).
3. The second pass at `0x00A64628` builds the nodes inside that block.
4. `0x00A64645..0x00A64651` checks that the used size equals the counted size.

Without that record there is one pass (`0x00A646A5`).

### Order

The dispatcher `0x00A3BF10` creates the container root first (`0x00A3BF72` or
`0x00A3BFB1`). It then creates the children in directory order
(`0x00A3BFE7..0x00A3C1A6`). `0x00A3B950` appends each child at the end of its
parent's sibling list. For a nested `bin` or `trb` child all three create slots
of the factory, `0x00A3D700`, `0x00A3D880` and `0x00A3D7D0`, run the same
dispatcher. Its subtree is therefore built before the next sibling.

### Common node fields

| Offset | Content |
|---:|---|
| `+0x04` | Reference count and two ownership bits |
| `+0x14` | Parent |
| `+0x18` | First child |
| `+0x1C` | Next sibling |
| `+0x20` | 16-byte ID |
| `+0x30` | Type key |
| `+0x34` | Size in the low 31 bits |

`0x00A3BA00` uses the three links, `0x00A3DD80` uses the ID and the type, and
`0x00A642F0` writes the size.

### Factory for each child kind

The key is the child tag packed as a number. `0x00A63D10`, the
`ResourceSceneGraph` constructor, registers these factories. The `veff`, `vins`
and `leaf` classes and their application replacements are in
[VFX and QIX resource container](vfx-qix-resource-container.md).

| Tag | Factory | Factory vtable | Locator |
|---|---|---|---|
| `phb` | `PhysicsResourceNodeFactory` | `0x0109D08C` | `0x00A63DF4` |
| `sscf` | `SoundResourceNodeFactory` | `0x0109D10C` | `0x00A63E68` |
| `vmdl` | `Qix::Factory::ModelResourceNodeFactory` | `0x00FE93EC` | `0x00A63FD4` |
| `vtex` | `Qix::Factory::TextureResourceNodeFactory` | `0x00FE940C` | `0x00A6402F` |
| `ccb` | `CameraResourceNodeFactory` | `0x010957E8` | `0x00A640A3` |
| `scb` | `CutSceneResourceNodeFactory` | `0x0109D12C` | `0x00A64117` |
| `mcb` | `CutSceneResourceNodeFactory` | `0x0109D12C` | `0x00A6418B` |
| `acb` | `CutSceneResourceNodeFactory` | `0x0109D12C` | `0x00A641FF` |
| `lyb` | `LayoutResourceNodeFactory` | `0x010A3124` | `0x00A64282`, key read by `0x00A930C0` |

The renderer registers the next group. The `txb` entry is covered in
[GTEX and PWIB loader fields](gtex-pwib-loader.md).

| Tag | Factory | Factory vtable | Locator |
|---|---|---|---|
| `wrb` | `ModelResourceNodeFactory` | `0x010F2BC8` | `0x00C4ABE9` |
| `dds` | `TextureResourceNodeFactory` | `0x010F2C24` | `0x00C4AC5F` |
| `txb` | `TextureResourceNodeDDXFactory` | `0x010F2C44` | `0x00C4ACD5` |
| `sdrb` | `MaterialResourceNodeFactory` | `0x010F2C64` | `0x00C4AD4B` |
| `ucb` | `ShaderCodeResourceNode::Factory` | `0x010F2CAC` | `0x00C4ADC1` |
| `sdw` | `MaterialResourceNodeFactory` | `0x010F2C64` | `0x00C4AE37` |
| `pbs` | `PRTBlockSetResourceNodeFactory` | `0x010F2CCC` | `0x00C4AEAD` |
| `prt` | `PRTStreamResourceNodeFactory` | `0x010F2D14` | `0x00C4AF23` |

A child still gets a node when no factory fits. The wrapper `0x00A44660` uses
`DefaultResourceNodeFactory` (vtable `0x0109A690`) when the child length is not
positive (`0x00A4469F`), or when the key is absent or its stored factory is
null (`0x00A446D4`). The view form `0x00A44730` applies the same rule at
`0x00A4479C` and `0x00A447CE`.

## References between nodes

### Lookup

`0x00A3DD80` is the match test. An all-zero ID never matches. The type must be
equal, unless the requested type is 0. The test compares the node ID first and
then the node name cut to 16 bytes.

| Function | Search |
|---|---|
| `0x00A3DF70` | Direct children, in sibling order |
| `0x00A3DEE0` | All descendants, depth first |
| `0x00A3D970` | First node of one type, depth first |

Each function tests the starting node first unless its last argument is nonzero.
Each of them returns the first match, or null. The two deep searches keep at
most 64 pending siblings. `0x00A3D970` drops further siblings without an error
(`0x00A3D9A7`).

`RaptureReferenceResource` slot 4, `0x00857B20`, searches its attached nodes in
index order. It falls back to the second root of the graph at `+0x0C` through
`0x007CB890`. The base slot 4, `0x00A6A920`, uses the opposite order. It asks
the graph first and its attached nodes second. The byte at `0x012F04F8` guards
the graph step, and its stored value in the image is 1.
[Region auxiliary resource](region-auxiliary-resource.md) describes how nodes
are attached.

### Reporting references

Node slot 9 reports the references of a node to an `IReferenceRequestListener`
(vtable `0x00FBF784`). The base method and the `bped` override are on the
[directory page](res-directory-semantics.md). Three more classes override it:

| Class | Slot 9 | Reported references |
|---|---|---|
| `ModelResourceNode` | `0x00C75F80` | Entries from arrays of 16-byte IDs (`0x00C7606E`) |
| `MaterialResourceNode` | `0x00C79080` | Parameter entries whose first byte is 2 and whose ID is nonzero (`0x00C791DA`) |
| `ShaderCodeResourceNode` | `0x00C79B50` | None |

The listener receives two ID and type pairs. The model and material methods do
not test the listener's result. After `0x00C7606E` and `0x00C791DC` they
continue with the next entry. A missing reference therefore does not stop the
walk.

### When a drawable collects its resources

`InstanceCreator::ResourceFinder` resolves references when a drawable is
created, not when a container is parsed. Its constructor `0x00C524A0` runs
`0x00C52260` for each supplied resource. That function walks the tree twice
with `0x00A44BF0`. The first walk uses a `TraverserCounter` visitor, and its
counts reserve space in the finder's lists (`0x00C522AD..0x00C522F2`). The
second walk visits each node through `0x00C52B20`.

`0x00C52560` sorts a visited node into a list by class. If the finder has a
provider, it then calls slot 9 of that node with the finder as listener
(`0x00C526BD..0x00C526CE`). A resolved node goes through the same function, so
references are followed recursively. For a `bped` node `0x00C52560` stores the
payload address at finder `+0x10` (`0x00C526A9..0x00C526B5`).

The listener method `0x00C52860` handles one reference:

1. An all-zero first ID returns false (`0x00C5286D..0x00C52888`).
2. For `sdrb`, `dds` and `txb`, an equal entry that is already in the list
   returns true without a new lookup (`0x00C52890..0x00C529E3`).
3. The provider's slot 1 gets the ID pair and both types (`0x00C52A49`).
4. If the provider returns null and a `bped` payload was stored, `0x00A3E490`
   looks up a replacement for the first ID. It looks up the second ID only when
   the first has no entry. If one of them has an entry, the provider is asked
   once more (`0x00C52A4F..0x00C52A99`).
5. If the result is still null, the method returns false and adds nothing
   (`0x00C52A9D`).
6. A found node is passed to `0x00C52560` (`0x00C52B09`).

So a missing dependency leaves a gap in the finder's lists. It raises no error
in this path. How a drawable looks with such a gap is U.

### When the layout requests a texture

`BaseObjectResourceBindInfo` is another listener. Its method `0x0064CA70`
accepts `sdrb` references without work (`0x0064CA89..0x0064CAAD`) and rejects
every type except `txb` (`0x0064CAB7`). For a `txb` reference it does this:

- Unless the byte at `+0x8E` of the owner is set, it looks the name up in a
  table through `0x0079A490`. It returns false when the lookup gives null
  (`0x0064CB0F..0x0064CB33`).
- It returns false when `0x00648C70` finds an existing entry for the texture
  (`0x0064CB42..0x0064CB49`).
- It searches the direct children of one shared graph root through
  `0x00A3DF70` (`0x0064CB70`).
- A found node is retained by `0x00A3E670` and stored in a new entry
  (`0x0064CBEB..0x0064CC17`).
- A missing node starts a load request through `0x006524D0` and creates an
  entry without a node (`0x0064CBAE..0x0064CBE4`). A set flag byte at `+0x90` of
  the owner prevents the request (`0x0064CB8E`).

`0x00642990` makes this report. `0x00649160` calls it after it has installed a
`trb` root (`0x006496E7..0x006496FC`), and a second direct call is at
`0x0064EF46`. It first calls `0x007CB310`, which
searches the tree for a `txb` node. If one exists, no references are reported
(`0x006429A8..0x006429B1`).

### Material and shader code

The deferred step of a material, `0x00C79440`, looks for a `ucb` node below its
parent (`0x00C794B4`). When it finds none it passes null and continues
(`0x00C794BB`).
[Shader container program selection](shader-container-program-selection.md)
describes the consumer.

## ResourceAsyncManager

The object has vtable `0x0109A5A8` and constructor `0x00A43BD0`. The constructor
stores the object in global `0x013654E4` (`0x00A43C4F`).

### What is queued

An async handle is a small numbered record. `0x00A438E0` creates one with the
highest existing number plus one. The record is a `HandleInfo` (vtable
`0x0109A490`):

| Offset | Content |
|---:|---|
| `+0x08` | 16-byte label |
| `+0x18` | Complete |
| `+0x19` | Root is not claimed yet |
| `+0x1A` | Tree construction was started |
| `+0x1B` | Error |
| `+0x1C` | Root node |
| `+0x20` | Head of the node chain |

`0x00A43200` puts a node at the head of the current handle's chain. The chain
is therefore walked from the newest node to the oldest. The queue holds nodes
that need a later step. It does not hold file reads.

These node classes have a step in slot 6 and a completion test in slot 7:

| Node class | Slot 6 | Slot 7 |
|---|---|---|
| `ModelResourceNode` | `0x00C75840` | `0x00C78350`, byte `+0xD0` |
| `TextureResourceNodeDDX` | `0x00C787F0` | `0x00C78F30`, byte `+0x5C` |
| `MaterialResourceNode` | `0x00C79440` | `0x00C79A30`, byte `+0x48` |
| `PRTStreamResourceNode` | `0x00C7A3E0` | `0x00C7AB20`, byte `+0x40` |
| `MccResourceNode` | `0x00A22900` | `0x00A23200`, bits of `+0x54` |
| `AnimationResourceNode` | `0x00A315C0` | `0x00A31C20`, bits of `+0x58` |

`AccResourceNode` and `CutSceneResourceNode` have their own steps, `0x00A23AA0`
and `0x00A24DE0`, and share slot 7 with `MccResourceNode`. The base
`ResourceNode` uses `0x00B73290` for both slots. That function always returns
true.

### Without a handle

After it queues itself, a constructor asks `0x00A42D50`. The answer is true when
there is no manager or the current handle number is 0. In that case
`0x00A42C90` sets a bypass flag and repeats slot 6 until it returns 1. The node
is then finished inside its constructor, on the calling thread.

### With a handle

Slot 1 makes its handle argument the current one through `0x00A42CE0`
(`0x00A63855`) and clears it at the end (`0x00A638CA`). The call at `0x00A63855`
is the only direct one that passes a caller's handle. The other four pass 0.

While a handle is current, `0x00A642F0` sets `+0x1A` before it builds the tree
(`0x00A643D6`). It then stores the root in the handle and returns null to its
caller (`0x00A64832..0x00A64842`). A later call with the same handle returns the
root only after the handle is complete (`0x00A432C0`, `0x00A43350`,
`0x00A43370`).

`0x00A43410` advances the handles. Its only direct call is `0x00A4899A`, in the
function that `SceneThreadImpl` calls at `0x004E89FA` for
`UPDATE_FRAMEWORK_END`. The steps therefore run on the thread that runs that
phase, not on the file thread. The function works as follows:

1. It clears the elapsed time and visits the handles in rising number order.
2. It calls slot 6 of a chained node (`0x00A435ED`).
3. After a true result it asks slot 8 for an error. A true answer sets the error
   byte. The chain entry is then removed (`0x00A436C2..0x00A436F4`). A handle
   with an error is also taken out of the handle map, without deletion, if the
   budget test still passes (`0x00A43876..0x00A43899`).
4. A false result keeps the entry for a later call (`0x00A436FC..0x00A4370C`).
5. The handle is complete when its chain is empty and byte `+0x1A` is set
   (`0x00A43731..0x00A4373D`).

Slot 8 is `0x005C5C80`, which always returns false, in every `ResourceNode`
class of the RTTI catalog. No class that takes the error branch was found.

The constructor sets the time budget to 2000 microseconds (`0x00A43C05`).
`0x00A42D00` lets work continue while the elapsed time is at most 8/10 of the
budget, which is 1600 microseconds. The bypass flag or a negative budget removes
the limit. This is a test between steps, so one long step can pass the limit.

A model checks the budget between meshes and between submeshes. It resumes at
the submesh index in node `+0xCC` and sets byte `+0xD0` after the last mesh
(`0x00C75BC7`). A `txb` step sets byte `+0x5C` at `0x00C78825`, before it knows
whether the texture was created. Byte `+0x5C` therefore proves that the step
ran, not that a texture exists.

### Ready to draw

No single ready-to-draw flag was found in this code. Three separate conditions
were read:

- The node's own step has run, as reported by slot 7.
- Every chained node of the handle has finished, as reported by the handle.
- The layout holds a non-null root. `0x00649160` stores the root only for a
  non-null result of graph slot 2 (`0x006495A8`, `0x00649686`).

The layout path does not wait for the second condition. `0x00649160` opens a
handle through graph slot 6 (`0x0064949B..0x006494A3`) and closes it through
slot 7 before it stores the root (`0x00649626`). Between them it calls slot 2,
which takes no handle, and no direct call makes the opened handle current.
I: the current handle is 0 at that point, so each constructor finishes its own
step and the returned tree has no pending node. A null root leads to the failure
return at `0x00649747`.

`RaptureResourceSceneGraph` slot 23, `0x007CBDF0`, passes a caller's handle to
slot 1 (`0x007CBE5C`). No caller with a nonzero handle was identified, so the
use of the time-sliced path at run time is U. The
[BGChip page](bgchip-instance-resource-setup.md) continues from the stored root.
No draw-side reader of slot 7 was identified (U).

## Release

`0x00A3E670` adds a reference and `0x00A3E680` removes one. The low 30 bits of
node `+0x04` hold the count. When the last reference goes, the top two bits
select the action:

| Bit 31 | Bit 30 | Action |
|---:|---:|---|
| 0 | any | Destroy the node and free its memory |
| 1 | 1 | Destroy the node and keep its memory |
| 1 | 0 | Nothing |

`0x00A44606..0x00A44613` sets both bits on a child through `0x00A3E6D0` and
`0x00A3E700`. `0x00A44292..0x00A4429F` does the same for a container root. I:
these are the nodes that live inside the shared block of the two-pass build.

A parent owns one reference to each child. `0x00A3B950` takes it and
`0x00A3B820` gives it back on detach. The node destructor reaches `0x00A3BA00`,
which unlinks the node and releases every child in order. If a child still has
other references it survives without a parent, and the function reports a
`DagNode::Clear()` message (`0x00A3BA56..0x00A3BA9A`).

Other owners release as follows:

- `RaptureResourceSceneGraph` slot 8, `0x007CB0F0`, detaches a node from its
  parent.
- `ReferenceResource` retains a node on attach (`0x00A6ABE0`).
- A closed handle releases a root that nobody claimed (`0x00A43CD0`). That
  destructor does not read the chain at `+0x20`. Entries that are still chained
  are not deleted there, and the update can no longer reach them.
- At the end of its update the async manager frees each listed memory block
  whose own count is zero or less (`0x00A43070`).

No timer and no least-recently-used rule was seen in these functions.

## Memory balancers

### Objects and budgets

`0x00609AA0` creates two balancers. Its only direct call is `0x004EAAF1`, in the
`SceneThreadImpl` constructor.

| Balancer | Global | Budget | Origin |
|---|---|---:|---|
| `VfxResourceMemoryBalancer` | `0x0133DCEC` | `0x7FFFFFFF` | Literal at `0x00609AE7` |
| `VfxInstanceMemoryBalancer` | `0x0133DCF0` | `0x7FFFFFFF` | Literal at `0x00609B2F` |

`BaseResourceMemoryBalancer` has no budget of its own. Its constructor
`0x00609160` takes the value as an argument, and the only direct caller is the
VFX resource constructor (`0x00609A3D`). No separate balancer for base resources
is created here. Both budgets are 2147483647 bytes, so they set no practical
limit (I). No configuration read supplies them.

### Admission

Slot 1, `0x00609C40`, admits a request when the budget is at least the used
counter plus the requested size. The compare is unsigned.

`0x0079A6C0` asks the VFX resource balancer before it allocates a file buffer.
It does so only when the destination root is named `Res.BgEffect`
(`0x0079A6DA..0x0079A6E8`). Other roots allocate without a balancer
(`0x0079A754..0x0079A775`).

| Outcome | Action |
|---|---|
| Admitted and allocated | Call `0x00609000`, which only returns 1 |
| Admitted, allocation failed | Record the size as pending through slot 4 (`0x0079A730..0x0079A73D`) |
| Refused | Record the size as pending through slot 4 (`0x0079A741..0x0079A750`) |

Without a buffer the function returns 0 (`0x0079A778..0x0079A784`). None of the
functions read here adds to the used counter. I: in practice a failed allocation
starts an eviction, not the budget value.

### Eviction of VFX resources

`0x00608B80` runs slot 2 of the VFX resource balancer. `SceneThreadImpl` calls
it at `0x004E89C3` in the `UPDATE_FRAMEWORK` phase. The work is in `0x006095F0`:

1. It returns when nothing is pending or a pass is still cooling down
   (`0x00609629..0x0060963D`).
2. It lists the objects at world `+0x84` with their squared distance to the
   position at world `+0x64`, offsets `+0x330..+0x338`
   (`0x006096DC..0x0060979E`). I: that position belongs to the camera.
3. It sorts the list by rising distance (`0x006097ED`) and walks it from the
   far end (`0x006098C6`).
4. `0x00635220` goes through the object's entry list. It selects entries whose
   resource has the object's value `+0xDC` at `+0x74` and a state of 5, 6 or 7
   at `+0x6C`, and calls their slot at `+0x34`. If it selected any,
   `0x006095F0` calls `0x0065DB50` and adds the returned number of bytes
   (`0x006098F0..0x00609900`).
5. It stops for one pending request when the freed bytes reach the requested
   size (`0x0060991A`). A surplus is carried to the next request
   (`0x00609958`), which starts again from the far end.
6. It sets the cooldown at `+0x40` to 2 (`0x00609988`).

`0x0065DB50` leads to `0x00844D40`. That function walks the lists with
indexes 5, 6 and 7. For an entry whose count at `+0x04` is 1 and whose slot at
`+0x2C` returns true, it calls the slot at `+0x34` and adds the result to the
byte total (`0x00844E06..0x00844E7D`). I: that slot releases the entry's memory.

`0x00608BA0` runs slot 3, `0x00608EA0`, in the `INTERVAL_FRAMEWORK` phase. It
lowers the cooldown and clears the pending list when the cooldown reaches 0.

### Eviction of VFX instances

Slot 2 of the VFX instance balancer, `0x00609200`, uses the same distance order.
Its first argument is a size. It does not read its second argument. It stops
effects through `0x006352D0`, farthest object first, and measures the drop of
its own used counter after each object (`0x006094C2..0x006094D8`). It returns
true when the drop reaches the size. The callback `0x00634880` skips effect
clips whose ID equals the value of global `0x01367F78`, which `0x00BB3590`
reads.

No code was found that changes this counter. The global `0x0133DCF0` is
referenced directly only by setup, the world setter `0x00608CB0` and teardown.
No caller of this eviction was found, so its use at run time is U.

## Unknown

- The meaning of states 5, 6 and 7 in the eviction path.
- The keys of the animation factories.
- Which callers, if any, build a resource with a nonzero async handle.
- The bodies of the `AccResourceNode` and `CutSceneResourceNode` steps.
- Whether anything outside the functions named here changes the time budget or
  the used counters.
- What a drawable shows while a texture or material is missing.

## Method and limits

The addresses were read as x86-32 instructions with Capstone 5.0.7 on Python
3.10 from the image identified above. Virtual calls were joined through the
image's vtables. Direct call lists cover `E8` and `E9` instructions only, so an
indirect caller can be missing from an "only direct call" statement. No
installed resource file was opened for this page. The result describes code
paths, not observed frames, timings or memory use.
