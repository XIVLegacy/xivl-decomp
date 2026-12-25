# Cutscene UI and widget clip callbacks

This page records the native fire contract of the Lua callbacks that the
cutscene manager element raises on the `CutScene` script control, plus
`_onCutScenePreview`, which the same element raises on the `Debug` control.
For each callback it names the routine that holds the name literal, the
route from the scheduler object that posts the event, the receiver and the
operands.

Four of the fires are owned by existing pages and are only linked here:

| Callback | Routine | Owner |
| --- | --- | --- |
| `_onInitializationClip`, `PreviewSetupClip` form | `0x006FBCC0` | [Preview setup event and callback arguments](../resource/cut-preview-event-consumer.md) |
| `_onShowUIClip` | `0x006FC080` | [Caption inputs](../resource/cut-caption-actor-bindings.md) |
| `_onHideUIClip` | `0x006FC260` | [Caption end and hide route](../resource/cut-caption-actor-bindings.md#caption-end-and-hide-route) |
| `_onOpenUIClip` | `0x006FC5F0` | [Prompt request](cutscene-prompt-and-return-register.md#prompt-request) |

The operand appenders and their Lua types are in
[the operator vector](event-base-callback-arguments.md#operator-vector). The
receiver is the first Lua argument. Operand lists below exclude it.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, PE32 x86, image base `0x00400000`,
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs.

Instructions were read with `llvm-objdump -d` over the cited ranges. Strings,
pointer cells, vtable cells and RTTI type descriptor names were read from the
file with python3, using the PE section table for the VA to file offset map.
Reference sets come from a python3 scan of the file: every `E8` or `E9` rel32
in `.text` that resolves to the target, and every absolute dword equal to the
target. A scan of that kind does not find a call made through a register or a
vtable slot. Two empty reference sets were repeated with the zword `xrefs`
tool, which reported the same result and the same limit. Class names for
vtables come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`. No client code ran.

## Verdict

| Claim | Tier |
| --- | --- |
| Each of the eight name literals has exactly one data reference, except `_onInitializationClip` and `_onFinalizeClip`, which each exist twice with one reference per copy | STATIC |
| `LuaActorImpl` slots 28 to 34 are the entry points of the six clip callbacks that have a slot of their own, with two slots for `_onInitializationClip`. Slot 35 is the scene result entry. Slot 36 is a bare `ret 8` on `LuaActorImpl` and the `_onCutScenePreview` entry on `NullActorImpl` | STATIC |
| `_onInitializationClip` has a second form, raised by slot 29 `0x0075D860` through `0x006FBE80`, with operands `"Personage"` and one integer array | STATIC |
| `0x006FBE80` allocates the `InitializationClipArguments` object (vtable `0x00FD6178`, `0x68` bytes) and stores it at CutScene `+0x68`. The object holds a dword vector at `+0x04` and a `Utf8String` at `+0x14` | STATIC |
| The integer array reaches Lua as one table with keys 1 to n | STATIC for the converter body, INFERRED for the Lua API identity of its three helpers |
| The `Personage` list is posted at scene setup from a vector on the cut manager actor that the `RaptureProxyActor` constructor fills, one dword per admitted proxy actor | STATIC |
| The list entries are actor class numbers | INFERRED |
| `_onFinalizeClip` is raised only from `0x006FB9C0`, in the `PreviewSetupClip` form when the stored owner string is not empty and then in the `Personage` form. It has no implementation slot or dispatcher arm of its own | STATIC |
| `0x006FB9C0` runs on a scene result whose boolean is true and on CutScene slot 5 teardown | STATIC |
| `_onShowWidgetClip` carries a string and an int, `_onHideWidgetClip` a string. Both come from a `RaptureSetParamClip` whose text is `lua/show/<name>[/<number>]` or `lua/hide/<name>` | STATIC for the routes, INFERRED for the number parse |
| `_onCutScenePreview` (`0x00FD4768`) is raised only by `0x006FD790`, on the control named `debug`, with a string and an int | STATIC |
| The route into `0x006FD790` takes no debug command text. Its one referenced entry is the selector 5 arm of the cut manager element, and it is reached only through slot 36 of `NullActorImpl` | STATIC |
| No direct reference reaches the one routine that posts selector 5 to that element | STATIC for the direct reference set, UNPROVED for reachability |

## Literals and firing routines

STATIC. The literals sit in one block of `.rdata`. Each has one data
reference, a pushed immediate.

| Literal | VA | Reference | Routine |
| --- | --- | --- | --- |
| `_onFinalizeClip` | `0x00FD462C` | `0x006FBAB3` | `0x006FB9C0` |
| `_onFinalizeClip` | `0x00FD463C` | `0x006FBBB5` | `0x006FB9C0` |
| `_onInitializationClip` | `0x00FD464C` | `0x006FBDF6` | `0x006FBCC0` |
| `_onInitializationClip` | `0x00FD4664` | `0x006FC001` | `0x006FBE80` |
| `_onShowUIClip` | `0x00FD467C` | `0x006FC1EE` | `0x006FC080` |
| `_onHideUIClip` | `0x00FD468C` | `0x006FC328` | `0x006FC260` |
| `_onShowWidgetClip` | `0x00FD469C` | `0x006FC460` | `0x006FC3A0` |
| `_onHideWidgetClip` | `0x00FD46B0` | `0x006FC57F` | `0x006FC4D0` |
| `_onOpenUIClip` | `0x00FD46C4` | `0x006FC9F7` | `0x006FC5F0` |
| `_onCutScenePreview` | `0x00FD4768` | `0x006FD8C6` | `0x006FD790` |

Two more strings in the block are reached through pointer cells, not pushed:
cell `0x012BFB54` holds `0x00FD460C` (`PreviewSetupClip`) and cell
`0x012BFB58` holds `0x00FD4620` (`Personage`). Each cell is read twice, once
by an initialization routine and once by the finalize routine
(`0x006FBD62` and `0x006FBA5C` for the first cell, `0x006FBF68` and
`0x006FBB5F` for the second).

## Implementation slots and bridges

STATIC. The cut manager element reaches its script side through the actor
implementation holder at element `+0x80`. The
[preview consumer page](../resource/cut-preview-event-consumer.md#implementation-holder-and-slot-28)
describes the holder and slot 28. The same pattern covers the following
slots of the `LuaActorImpl` vtable `0x00FDFB2C`. Every wrapper passes
implementation `+0x04` and the script control at implementation `+0x08` to a
bridge, and every bridge except the slot 28 one casts the control from
`ActorBase` (type descriptor `0x01270964`) to `CutScene` (`0x012C17AC`) with
`__RTDynamicCast` (`0x009DA6CC`) and returns without a call when the cast
fails.

| Slot | Cell | Wrapper | Bridge | Routine | Element thunk |
| ---: | --- | --- | --- | --- | --- |
| 28 | `0x00FDFB9C` | `0x0075D830` | `0x008A3960` | `0x006FBCC0` | `0x00574E10` |
| 29 | `0x00FDFBA0` | `0x0075D860` | `0x008A3990` | `0x006FBE80` | none, `0x00578680` calls `+0x74` at `0x005786E7` |
| 30 | `0x00FDFBA4` | `0x0075D890` | `0x008A39E0` | `0x006FC080` | owner page |
| 31 | `0x00FDFBA8` | `0x0075D8D0` | `0x008A3A40` | `0x006FC260` | `0x00574E20` |
| 32 | `0x00FDFBAC` | `0x00759940` | `0x008A3AA0` | `0x006FC3A0` | `0x00574E30` |
| 33 | `0x00FDFBB0` | `0x007599E0` | `0x008A3B00` | `0x006FC4D0` | `0x00574E40` |
| 34 | `0x00FDFBB4` | `0x0075D900` | owner page | `0x006FC5F0` | owner page |
| 35 | `0x00FDFBB8` | `0x0075D950` | `0x008A3910` | `0x006FBC50` | `0x00574E50` |
| 36 | `0x00FDFBBC` | `0x00759A50` | none | none, the body is `ret 8` | `0x00574E70` |

Each firing routine has one direct caller, its bridge (`0x008A396E`,
`0x008A39BB`, `0x008A3AD0`, `0x008A3B2B`, `0x008A3940`). `0x006FB9C0` has two,
given below.

The `NullActorImpl` vtable `0x00FE02AC` holds a bare return in slots 28 to 35
(`0x0075ACF0`, `0x0075AD00` and the cells up to `0x0075AD60`), so an element
with no script control raises none of the clip callbacks. Its slot 36, cell
`0x00FE033C`, is `0x0075AD70`, the `_onCutScenePreview` entry.

## Dispatcher arms

STATIC. The cut manager element consumer `0x00566740` indexes the table at
`0x00566854` with the selector less 4. The arms that end in a callback on this
page are:

| Selector | Cell | Arm | Handler | Slot reached |
| ---: | --- | --- | --- | --- |
| 5 | `0x00566858` | `0x0056676E` | `0x00565910` | 36 |
| 9 | `0x00566868` | `0x005667CD` | `0x00565760` | 28 for leading word 0, 29 for leading word 1 |
| `0xD` | `0x00566878` | `0x00566842` | `0x0055FD00` | 32 or 33 |

Selector 4, cell `0x00566854`, reaches `0x00563D70` and slot 35. That route is
in [the scene result transport](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport).

## _onInitializationClip, Personage form

### Producer

STATIC. `RaptureProxyActor` constructor `0x00622DC0` resolves the cut manager
actor M the same way the clips do and then appends one dword to the vector at
M `+0x1F0` through `0x0061AF30` (`0x00622E32..0x00622E91`). `0x0061AF30`
returns when its M argument is null and otherwise appends the dword to that
vector through `0x00559540` (`0x0061AF45..0x0061AF4B`). The append is skipped
when either of two tests returns true:

| Test | Locator | True when |
| --- | --- | --- |
| `0x00622B90` | `0x00622B96..0x00622BC3` | The record has flag bit 1 (mask `0x02` in the byte at `+0x20`) and the compare routine `0x009D244E` returns 0 for its name at `+0x24` against `caster` (cell `0x012B7F38`), or the bit is clear and `u32(ActorData+0x24)` is `0x2754` |
| `0x00622BD0` | `0x00622BD6..0x00622C03` | The same with `target` (cell `0x012B7F3C`) and `0x2753` |

The appended value comes from `0x00622C10`, which calls slot 5 of the
interface at ProxyActor `+0x60`. It returns `0xFFFFFFFF` for a null result or
a result whose first dword is not 2, and otherwise the result's second dword
(`0x00622C10..0x00622C2B`). When that value is zero the constructor instead
passes the binding name from `0x00622C90` to the CRT routine at `0x009D6FDD`
and appends its result (`0x00622E79..0x00622E88`). The binding name is the
decimal text documented in
[the proxy actor names page](../resource/cut-proxy-actor-names.md).

INFERRED. `0x009D6FDD` is a decimal string to integer conversion, and the
first dword and second dword of the slot 5 result are the bind query kind and
class word that the same page lists at record `+0x2C` and `+0x30`. Under that
reading each entry is the actor class number of one proxy actor. The retained
Lua body compares each entry with 19999 and passes larger ones to an actor
class sheet loader, per `xivl-client-scripts:docs/cutscene-initialization-callback.md`,
which fits the same reading.

### Post at setup

STATIC. The setup helper `0x0061C8A0`, described in
[setup and indexed writes](../resource/cut-caption-actor-bindings.md#setup-and-indexed-writes),
calls `0x00611BA0`. That routine passes the begin pointer and count of the
M `+0x1F0` vector, or two zeros when the vector is empty, to `0x0061EFC0`
(`0x00611BA6..0x00611C1C`).

`0x0061EFC0` returns without posting when the first byte of the name at
M `+0x181` is `0x2A`, or when the names at M `+0x181` and M `+0x1A1` differ
(`0x0061EFC9..0x0061EFFD`). Otherwise it posts selector 9 through
`0x007CE7B0` with a record of `0x28` bytes (`0x0061EFFF..0x0061F029`):

| Offset | Value |
| ---: | --- |
| `+0x00` | Literal 1 |
| `+0x04` | Begin pointer of the M `+0x1F0` vector |
| `+0x08` | Entry count |
| `+0x24` | Literal 0, the second argument of `0x0061EFC0` |

The record carries a pointer into the actor's vector, not a copy of the
entries.

### Element and argument object

STATIC. `0x00565760` returns when element `+0x80` is zero
(`0x00565787..0x00565793`). Its leading word 1 arm resizes the vector at element
`+0xDC` to the count, copies count dwords from the record pointer into it
(`0x005657B4..0x005657E8`), then calls `0x00568870` over the range, the
adjacent duplicate remover `0x005676C0` and an erase through `0x0071CC50`
(`0x00565818..0x00565860`). It then calls `0x00578680` with the element
vector. `0x00578680` copies the vector and calls implementation slot 29 with
the copy (`0x005786CF..0x005786E7`).

INFERRED. `0x00568870` is a sort, so the list that reaches the script is
sorted and free of duplicates. `0x005676C0` alone removes only adjacent equal
dwords (`0x005676C0..0x005676FE`).

STATIC. `0x006FBE80` takes the CutScene control in `ECX`, the handle from
implementation `+0x04` and the vector. It allocates `0x68` bytes
(`0x006FBEAE`) and constructs them with `0x00727640`, the only routine other
than the destructor `0x007276D0` that stores vtable `0x00FD6178`
(`0x0072766F`, `0x007276F9`). The RTTI catalog names that vtable
`Application::Lua::Script::Client::Control::CutScene::InitializationClipArguments`.

| Offset | Content | Locator |
| ---: | --- | --- |
| `+0x00` | Vtable `0x00FD6178`, one slot, the deleting destructor `0x00727750` | `0x0072766F` |
| `+0x04` | Vector of dwords, filled from the argument vector through `0x00726290`. The destructor frees it with a 4 byte element size | `0x00727693..0x00727696`, `0x00727715..0x0072772C` |
| `+0x14` | `Utf8String`, default constructed through `0x00445CF0`. It ends the object at `+0x68` | `0x007276A3..0x007276A6` |

`0x006FBE80` deletes any previous object at CutScene `+0x68`, stores the new
one there and sets byte CutScene `+0xC2` to 1 (`0x006FBEE9..0x006FBEFF`). The
CutScene constructor zeroes `+0x64`, `+0x68`, `+0xC0`, `+0xC1` and `+0xC2`
(`0x006DF43D..0x006DF461`). `0x006FBEFF` is the only store of a nonzero
immediate to a byte at displacement `0xC2` in `0x006D0000..0x00770000`. A
python3 scan of that range for `C6` and `88` byte stores with a 32 bit
displacement of `0xC2` also finds `0x00758AE8`, `0x00767813` and `0x0076CF87`.
The class of the base object at those three sites was not established, so no
clear of CutScene `+0xC2` is shown and none is excluded.

### Operands

STATIC. `0x006FBE80` appends the `Personage` string from cell `0x012BFB58`
through `0x00748DA0` (`0x006FBF63..0x006FBF92`) and then passes the object's
`+0x04` vector to `0x007490B0` (`0x006FBFA7..0x006FBFB2`).

`0x007490B0` appends one operand whose type is entry 12 of the operator table
(`0x007490D8..0x007490E9`), then appends the entry count and every entry as
int cells to the secondary list at operand vector `+0x10`
(`0x007490EE..0x0074916A`). The table builder `0x00CC9D60` gives entry 12 the
vtable `0x0110E118` (`0x00CCA17D`, the thirteenth append at `0x00CCA1A0`),
which the RTTI catalog names
`Component::Lua::GameEngine::Parameter::StackOperator<Component::Lua::GameEngine::IntegerArray>`.
`0x00748FB0` is
the same appender with a capacity reservation first.

The push converter of that type, vtable slot `+0x08`, is `0x00CFA640`. It
reads the count cell, calls `0x00CF3280` with the count and 0 and then
`0x00CF34C0`, then for each
entry pushes the index counted from 1 and the entry through `0x00CF3300` and
calls `0x00CF3400` (`0x00CFA716..0x00CFA7B6`). It returns 1. A count cell of
type 6 instead pushes one value through `0x00CF33A0` (`0x00CFA6C5..0x00CFA6D3`).

INFERRED. `0x00CF3280` is the table constructor, `0x00CF3300` the number push
and `0x00CF3400` the table store, as other pages read the same helpers. The
operand is then one Lua table with integer keys 1 to n.

The call is requested through `0x00CC7AD0` and `0x00CD0910`
(`0x006FBFB7..0x006FC026`), the form without a listener. The thread kind comes
from `0x00CD0A40` with the literals `0x0134BC68`, `0x0130CEE8` and
`0x01377ED4`. The `PreviewSetupClip` form passes `0x0134BC6C` in the first
position.

Resulting frame: `(self, "Personage", {id1, id2, ...})`.

### Order against the PreviewSetupClip form

STATIC. The `PreviewSetupClip` routine `0x006FBCC0` reads CutScene `+0x68`
and passes the owner string to `0x00447450` on that object's `+0x14` with no
null test (`0x006FBCEE..0x006FBCFC`). `0x006FBE80` is the only caller of the
constructor `0x00727640`, so the object exists only after `0x006FBE80` has
run for the same control.

INFERRED. The Personage record is posted at scene setup and the owner page
has a `RapturePreviewSetupClip` post at its begin tick, so the setup record
is posted first. The order in which the queue delivers them was not traced.

## _onFinalizeClip

### Routine

STATIC. `0x006FB9C0` takes the CutScene control in `ECX` and the handle in
its one stack argument. When byte `+0xC2` is zero it skips both fires
(`0x006FB9F7..0x006FB9FD`). Otherwise it loads the argument object H from
`+0x68` and reads the first byte of the string at H `+0x14`
(`0x006FBA03..0x006FBA0B`). H is not tested for null.

| Step | Locator | Observation |
| --- | --- | --- |
| First fire, only when that byte is nonzero | `0x006FBA57..0x006FBAD6` | Appends the `PreviewSetupClip` string from cell `0x012BFB54` and then the H `+0x14` string, both through `0x00748C80`. Requests `_onFinalizeClip` (`0x00FD462C`) through `0x00CC7A90` |
| Second fire, always | `0x006FBB59..0x006FBBD8` | Appends the `Personage` string from cell `0x012BFB58` through `0x00748C80` and the H `+0x04` vector through `0x00748FB0`. Requests `_onFinalizeClip` (`0x00FD463C`) through `0x00CC7A90` |
| Release | `0x006FBC02..0x006FBC11` | Calls H slot 0 with 1 when `+0x68` is nonnull, and zeroes `+0x68` |
| Tail | `0x006FBC14..0x006FBC27` | Calls `0x0076A7E0` with 0 on an object reached from the handle through `0x00CC7510`. Not traced |

Resulting frames, in this order:
`(self, "PreviewSetupClip", ownerString)` when a preview setup clip stored an
owner string, then `(self, "Personage", {id1, id2, ...})`.

`0x006FB9C0` does not write byte `+0xC2`, and the tail runs on every entry,
including the one that skips both fires. A second entry into `0x006FB9C0`
with `+0xC2` still 1 and no `0x006FBE80` in between would read through a null
H at `0x006FBA06`. Whether a second entry can happen was not traced.

### Callers

STATIC. The two direct callers are:

| Caller | Locator | Condition |
| --- | --- | --- |
| Scene result `0x006FBC50` | `0x006FBC62` | Its boolean argument is nonzero (`0x006FBC51..0x006FBC5F`) |
| CutScene slot 5 `0x006FCAA0` | `0x006FCAE8` | CutScene `+0xC0` is nonzero or `+0x64` is nonnull (`0x006FCAD1..0x006FCAE3`) |

`0x006FBC50` is reached through slot 35. The
[scene result transport](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport)
shows that result codes 0 and 3 pass boolean 1 and code 1 passes boolean 0, so
a result with code 1 raises no `_onFinalizeClip` on this route. Slot 5 is the
teardown that
[generic CutScene removal](airship-scene-sequence.md#generic-cutscene-removal)
describes.

No implementation slot and no dispatcher arm is specific to the finalize
fire. It rides on the scene result and on teardown.

INFERRED. The name describes the release of the initialization arguments at
the end of the scene.

## _onShowWidgetClip and _onHideWidgetClip

### Producer

STATIC. The `lua` root of `RaptureSetParamClip`, documented in
[the Lua pointer payload](../resource/cut-status-and-parameter-clips.md#lua-pointer-payload),
posts selector `0xD` with a 4 byte record that holds a pointer to the static
token vector `0x0133DE70`. The consumer of that record is the selector `0xD`
arm above.

### Element handler

STATIC. `0x0055FD00` returns when element `+0x80` is zero, when the vector is
empty or when it holds two tokens or fewer (`0x0055FD27..0x0055FD64`). Tokens
are `0x54` bytes apart. It compares token 1 byte by byte with the two strings
of the pointer table at `0x00FA4958`, `show` (`0x00FA33A8`) and then `hide`
(`0x00FA33A0`) (`0x0055FD91..0x0055FDDF`). No match returns.

| Token 1 | Locator | Call |
| --- | --- | --- |
| `show`, more than three tokens | `0x0055FE3C..0x0055FE5B` | `0x00574E30` with token 2 and token 3 |
| `show`, exactly three tokens | `0x0055FE62..0x0055FE93` | `0x00574E30` with token 2 and an empty string built from `0x00FA311A` |
| `hide` | `0x0055FDFE..0x0055FE35` | `0x00574E40` with token 2 |

Tokens after index 3 are not read. The handler reads the static vector when
the event is consumed, not when it is posted.

### Operands

STATIC. Slot 32 `0x00759940` passes its second string to `0x004553A0` with 0.
When that returns true it passes the same string and `0xA` to `0x004555A0` and
keeps the result. Otherwise the value is 0 (`0x00759975..0x00759992`).
`0x006FC3A0` appends the first string through `0x00748C80` and the value
through the int helper `0x00585020`, then requests `_onShowWidgetClip` through
`0x00CC7A90` (`0x006FC42B..0x006FC488`).

Slot 33 `0x007599E0` forwards its one string. `0x006FC4D0` appends it through
`0x00748C80` and requests `_onHideWidgetClip` through `0x00CC7A90`
(`0x006FC55B..0x006FC5A7`).

INFERRED. `0x004553A0` tests that the text is an integer and `0x004555A0`
converts it in base 10. Neither body was read past its prologue.

Resulting frames: `(self, widgetName, number)` for
`lua/show/<widgetName>[/<number>]` and `(self, widgetName)` for
`lua/hide/<widgetName>`. The script side of both callbacks for
`NpcSayWidget` is in [the NpcSay window chain](npcsay-window-chain.md).

## UI clip classes

STATIC for the call sites, read from the slot 1 bodies of the named vtables.
The tag strings and the three UI callbacks are on the owner pages. This table
only adds the two classes those pages do not name.

| Class | Slot 1 | Tag kind | Posts |
| --- | --- | --- | --- |
| `RaptureMesClip` (`0x00FFB0A4`) | `0x00813CF0` | 1, `Message` | Selector `0xA` through `0x00813F10` at `0x00813EB6`, or selector `0xB` through `0x00813F60` at `0x00813EEC`, chosen by a local byte (`0x00813E88`) |
| `Rapture2DMapClip` (`0x00FFCFAC`) | `0x00814B20` | 4, `PlaneMap` | Selector `0xB` through `0x00814CA0` at `0x00814C54`, or selector `0xC` through `0x00814CE0` at `0x00814C6D` |
| `RaptureCaptionClip` | owner page | 2, `Caption` | Selectors `0xB` and `0xC` |
| `RaptureAskClip` | owner page | 3, `Ask` | Selector `0xA` |
| `RaptureQuestInfoClip` | owner page | 5, `QuestInfoAsk` | Selector `0xA` |

Selector `0xA` ends in `_onOpenUIClip`, `0xB` in `_onShowUIClip` and `0xC` in
`_onHideUIClip`. The record fields of the two added classes were not traced.

## _onCutScenePreview

### Routine and receiver

STATIC. `0x006FD790` has one direct caller, `0x008A3818` in bridge
`0x008A3790`. The bridge builds the name `debug` from `0x01057528`, resolves
it through `0x00CC7A20` on its first argument and casts the result from
`LuaControl` (type descriptor `0x01270B4C`) to `Debug` (`0x012C0324`)
(`0x008A37B5..0x008A37F8`). The cast result becomes `ECX` of `0x006FD790`
with no null test.

`0x006FD790` requests a thread through `0x00CC7AD0` with a kind from
`0x00CD0A40` and the literals `0x0134BBBC`, `0x01377ED0` and `0x01377ED4`
(`0x006FD7BE..0x006FD7ED`). When `0x00CD0980` returns true on that request it
raises nothing (`0x006FD803..0x006FD80E`). Otherwise it allocates a 4 byte
listener with vtable `0x00FD51C8` through `0x00713140`
(`0x006FD814..0x006FD835`, store at `0x00713175`), appends its string
argument through `0x00748DA0` and its integer argument through `0x00748E00`,
and requests `_onCutScenePreview` through `0x00CD0940` with the listener
(`0x006FD891..0x006FD8EC`). The RTTI catalog names `0x00FD51C8`
`s_CutScenePreviewThreadEndListner`.

Resulting frame: `(debugSelf, name, number)`.

### Route

STATIC. The bridge's one caller is `0x0075ADB9` in `0x0075AD70`, slot 36 of
`NullActorImpl`. It passes implementation `+0x04`, a zero and its two stack
arguments. The element thunk for slot 36, `0x00574E70`, has two callers.

| Caller | Routine | Reference to the routine |
| --- | --- | --- |
| `0x00565993` | `0x00565910`, the selector 5 handler | The arm at `0x00566783` and a jump thunk at `0x005661B0` that has no reference |
| `0x0055FF4E` | `0x0055FEC0` | None found |

`0x00565910` calls slot 36 when element `+0x80` is nonzero and `0x004D7430`
returns true on the object at element `+0x7C` (`0x00565938..0x00565955`). It
first calls `0x004D6820` on the element `+0x7C` object, which was not traced
(`0x00565957..0x0056596A`). It then passes a string built from the 32 byte
selector 5 record and the dword at element `+0x94` plus 1
(`0x00565940..0x00565993`). When either test fails it calls `0x00565500` with
the record instead (`0x005659BE..0x005659C5`). The body of `0x00565500` holds
no direct call to the slot 36 thunk and was not traced further.
`0x0055FEC0` applies the same two tests and makes the same two calls
(`0x0055FEED..0x0055FF4E`). `0x004D7430` is true when
`+0x17838` of that object is nonnull, per
[the target lock page](../net/target-lock-decide-senders.md).

The only post of selector 5 found is `0x0060F078` in `0x0060EFE0`. The search
took every direct call of `0x007CE7B0` and looked for a `push 5` in the 24
bytes before it, so a selector passed in a register is not covered. That
routine takes a name. When the name equals the cut manager actor's name at
`+0x181` it calls controller slot 2. When it differs and the actor's name
starts with `0x2A` it posts selector 5 with the 32 byte name
(`0x0060EFE9..0x0060F078`). Its only reference is the jump at `0x006118A5` in
`0x00611890`. That routine takes one stack argument, returns 0 when it is
null, and otherwise moves it into `ECX` and replaces it on the stack with a
pointer to the string `-1` at `0x00FB70DC` (`0x00611890..0x006118A5`).
`0x00611890` has no direct call, jump or absolute reference.

### Reachability without debug input

The native route contains no debug command parse. It differs from
`_onDebugInput`, which
[the state callback page](../script/state-callback-fire-contracts.md) ties to
the debug command receiver. The conditions on this route are:

- selector 5 reaches a cut manager element,
- the element holds a `NullActorImpl`, since `LuaActorImpl` slot 36 is
  `ret 8`,
- `+0x17838` of the element `+0x7C` object is nonnull,
- a control named `debug` exists and is a `Debug`.

UNPROVED. Whether retail play satisfies the first condition is open, because
the reference scan finds no entry into `0x00611890` and no caller of
`0x0055FEC0`. A cut manager element that plays a scene through the `CutScene`
control holds a `LuaActorImpl` and so raises nothing on this route.

The script registry of `xivl-client-scripts` lists `_onCutScenePreview` in
`system/debug_utility`. INFERRED: the receiver is the same `Debug` object
that `_onDebugInput` uses.

## Leads for a server

These are observations, not requirements.

- No routine traced on this page reads a received packet field. The widget
  name, the personage list and the finalize fire come from scheduler data and
  from the scene result.
- `_onFinalizeClip` on the result route needs result code 0 or 3. A scene that
  ends with result code 1 leaves the argument object for slot 5 teardown.
- The `Personage` record is posted only when the actor's two stored names at
  `+0x181` and `+0x1A1` are equal and the name does not start with `*`.

## Open

- The object reached at the tail of `0x006FB9C0` and the effect of
  `0x0076A7E0`.
- Whether `0x006FB9C0` can run twice for one `0x006FBE80`, which would read
  through a null argument object.
- The delivery order of the setup time `Personage` record and a
  `RapturePreviewSetupClip` record, and so whether `0x006FBCC0` can run with a
  null CutScene `+0x68`.
- The bodies of `0x004553A0`, `0x004555A0` and `0x00568870`.
- The class of the base object at the byte stores `0x00758AE8`, `0x00767813`
  and `0x0076CF87`, and so whether CutScene `+0xC2` is ever cleared.
- The body of `0x00565500`, the fallback of the selector 5 handler, and of
  `0x004D6820`.
- The identity of slot 5 of the interface at ProxyActor `+0x60` and of the
  two numbers `0x2753` and `0x2754`.
- The record layouts of `RaptureMesClip` and `Rapture2DMapClip`, and the
  local byte that selects between their two posts.
- Any caller of `0x00611890`, `0x0055FEC0` or `0x005661B0` through a register
  or a table, and so whether `_onCutScenePreview` fires in retail play.
- Whether the `debug` control exists in a retail session, and what
  `0x006FD790` does with a null receiver.
- The lifetime of the static token vector `0x0133DE70` between two
  `lua` SetParam clips that post before the first is consumed.
