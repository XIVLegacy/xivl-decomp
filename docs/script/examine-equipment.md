# Examine equipment

The retail 1.23b player-check action opens `PcProfileWidget` for the examined
actor. Its recovered Lua displays ordinary gear through that actor's
`_getEquippingItem(slot)` and displays the active class/job in its text header.
Neither that script nor the identified profile form and equipment template
declares a soul-crystal control or crystal-icon synthesis path. The form
declares 22 ordinary gear buttons; the Lua slot map handles 18 of them.
These are static declarations, not a visual observation of the retail window.

The local Equipment window's package-101 crystal chooser is a separate
[contract](equipment-soulstones.md). Its owned crystals and job-change
command do not establish a remote equipment slot or an Examine requirement.

## Evidence identity

Lua locators below are canonical decompile line numbers in
`xivl-client-scripts:lua/scripts/`, extraction `2012.09.19.0001`.
Each selected member was normalized by replacing CRLF byte pairs with LF
and matched its size and SHA-256 in
`xivl-client-scripts:manifests/scripts.json`:

| Member | SHA-256 |
| --- | --- |
| `widget/pcprofilewidget.lua` | `8DB01ACB3CA10557CFF4B5E5946252B71F8CF4005E25FA641376F81C77F324D6` |
| `widget/pcinformationwidget.lua` | `4A6EEDF404C16C226DB197352C50D1242EA1D757396775A8FBDBE06B212CB2AC` |
| `widget/desktopwidget_connector.lua` | `9C33F21C1F70A0056147E716D53300634EFABE5B744EF6E8690114DB21613A01` |
| `chara/charabaseclass.lua` | `F17B3E62A137D8F524BA88D55296E1FB064512DC803F7A85DC980DD4BCBC9625` |
| `chara/charabaseclass_ffxivbattle.lua` | `D1DB23D11F911EA3205CA72868CC9FCA22CEFE0D3F88A6706CBB035D92130BDA` |
| `chara/player/playerbaseclass.lua` | `6226B3FA15DFDBAD279B7DBA453F8A3B76FCB8B68BAD6E14F5403D52987F76E4` |

Native observations use retail Windows `ffxivgame.exe`, 15,996,808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 x86, preferred image base `0x00400000`. All addresses below are VAs.
The instruction observations used the existing Ghidra function listings,
compared each selected instruction's bytes with the PE, and decoded those
bytes independently with pefile `2024.8.26` and Capstone `5.0.7`, x86-32 mode.
No target execution or captured Examine transaction is claimed.

## Open and request

`DesktopWidget.executePlayerCheck`
(`widget/desktopwidget_connector.lua:14072-14090`) gets the main target,
requires `isOtherPlayer(target)`, and calls
`openMainMenuRootWidget("PcProfileWidget", nil, target)`.
The short `PcInformationWidget` script is not the detailed gear window:
its operator choices 1 and 2 use the listed target name for Tell and party
invitation (`widget/pcinformationwidget.lua:50-81`). This entry path opens
`PcProfileWidget` directly, rather than proving a wrapper-to-profile call.

Profile initialization stores the supplied actor with `setArgActor`, creates
`ItemDetailWidget`, registers the gear buttons and `UILuaCommands.Shown`, and
clears the gear displays (`widget/pcprofilewidget.lua:1507-1875`). On Shown,
`processUICommandDefault` (`:1968-2015`) submits:

```lua
desktopWidget:executePlayerSystemCommand(24238, true, nil, examinedActor)
```

The connector resolves `_getStaticActor(24238)` through
`PlayerBaseClass.getSystemCommand`, checks the command actor, retains the
explicit examined actor for 24238, and invokes `canCommand` and then `command`.
The resulting explicit operand sequence is
`player:command(commandActor, true, nil, nil, nil, examinedActor, nil, nil, nil, nil)`.
Sources: `widget/desktopwidget_connector.lua:13794-13977` and
`chara/player/playerbaseclass.lua:1802-1817,1911-1975`.

`command` selects a command name and calls `_executeCommand` only after its
admission test. If its command-event callback executes,
`_onCommandEvent` forwards the name, command actor and its complete variadic
tail to `_callServerOnCommand`. The original PlayerBase LPB
`729s9/uy9l5s/uy9l5s89r57y9rr.le.lpb`, `root/proto42` PC14
(decoded offset 16406) uses VARARG B=0 and PC15 (16410) uses CALL B=0.
[PlayerBase LPB identity](https://github.com/XIVLegacy/xivl-client-scripts/blob/2be50ecfc1d8717b18d7cd9cd477a6a441c90e23/docs/player-command-event-routes.md)
The [generic native request bridge](materia-command-dispatch.md#generic-command-request-bridge)
owns the conditional continuation through `0x006E8B30`, `0x006E2FB0`,
`0x0075E1C0`, `0x0089E0D0` and the `0x012D` constructor `0x00776760`.
The [native command policy path](../input/chara-selection-producers.md#native-command-construction-and-policy-dispatch)
owns descriptor lookup and `_executeCommand` admission.

This identifies the submitted Lua command and the available generic native
continuation. It does not bind an executed 24238 descriptor, its selected
policy callback, a complete serialized Examine request, or a correlated
server reply. In particular, command submission is not evidence that a
specific item update was its response.

## Remote gear cache and publication

The `_getEquippingItem` name is at `0x00FD846C`. Registration function
`0x00755D00` loads implementation `0x007088E0` at `0x00755D37`, constructs
the name at `0x00755DE9`, and registers the binding at `0x00755E19`.
The implementation calls `0x00702510` at `0x00708938`.

`0x00702510` converts the supplied Lua slot to a zero-based slot through
`0x0078BCD0` at `0x0070254F`. It obtains the receiver's item manager through
`0x006F51A0`, tests the package keyed by the dword at `0x00FE050C`, and
looks up that package and slot through `0x006EE3E0`
(`0x00702558-0x00702599`). The dword is `0xFE`, not package 101.
Absent package/item branches use empty-result helper `0x00748920` at
`0x0070257E` / `0x007025AF`; the Lua consumer treats a missing item as nil.
A present item is
wrapped through `0x006E2770` at `0x007025C7` and returned to Lua.

The receive-side package-start decoder provides a matching cache path:

| Location | Observed operation |
| --- | --- |
| `0x004DD1CA-0x004DD1D4` | The `0x0146` dispatcher arm advances past the 16-byte application header and calls `0x005764C0`, also passing the dispatcher's first explicit argument by reference. This is `[EBP+8]` in its stack frame, not a packet offset. |
| `0x005764E5-0x0057651A` | Wraps that routing identifier and forwards it, the world context and the application body to `0x0076BC20`. |
| `0x0076BC4C-0x0076BC71` | Reads body `+0:u32`, `+4:u16`, `+6:u8` into an internal record, and derives record `+7` by comparing package `+6` with `0xF9`, stored at `0x00FE0520`. The flag is derived; it is not read from body `+7`. |
| `0x0076BC76-0x0076BCC4` | Gets a world-context identifier through `0x0057AB60`, compares it with the routing identifier, and rewrites record package `0xF9` to `0xFE` when they differ. `0x0057AB87-0x0057AB8E` reads that comparison identifier from the native context's `+0x10`. |
| `0x0076BCC8-0x0076BCD7` | Selects the queue by routing identifier through `0x0076B950` and queues the package-start record through `0x0075F860`. |
| `0x0089B359-0x0089B367` | The package-start command copies both record dwords, retaining the derived flag. Its execution slot at `0x01057154` points to `0x0089B3F0`. |
| `0x0089B411-0x0089B41C` | Execution reaches `0x006F41A0` on the destination actor's item manager. |
| `0x006F41D5-0x006F41EC`, `0x006F429A-0x006F42A0` | Uses record `+6` as the package key and stores record `+7` in package byte `+0x20` when creating a missing package. |
| `0x006F432B-0x006F4331`, `0x006F43B8-0x006F43BE` | An existing package replaced in mode `2` stores record `+7` in the new package's byte `+0x20`. |
| `0x006F4402-0x006F4411`, `0x006EF1CE-0x006EF1D1` | A clone copies package byte `+0x20` from the committed package. |
| `0x006F41EC`, `0x006F42C2`, `0x006F42FB`, `0x006F4444-0x006F4462` | When the committed package lookup succeeds, a staged package hit reuses its pointer and retains its `+0x20` byte. |

The [receive dispatcher ranges](../net/receive-dispatch-ranges.md) record the
opcode selection. The [batch and package ownership trace](../net/player-trade-item-publication.md#received-package-keys)
identifies the routing identifier as the normalized dequeued sub-event source.
When End preserves that key, it selects the destination control and its item
manager. Package construction stores the destination control at `+0` and the
separate application body actor at `+0x0C`. Equal routing and context keys
keep `0xF9` as the cache key, with the derived flag still set. Retail
request/reply correlation remains unknown.

The general cache can hold a direct item or a link to another package/slot.
`0x006EE3E0` returns an existing item pointer at slot-record `+8`; if that is
null and its `+0x0C` and `+0x10` link fields are non-sentinel, it recursively
resolves the linked package and slot (`0x006EE42C-0x006EE465`).
`0x006F46C0` accepts linked-slot updates only for selected packages `0xFD`
or `0xFE`. Its `0xFE` branch reads six-byte internal entries containing
destination slot `+0:u16`, source slot `+2:u16` and source package `+4:u8`,
and calls `0x006EE2E0` at `0x006F47E0`. That helper installs a slot record
through `0x006DF820`, with no direct item pointer and those link fields.
These are item-cache links, not soul-crystal ownership or job state.
The `0xFE` link branch does not itself insert dirty slots in this function.
The lookup and link support do not identify which full-item/link records
actually populated a retail Examine result or guarantee a refresh by links alone.
The shared wire variants and queue contract are recorded in
`xivl-client-structs:docs/bazaar-native-wire-contract.md`, section
"Incoming package operations and publication".

Publication is distinct from receipt. The shared update-end path integrates
staged packages through `0x006F7880` and processes dirty slots through
`0x007034E0`, or defers that work. The normal branch calls `0x00702E30`
at `0x00703675`. For nonempty dirty slots, `0x00702E30` constructs
`_onUpdateItemPackage` using the string at `0x00FD49C8` and dispatches it at
`0x00703045`. It takes the receiver from package `+0`
(`0x00702E71-0x00702E7A`, `0x0070302C-0x00703045`). When package byte
`+0x20` equals 1, it supplies Lua package `-1` (`0x00702EDA-0x00702F3D`).
Otherwise it converts the native package to Lua numbering. Dirty slots are
converted by adding 1 through `0x0078BCE0` at `0x00702FD5`. Thus the special
callback identifier `-1`, native cache key `0xFE`, and incoming special
package `0xF9` are different domains.

When a remote `0xF9` start replaces an existing `0xFE` package in mode `2`,
`0x006F43E1` marks the old occupied slots dirty through `0x006F40E0` even if
no item records follow. With the same capacity, the empty replacement
reports those old slots with package `-1` once it publishes. A fresh empty
start adds no dirty indices. With no prior pending dirty entries it produces
no callback. An individual `0xFE` clear leaves the dirty set unchanged.
The [dirty-slot rules](../net/player-trade-item-publication.md#dirty-slot-publication)
identify the occupied slots and the separate link and clear behavior. The
[item publication contract](../net/retainer-item-storage.md#refresh-and-packet-ordering)
owns deferred publication and the
[limits on shrinking a replacement](../net/retainer-item-storage.md#silence-versus-a-framed-empty-package).

`CharaBaseClass._onUpdateItemPackage` forwards `(actor,package,changedSlots)`
to the desktop (`chara/charabaseclass.lua:1310-1324`). The connector calls
the open profile once per changed slot
(`widget/desktopwidget_connector.lua:5896-5912`). The profile accepts only
its exact `getArgActor()` and package `-1`, then rereads the actor's
`_getEquippingItem(slot)` (`widget/pcprofilewidget.lua:1032-1047`).
This preserves examined-actor ownership across the callback and the item
read. It does not read the local player's important-item package for gear.

## Ordinary slots and item display

`slotNameToEquipSlotNum` maps these exact control names to Lua slot numbers
(`widget/pcprofilewidget.lua:1903-1965`). Unknown names return 0.
The item-update dispatch at `:1100-1410` selects the corresponding setter.

| Lua slot | Control after `Button_` | Setter |
| ---: | --- | --- |
| 1 | `PrimaryArm` | `setMainWeapon` |
| 2 | `SecondaryArm` | `setSubWeapon` |
| 5 | `ThrowingWeapon` | `setThrowWeapon` |
| 6 | `LargePouch` | `setPouch` |
| 7 | `SmallPouch` | `setBadolier` |
| 9 | `Head` | `setHead` |
| 10 | `Undershirt` | `setBodyInner` |
| 11 | `Body` | `setBody` |
| 12 | `Undergarment` | `setLegsInner` |
| 13 | `Legs` | `setLegs` |
| 14 | `Hands` | `setHands` |
| 15 | `Feet` | `setFeet` |
| 16 | `Waist` | `setWaist` |
| 17 | `Accessories_Neck` | `setNeck` |
| 18 | `Accessories_RightEar` | `setEarR` |
| 20 | `Accessories_RightBracelet` | `setWristR` |
| 22 | `Accessories_RightFinger_1` | `setIndexR` |
| 23 | `Accessories_LeftFinger_1` | `setIndexL` |

These are the profile's Lua-mapped slots, not a declaration of every
authored form control or slot the native item manager can store. The gaps
do not identify hidden crystal slots. Slot numbers are converted to native
indices by subtracting 1, rather than being sent unchanged to the native
cache lookup.

The update handler gets the item's icon, materialization permission,
fitness, materia attachment information and item-life parameters before
calling the setter (`:1056-1099`). `setEquipSlotIcon` (`:72-117`) displays
a positive item icon; otherwise it hides that icon and restores the slot's
placeholder icon when supplied. The setters at `:120-873` apply those
icons and state indicators to the named ordinary gear controls.

The first main-weapon update clears `firsttime` and enables the gear buttons
(`:1112-1189`). Focus maps the button to its slot and invokes
`displaySlotItemHelp`. That method rereads the examined actor's item and
calls `ItemDetailWidget.displayItemHelp(item,0,0,7,slot)`, or displays an empty
slot with text row 215 (`:2091-2162`). These operands establish the detail
consumer; they do not select a job crystal by catalog ID.

The package-101 checks during profile initialization use the local player's
items 2001001, 2001002 and 2001003 only to set `materialiseVisible`
(`:1537-1563`). They are not the soul-crystal IDs 2000201-2000207 and do
not supply the examined actor's gear or a crystal icon.

## Ordinary Lua standard profile resource

STATIC. The ordinary Lua Check entry requests the standard profile name. This
is a separate path from the native C++ constructor's compact filename below.
The installed LPBs were decoded in memory with
`xivl-client-scripts:tools/retail_script.py:decode_lpb` and read with
`tools/build_quest_contracts.py:ChunkReader` from that repository. PCs are
one-based and offsets are bytes from the start of the decoded Lua chunk.

| Install-relative LPB below `client/script/` | Source bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | 213487 / `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` | 213474 / `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `n1635q/u7usv41y5n1635q.le.lpb` | 20753 / `eb706b7357a0cda1966a5e1bd4838868c1ef788782f7e31a82d17ae981cc4c6c` | 20740 / `f137e531aa325255df6a7c3130fc21af700cee52a460f14d9e4667d269e37000` |
| `n1635q/n1635q89r57y9rr_7vxxvw.le.lpb` | 32996 / `c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c` | 32983 / `7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f` |
| `n1635q/n1635q89r57y9rr.le.lpb` | 4080 / `aad807a42296e93301582defc8f15e4003b8093af672794282cd54950cc556ad` | 4067 / `11e5bab509c4dbbd7e2767d35cdf132a59b5c510c32c2e215f83cac713115140` |

The registry maps these carriers to Desktop connector, PcProfileWidget,
WidgetBaseClass common and WidgetBaseClass, respectively. The selected joins
are:

| Script / prototype | PC / decoded offset | Observed operation |
| --- | --- | --- |
| Desktop connector `root/proto283`, `executePlayerCheck` | 1-9 / `0x1F61C..0x1F63C` | Reads the main target and refuses when `isOtherPlayer` returns false. |
| Same prototype | 10-14 / `0x1F640..0x1F650` | Calls `openMainMenuRootWidget` with literal `PcProfileWidget`, nil parent and that target. |
| Desktop connector `root/proto538`, `openMainMenuRootWidget` | 1-9 / `0x32B2E..0x32B4E` | Refuses while static widget 17 reports shown. |
| Same prototype | 10-16 / `0x32B52..0x32B6A` | Forwards to `openRootWidget(3, name, parent, true, ...)`. |
| WidgetBase common `root/proto2`, `getFormName` | 1 / `0x2019` | The one-parameter function returns its nil register 1. PcProfileWidget installs no override of this method. |
| WidgetBase common `root/proto0`, `initCommon` | 27-40 / `0x1A62..0x1A96` | Calls `getFormName`. On nil, removes a directory from the supplied widget name with `gsub(".+/", "")`, then passes that name to `loadFormData`. |
| WidgetBase `root/proto3`, `loadFormData` | 1-5 / `0x87F..0x88F` | Calls `_setFilename(name)` and `_loadForm()` on the same receiver. |

INFERRED. When the requested Lua widget reaches this initialization with the
supplied name, the bare name is `PcProfileWidget`. The
[native loader](../resource/sqwt-form-locale-resolution.md#lua-entry) writes
that filename at the resolved FormElement's `+0x110`. Its admitted load arm
appends `.form` and tests directory modes in order. Mode 0 prefixes
`\widget\`, so the standard resource is the first path candidate. These
directory modes are not display-resolution modes. The inspected script chain
does not select a compact or `.sd` name. Actual creation, current receiver,
negative request ID and successful file opening remain conditions.

### Standard declared providers

MARKUP. The installed standard form and its two direct merged dictionaries
were decoded with `xivl-tools:tools/blowfish.py:Blowfish`, using the exact
case-sensitive basename after the eight-byte SQEX header. Re-encrypting the
decoded body reproduced every source body. Python `xml.etree.ElementTree`
parsed the decoded bytes without rewriting them. The inspected installation
has no `ja`, `en`, `de`, `fr`, `chs` or `cht` variant of the standard form.
The [locale probe order](../resource/sqwt-form-locale-resolution.md) therefore
reaches the plain form when its other opening conditions hold. Its `Source`
attributes name the two verified plain dictionaries directly.

| Install-relative source | Source bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `client/sqwt/widget/PcProfileWidget.form` | 10189 / `12ec5f950942601df0a83289b5fe5400701807a91bb6737082d2797ca448d70e` | 10181 / `c294b0cb3e08db1c5d34b45b4e52660cdeec750ec844b2ba7ef6b242d4985782` |
| `client/sqwt/widget/PcProfileWidget.tpl` | 5885 / `90e9ccd92c1c06fc9bf236828e20de4d843e8ae8522c1dfb4a9bce675b42f8a2` | 5877 / `494e04feb368cb6c35025232dfaaa0aa87521db9a4d0497ac7faf80e2e16fb48` |
| `client/sqwt/common/WINBasisWithTitle_noGrayout.tpl` | 5245 / `4ecf2b8bdfbbb55aebb6bfed289ff879e16a395182442883cbaee932c74b7301` | 5237 / `faec4ec60a0319b4f78b45a62c967e816302ca474d70480221588b4e6151eca0` |

The standard root is `Window_PcProfileWidget`. Form lines 5-6 import
`common/WINBasisWithTitle_noGrayout.tpl` followed by
`widget/PcProfileWidget.tpl`. Its `Window.Template/StaticResource` at line 11
requests `ControlTemplate_Window_WINBasisWithTitle`. The first dictionary
declares that exact Window template. The profile dictionary declares
`ControlTemplate_Label_Parameter`, `ControlTemplate_Button_EquipIcon` and
`ControlTemplate_GrandCompany`. Neither dictionary declares a further Source
import. The form names `common/default.style` and declares 22 gear Buttons.
This is a present declared provider graph, not observation of materialization,
font/skin admission, current attachment, Shown delivery or rendered pixels.

To reproduce the route check, authenticate the four LPBs, decode them, inspect
the listed instructions and verify the absence of a PcProfile `getFormName`
registration. Then decode the three SQEX files, round-trip their encrypted
bodies and compare the selected key with the first dictionary's declaration.
A private literal mutation replacing the Check call's `PcProfileWidget`
constant with `OtherProfile` fails the exact route assertion. A different
filename or missing template key does not qualify as this standard graph.

### Windows PSN label initialization

MARKUP. Standard form lines 29-30 declare the empty custom controls
`CustomControl_PSNIDNameLabel` of type `PSNIDNameLabel` and
`CustomControl_PSNIDLabel` of type `PSNIDLabel`. Neither node supplies a
Visibility attribute. PcProfile `setPSNID`, `root/proto21`, PCs 1-12 at
`0x28BC..0x28E8`, requests `setUserWorkInt(1, nil, control, 1)` on both
named controls. That work write is
not itself proof of rendered text or a Visibility change.

STATIC. Ghidra disassembly checked against the identified PE bytes, with LLVM
disassembly of the constructor's setter arguments, establishes these Windows
entry points:

| Location | Observed operation |
| --- | --- |
| `0x00549989..0x005499C1` | The custom-control factory compares `PSNIDNameLabel` at `0x00FA160C`, allocates `0x358` bytes and calls constructor `0x006A25B0` when allocation succeeds. |
| `0x005499ED..0x00549A25` | The next arm compares `PSNIDLabel` at `0x00FA161C`, allocates `0x358` bytes and calls constructor `0x006A2490` when allocation succeeds. |
| `0x006A24BF`, `0x006A25DF` | Both constructors call shared base constructor `0x006A23F0`. |
| `0x006A2418` | The base first calls TextBlock constructor `0x00955800`. |
| `0x006A2429..0x006A2459` | On the same complete receiver, the base prepares a zero value byte with trailing arguments 0 and 1, then calls Visibility setter `0x0093C2A0`. The [Visibility enum](../resource/sqwt-anime-property.md#visibility-and-anime) maps zero to Collapsed. |
| `0x00FCEEEC + 0x118`, `0x00FCF14C + 0x118` | Primary slot 70 selects `0x006A2540` for PSNIDLabel and `0x006A2660` for PSNIDNameLabel. |
| `0x006A2480` | Shared primary slot 6 is `RET 4`. |

The first slot-70 helper constructs an output string from its supplied pointer
through `0x00447260` at `0x006A257B`. The second uses fixed literal pointer
`0x00FCEA04` through the same helper at `0x006A269B`. These are separate text
outputs, not evidence that an ID is populated. Initial Collapsed state does not
prove permanent invisibility. The work write stores the integer and starts no
refresh in the control, because the attached holder callback `0x0095D890` jumps
to primary slot 6, the `RET 4` above. See
[PSN labels](../resource/sqwt-custom-icon-controls.md#psn-labels). Later
Visibility writes, the caller and input of slot 70 and actual rendered visibility remain
untraced here. This does not establish a PlayStation runtime path.

## Declared profile resource

The native constructor at `0x0052B810` pushes the string
`\widget_c\PcProfileWidget.form` at `0x00F9B9E8` with instruction
`0x0052B841`, passes it to `0x005296E0` at `0x0052B85C`, and installs
vtable `0x00F9F50C` at `0x0052B86F`. The RTTI catalog identifies that table
as `Application::Main::Element::Window::Widget::PcProfileWidget`
(`config/ffxivgame.rtti.json`, RVA `0x00B9F50C`). These bytes and the string
were authenticated against the executable identified above.

The matching installed named file and its direct equipment-template/style
dependencies were decoded with `xivl extract-resource <file> --as sqwt
--output <directory>`. `verify-extraction <directory> --source <file>`
replayed each source successfully. The decoder used the exact case-sensitive
basename as its SQEX key. See `xivl-tools:docs/formats/sqex.md`,
"Decoded-document export", and `xivl-tools:src/formats/src/sqwt.rs:decode`.
The executed `xivl 0.1.0` Windows tool was 15,003,648 bytes, SHA-256
`cf0029e7aaaeb4c04e7a1de9cae4c144699f773a6839a902e33faa224d78f8aa`.
Python's standard-library `xml.etree.ElementTree` parsed the exact decoded
UTF-8 bytes without rewriting them.

| Install-relative source | Source bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `client/sqwt/widget_c/PcProfileWidget.form` | 8488 / `bcce06c729e8beee04f7d7068087d86113f7504531a426160f757720a7aecd31` | 8480 / `7cb5c79668206ac4a2c15d77d7687e17413737c2bafdaa3c6f1848e3d38703cf` |
| `client/sqwt/widget_c/PcProfileWidget.tpl` | 1325 / `2c39e019a2801b116ad6f8b16462632daa535305ed10797298d07ea23ed677cc` | 1317 / `49c5a88d1f457051254a72175b40caac36e10552f00611b38ff6a8afeddc648f` |
| `client/sqwt/common_c/default.style` | 268669 / `027e8cf950f36fe22a1409980ceb1b35b7ba1ded57b32984b35b89bafe939f79` | 268661 / `a23aba1c100805ef2762eaf13eb1e6e632bfd3e8abbb0355c99253aee3b2de9f` |

The same installation's `game.ver` was ASCII `2012.09.19.0001`, 15 bytes,
SHA-256 `3dbeed87ae1f2805bec69d63137e3deca9dd444ad5caa3ea5dedb68b8a50bfef`.
Its `patch.ver` was ASCII `1.23b`, 5 bytes, SHA-256
`cbe2f3b81d7b70aafe1eeca3ccbfc573f4b5156245bf697fc9dafd82527df9b6`.
Those labels identify the inspected installation context, not per-file
delivery history or active rendering.

In the form's SQWT XML namespace, `.//Button` selects 22 elements. All have
`Template="{StaticResource ControlTemplate_Button_EquipIcon}"` and
`SqwtStyle="BTN_null"`. Their Name set equals the 18 Lua control names
above plus these four ordinary accessory declarations:

- `Button_Accessories_LeftEar`
- `Button_Accessories_LeftBracelet`
- `Button_Accessories_RightFinger_2`
- `Button_Accessories_LeftFinger_2`

The selected Lua slot mapper and update dispatch do not handle those four
names. Their authored presence does not prove that they appear or function
in the retail window. No Button or other form element declares a job-stone
name, a soul-crystal catalog ID, or a binding from active job to an icon.

The form's merged dictionary `widget_c/PcProfileWidget.tpl` declares one
`ControlTemplate`, with key `ControlTemplate_Button_EquipIcon` and target
type Button. Its only `IconControl` is named `IconControl_EquipIconBase` and
contains one `IconData` with `IconID="365"`. The remaining visual elements
are a Grid, a Border and the hover-effect Label. It declares no additional
gear button or job/crystal binding. Its event triggers issue mouse/keyboard
focus commands. These observations use `.//ControlTemplate`,
`.//IconControl`, `.//IconData` and `.//EventTrigger` as XML locators;
namespace prefixes do not change their local names.

`Window/@SqwtStyleFile` names `common_c/default.style`. Each of the ten
distinct `(element type,SqwtStyle)` pairs used by the form and equipment
template matches a declared style under the corresponding
`StyleResources/Widget[@Type]/SqwtStyle[@Name]`. Those selected style
subtrees contain only Parts and Property elements. `BTN_null` assigns
`Skin="NULL"` for every skin condition and supplies font/offset properties.
The other selected styles assign named skin resources and font properties;
they do not declare controls or active-job bindings. This is exact XML
membership and property inspection, not proof of native style resolution.

Two dependency boundaries remain concrete. The form also references
`common_c/WINBasisWithTitle_noGrayout.tpl` and requests window template key
`ControlTemplate_Window_WINBasisWithTitle`; that exact dependency file was
absent from the inspected installation, so its template was not decoded.
The style's root Source names `common_c/default.skin`, whose image resources
were not inspected. The available form/template/style supplies no authored
crystal control. Native-created children, current resource providers, skin
images and actual rendered visibility remain outside this declaration inventory.

### Missing dictionary and template key

MARKUP. The profile root declares `Window.Resources`, then `Window.Template`,
then its Grid. Its merged dictionaries name the absent
`common_c/WINBasisWithTitle_noGrayout.tpl` before `widget_c/PcProfileWidget.tpl`.
The latter declares only `ControlTemplate_Button_EquipIcon`. The
`Window.Template` child is a `StaticResource` with ResourceKey
`ControlTemplate_Window_WINBasisWithTitle`.

STATIC. Ghidra CLI and LLVM disassembly of the identified executable establish
a continuation after a failed Source file probe. XamlResourceDictionary table
`0x00FA2680` selects Source hook `0x00946660` at `+0x1C` and reader
`0x009465B0` at `+0x20`. A nonempty Source reaches `0x00983BE0` at
`0x00946604`. After successful construction, this helper calls
`0x00983290` at `0x00983C35` and returns the retained ResourceDictionary
pointer at `0x00983C3A`.

On the uncached textual-load branch, raw reader `0x00910190` clears its result
at reader `+0x14` (`0x009101E8`). A false file probe branches at
`0x009101F5` to the epilogue `0x00910329`. The caller's zero-result branch
at `0x00983501..0x00983506` skips decoding and DOM parsing. A separate
cache-hit path in `0x00983290` can return a previously retained result. The
[Source path reader](../resource/sqwt-form-locale-resolution.md#other-resource-kinds)
owns the separate path and file-opening conditions. The inspected direct
Source path keeps the resolved directory and filename on the file probe.

With the returned pointer and retained owner nonnull, `0x00946693` requests
provider registration through `0x00930E90`. Generic markup reading calls the
void Source hook at `0x009471C7` and continues attribute traversal. Its later header hook is table `+0x18 -> 0x00946AD0`,
which returns true. A missing Source follows this continuation when allocation
and normal call completion succeed. Other markup admission checks still apply.

The profile's `Window.Template` property element uses the wrapper constructed
at `0x0094BA6D`. `StaticResource` handler `0x0094A0C0` reaches ResourceKey
handler `0x009463A0`, which requests the retained owner's Template through
`0x0094649F -> 0x00912850`. The
[resource lookup and materialization](../input/sqwt-creation-pointer-joins.md#lookup-and-materialization)
starts at the requesting Window. It searches each reached element's retained
`+0x294` provider vector in ascending order, requiring provider `+0xBC`
nonnull and its referenced byte `+0x10A` clear. It then follows markup
`+0x0C` and logical element parent `+0x240`. The lookup consults the retained
providers and reached parents for the requested key. The actual profile provider
vector, cache contents and parent chain remain UNKNOWN.

A complete key miss returns false at `0x0094A30B`, without materializing a
root. The parser still calls Template assignment at `0x009386DE` after
application at `0x009386CF`. Under the ordinary changed-pointer store and
notification guards, a different nonempty key can replace the constructor's
empty-name default with a rootless template. A persistent nonempty miss leaves that template
rootless. The
[template miss and attachment rules](../resource/sqwt-xpath-data-sources.md#inner-template-key-result)
own retry, old-root detach requests and separate parent checks. A visible Check
window still requires an admitted provider for this exact key, materialization
and current root attachment.

### Desktop dictionary boundary

MARKUP. The same installation's `common/Desktop.form` has a `DesktopWindow`
root named `Window_Desktop` and imports only `common/Desktop.tpl`. That
ResourceDictionary has no Source imports and its only keyed declaration is
`SoundEffectData`. The profile template therefore requires a provider outside
this declared Desktop graph. The
[Desktop form path rule](../resource/sqwt-form-locale-resolution.md#directory-modes)
selects `common/Desktop.form` for the bare Desktop name.

Both carriers were decoded with the basename-key SQEX method above and parsed
as XML without rewriting the decoded bytes.

| Install-relative source | Source bytes / SHA-256 | Decoded bytes / SHA-256 |
| --- | --- | --- |
| `client/sqwt/common/Desktop.form` | 2444 / `c1c55278e57ea5cd557bc14e26fb751ab2bd1d77d637f5e250bd46529186a24e` | 2436 / `77d8afa6d2f225bdf679aa1dc57e838c52a711b0a3ee319a6c9fe3a9f3ceb659` |
| `client/sqwt/common/Desktop.tpl` | 1125 / `4fa48cf4a82e7804b34b7664aa28e8fb11884a4ae1b7be234027e95775dcc7ee` | 1117 / `9c3190eecf730374c758a62a29c94367b0e58bff7dbda2ee329cc469f6796987` |

STATIC. FrameworkElement construction initializes the resource pointer
`+0x294` to zero at `0x0092FB2A`. With a nonnull provider, `0x00930E90`
constructs a resource container when absent, stores it at `0x00930EF6`, then
appends the provider through `0x00930F07 -> 0x009330D0`. The lookup above
consults only providers linked to reached elements. A dictionary on a sibling
Window becomes a candidate only if also registered on a reached owner.

The [Desktop attachment path](../resource/sqwt-window-trigger-order.md#desktop-attachment)
keeps initial markup attachment conditional on the current parent wrapper's
interface. The separate Show call at `0x00925AFD` can reach
`0x0091A270`, which requests logical add at `0x0091A29F` only when the
Window's `+0x240` parent is null. Template retry starts from the requesting
Window and uses its current parent chain.

### Binary and XML provider registration

STATIC. PE RTTI, table reads and LLVM disassembly identify `0x00985560`
as slot `+0x0C` of these binary-markup factories:

| Factory | Table |
| --- | --- |
| `Sqwt::Markup::ResourceDictionaryFactor` | `0x00FA2BCC` |
| `Application::Main::SqwtInterface::SsdDataReaderFactor` | `0x00FA2BF4` |
| `Sqwt::Markup::XmlDataMakerFactor` | `0x01083608` |

The first derives from `ConfigurationFactor`. The other two derive through
`ResourceDictionaryFactor`. In this factory context, `ResourceFactor` table
`0x010832F0` selects `0x00986050` at `+0x0C`. That handler takes the current
control-stack top from the context's `+0x34/+0x38` vector and stores it at
context `+0x18` (`0x009860A3`), under its vector bounds checks. Its end hook
at `+0x14 -> 0x00985540` clears the owner at `0x00985544`.

`0x00985560` calls factory virtual `+0x20` at `0x0098556B` and stores its
result at context `+0x19C` (`0x0098556F`). With that result and owner
`+0x18` both nonnull, it tailcalls `0x00930E90` at `0x00985583`. This
establishes the owner within an admitted binary Resources scope. It does not
bind that owner or returned provider to the profile Window.

The ordinary XamlReader calls format test `0x00981050` at `0x0096A834`.
The test compares the supplied payload's first word with `0x70DD` at
`0x00981056`. A true result selects the binary reader through
`0x0096A871 -> 0x009C6270`. Its node traversal `0x009808C0` dispatches the
selected factory's `+0x0C` at `0x0098093B`, under node-count and skip-result
guards. The factory comes from the array at `0x0136358C`, which no statically
reachable code fills ([populated map](../resource/sqwt-markup-factors.md#which-map-is-populated)).
A false test branches at `0x0096A83E` to the textual path and calls
`0x0096A580` at `0x0096A8A2`.

MARKUP. The authenticated decoded profile payload above is XML and fails this
word predicate. If those unchanged bytes reach the format test, the load takes
the textual path rather than the binary-factory dispatch. The selected payload
and any transformation or replacement before this test remain UNKNOWN.

STATIC. The ordinary XML `.Resources` branch constructs `XamlResources`
through `0x0094BA00 -> 0x0094E770` with the current markup element retained.
Table `0x0106D980` routes its ResourceDictionary child to `0x0094A330`,
which passes the owner through `0x0094A40C -> 0x00545F20` into wrapper
`+0xD0`. The dictionary Source hook uses that owner for the separate
`0x00946693 -> 0x00930E90` registration described above. This path leaves
factory handler `0x00985560` outside the unchanged-XML load. Neither branch
establishes a provider for the profile's exact Window template key. Current
profile and ancestor providers, cache state, retry timing, root attachment and
visible Check remain UNKNOWN.

## Job header and crystal boundary

`setCharaSkillName` gets `getStateMainSkill`, `getStateMainSkillLevel` and
`getMainClassOrJob` from the examined actor. When class and class/job match,
it substitutes job argument 0; otherwise it retains the job. It sets
`TextBlock_SkillRank` through text row 231 with `(class,level,job)`
(`widget/pcprofilewidget.lua:45-69`).

`getMainClassOrJob` returns the base skill for a non-player; for a player it
returns nonzero `_getJob()`, otherwise the base skill
(`chara/charabaseclass_ffxivbattle.lua:91-110`). The
[active-job state contract](../actor/job-soulstone-state.md) owns the native
job byte, its receive path and its distinction from important-item
possession. Here the job value is an input to text formatting. The inspected
profile script does not use it to select an item catalog or icon.

Literal searches over both selected profile scripts found no
`Button_JobStone`, `Grid_JobStone`, `getJobItemId` or `hasJobStone`.
Inspection of their complete setters, initialization, update handler,
focus mapping and item-detail consumer found no corresponding crystal
branch. The form and equipment-template inventory above independently
establishes that those identified resources declare ordinary gear controls
and no crystal control. It does not prove rendered absence across the
missing window template, native-created children, skin resources and a
retail visual observation.

The exact remaining edges are the executed 24238 descriptor/policy to its
serialized request, that request to a correlated incoming update sequence,
and the remaining profile resource/native presentation to an observed retail
window. Adding a remote crystal slot is therefore not established as a
retail requirement by this evidence. Neither active-job text nor local
package-101 ownership supplies the missing presentation edge.

## Reproduction

Authenticate the executable and selected canonical Lua members against the
identities above. Use PE section mapping, not `VA - base` as a file offset.
Decode each selected function from its actual entry or the bounded
instruction ranges above in x86-32 mode. Confirm the data dwords
`[0x00FE050C] == 0xFE` and `[0x00FE0520] == 0xF9`, the binding string at
`0x00FD846C`, and execution-table entry `[0x01057154] == 0x0089B3F0`.
Select `0x0146` with the high dispatcher tables described in
[receive dispatcher ranges](../net/receive-dispatch-ranges.md), then follow
the listed direct calls and the retained record fields. For the package flag
and callback receiver, disassemble `0x006F41A0`, `0x006EF160`, and
`0x00702E30` with LLVM 21.0.0 `llvm-objdump -d --x86-asm-syntax=intel`.
Check both paths that store record `+7` and the clone path that preserves
package `+0x20`.

For Lua, inspect the cited functions in full, compare the explicit button
map with the item-update dispatch, and search the two complete profile
scripts for the crystal consumers listed above. This procedure reproduces
the static source/cache contract. For the named form, replay the three
identified SQEX exports, parse their exact documents, compare `.//Button`
Names with the Lua map, inspect the equipment template's descendants and
join each used style by element type and style name. Preserve the missing
window-template and unread-skin boundaries. A retail visual specimen or
further bounded presentation evidence is required for the rendered-crystal
question.
