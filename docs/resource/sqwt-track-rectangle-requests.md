# Sqwt Track and ScrollBar rectangle requests

The native Track arrange override computes a Thumb rectangle from supplied
Track fields, a final size and the child's desired size. The desired-size
branch recomputes the rectangle. This page records those requests and the
ScrollBar and selected float Slider routes that precede them. Final layout
and rendering remain UNKNOWN.

The [Sqwt parts study](sqwt-tab-scroll-text-parts.md) owns the Control layout
rules, style parts and unresolved-background questions. STATIC below means an
instruction, string or RTTI observation. Property roles inferred from descriptor
and name associations are identified separately.

## Executable and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32 image
base `0x00400000`. All addresses on this page are VA.

The producing instruments are Ghidra through `ghidra-cli` for focused
disassembly, cross-references and decompiler leads, and Node Buffer reads for
independent PE section mapping, instruction-byte comparison, relative-target
calculation and RTTI walks. The pointer path uses `llvm-objdump -d` and
little-endian table reads through the same PE section mapping. The
observations below derive from instructions
and data. Decompiled types and expressions are leads, not original source.
These are static observations, not target execution or live layout results.

| Function | Inclusive VA range |
|---|---|
| Track arrange | `0x0099BD90..0x0099BFD9` |
| Float Slider viewport refresh | `0x00997030..0x00997091` |
| Float Slider horizontal style route | `0x0099759C..0x00997680` |
| ScrollBar measure | `0x00989D60..0x00989EE4` |
| ScrollBar arrange | `0x00989EF0..0x0098A0AD` |
| Vertical part name assignment | `0x00970B30..0x00970D18` |
| Track constructor | `0x0099C460..0x0099C678` |
| Track inherited measure | `0x0092A250..0x0092A2F4` |
| Arrange request helper | `0x0093A870..0x0093AAA1` |

The complete Track arrange body is `586` bytes with SHA-256
`ad91719bb6767be6375a26cda8a3e11332e0ce95c0541d1882c3b9e139c043fb`.

## Classes and vertical part path

The offset-0 vftables have the layout slots below. STATIC. The RTTI catalogs
use RVA, so add the image base before comparing them with these VAs:
[RTTI](../../config/ffxivgame.rtti.json) and
[vtable slots](../../config/ffxivgame.vtable_slots.jsonl).

| Class | Offset-0 vftable | Arrange slot 54 | Measure slot 55 |
|---|---|---|---|
| ScrollBar | `0x0107798C` | `0x00989EF0` | `0x00989D60` |
| Track | `0x0107A54C` | `0x0099BD90` | `0x0092A250` |
| Thumb | `0x0108488C` | `0x00937480` | `0x00937310` |

The type descriptor names are
`.?AVScrollBar@Primitives@Controls@Sqwt@@`,
`.?AVTrack@Primitives@Controls@Sqwt@@` and
`.?AVThumb@Primitives@Controls@Sqwt@@`. Their type descriptors are
`0x012E60D0`, `0x012E7934` and `0x012EA47C`, respectively. The COL offset
is zero for each table above. Other subobject tables do not supply the layout
identities in this table.

The name assignments in `0x00970B30..0x00970D18` identify these members.
STATIC.

| Owner | Member | Assigned name | Name string VA |
|---|---|---|---|
| ScrollViewer | `+0xC78` | PART_VerticalScrollBar | `0x010730AC` |
| ScrollBar | `+0x384` | PART_UpButton | `0x010730C4` |
| ScrollBar | `+0x388` | PART_DownButton | `0x010730D4` |
| ScrollBar | `+0x380` | PART_Track | `0x010730E4` |
| Track | `+0x2C8` | PART_Thumb | `0x010730F0` |

The UpButton, DownButton and Track assignments guard null members. The Thumb
assignment has no separate null test. These names establish this object path,
not its current owner, lifetime or live state.

## Track input associations

The constructor associates the following fields with descriptors. The
initializer ranges associate those descriptors with the named strings. The
addresses and associations are STATIC. Interpreting the fields as the
corresponding properties follows those associations.

| Track field | Name | Descriptor | Name string VA | Initializer range |
|---|---|---|---|---|
| `+0x2A4` | Maximum | `0x01360EE4` | `0x0107A388` | `0x00F284A0..0x00F284C3` |
| `+0x2AC` | Minimum | `0x01360F50` | `0x0107A390` | `0x00F284D0..0x00F284F3` |
| `+0x2B4` | Value | `0x01360F74` | `0x0107A3A4` | `0x00F28530..0x00F28553` |
| `+0x2BC` | ViewportSize | `0x01360F08` | `0x0107A3AC` | `0x00F28560..0x00F28583` |
| `+0x2C4` | Orientation byte | `0x01360F2C` | `0x0107A398` | `0x00F28500..0x00F28523` |
| `+0x2C6` mask `0x20` | IsDirectionReversed | `0x01360EC0` | `0x0107A374` | `0x00F28470..0x00F28493` |

The constructor passes `1.0` for Maximum, `0.0` for Minimum, Value and
ViewportSize, and byte `1` for Orientation to the respective property helpers.
These helper arguments do not establish universal effective defaults. It sets
`+0x2C8` to `this+0x2CC` and calls `0x009CA650` at that member. STATIC.

Arrange selects width-axis arithmetic for Orientation byte zero and
height-axis arithmetic for any nonzero byte. IsDirectionReversed
selects direction in the forward rectangle and inverse value requests below.

## Height-axis Track request

The following inputs describe the height-axis branch of
`0x0099BD90..0x0099BFD9`:

- Maximum `M`, Minimum `m`, Value `v` and ViewportSize `V`.
- Nonzero Orientation and flag `b = (+0x2C6 & 0x20) != 0`.
- Supplied final size `(W,L)`.
- Child pointer `p = [Track+0x2C8]` and desired height
  `h = float[p+0x12C]`.

The ordered finite algebra below summarizes the observed arithmetic. It is
not a bit-exact floating-point model.

1. Select `q = M-v` when `b` is set, otherwise `q = v`.
2. Compute `R = M-m` and store `D = V+R` as a float.
3. Start `r` at zero. If stored `D` is not ordered-equal to zero, recompute
   `V/(V+R)` and store it as float `r`.
4. Start `T` at `L`. If the float-stored difference `r*L-h` is negative,
   recompute `T = (L-h)/(R/D)` and store it as a float.
5. Start `y` at zero. If stored `D` is not ordered-equal to zero, compute
   `T*((q-m)/D)` and store it as float `y`.
6. Submit rectangle `(0,y,W,T*r)` to the child through `0x0093A870`.
   Copy `(W,L)` unchanged to the output size.

STATIC for the reads, arithmetic, stores and branches. The reversed
`q=M-v` is float-stored before the later subtraction of `m`. The formula
is not `M+m-v`. `R` remains an x87 intermediate. The ratio recomputes
`V+R` rather than simply reusing the float-stored `D`. The desired-height
difference is float-stored before comparison. Adjusted `T` and `y` are
float-stored, and the requested height uses `T*r`. Those stores and x87
intermediates prevent treating the algebra as exact floating-point equivalence.

The desired-height branch is a recomputation, not a conventional minimum clamp.
As conditional finite symbolic arithmetic, `M=80`, `m=0`, `V=20`,
`L=100` and `h=30` give `T=87.5` and requested height `17.5`.
This is an unexecuted algebra example, not a runtime result. Replacing that
branch with `max(h,proportionalHeight)` does not describe these instructions.

### Comparison and refusal limits

The guards at `0x0099BDFD..0x0099BE06` and
`0x0099BF5A..0x0099BF63` use FUCOM, FNSTSW, a test of AH against
`0x44`, and JNP. Ordered zero skips division. Unordered takes division
if execution proceeds with masked floating exceptions. STATIC.

At `0x0099BF21..0x0099BF2A`, FCOM compares zero with the float-stored
difference `r*L-h`. When execution proceeds with masked floating exceptions,
FNSTSW, a test of AH against `0x41`, and JNZ skip recomputation for equal,
positive or unordered stored difference. A negative stored difference takes
the recomputation. The floating-control environment is UNKNOWN.

There is no additional `R==0` or `D==0` guard inside the recomputation,
no finite-value rejection and no general clamp of Value, range, viewport,
position or length in this body. The child pointer is dereferenced without a
null check. These absences establish no safe domain, exception guarantee or
downstream acceptance of negative or nonfinite rectangles.

### ScrollBar inheritance into Track

STATIC. The constructed ScrollBar retains Track at `+0x380` and passes
it to the [logical child attachment](sqwt-font-property-inheritance.md#inheritance-gates)
at `0x0098A80D -> 0x009313C0`. That helper stores the parent at
`0x0093145B`, adds the child to the bar's `+0x260` list at
`0x00931482`, then calls the inherited pull on the Track at `0x00931489`.
Track's parent cell `0x0107A558 -> 0x0092B5D0` reads `+0x240`.
The bar's child cells `0x0107799C` and `0x010779A0` select
`0x00937140` and `0x00937170`. These include the constructed
children through `0x0092D680` and `0x0092C2F0` independently of the
optional template member.

STATIC. The matching property pairs have fixed scalar names. Both
descriptor flags include inheritance and propagation (`0x30` in source
and `0x3E` on Track). The source Maximum, Minimum and Value come from
[RangeBase](sqwt-binding-converter-parameter.md#rangebase-descriptor-indices).
Source ViewportSize is the ScrollBar's own descriptor, initialized at
`0x00F269F0..0x00F26A13` and used by the `+0x374` setter
`0x0098A100`.

| Property | Bar descriptor / ordinal | Track descriptor / ordinal | Track float store arm |
|---|---|---|---|
| Maximum | `0x0135ADC4` / 1 | `0x01360EE4` / 1 | `0x0099C279..0x0099C29A` |
| Minimum | `0x0135ADA0` / 2 | `0x01360F50` / 2 | `0x0099C2A3..0x0099C2C4` |
| Value | `0x0135ADF4` / 4 | `0x01360F74` / 4 | `0x0099C2CD..0x0099C2EE` |
| ViewportSize | `0x0135EC84` / 1 | `0x01360F08` / 5 | `0x0099C2F7..0x0099C318` |

The receiver lookup `0x00910F60 -> 0x00910B60` uses scalar
keys through `0x00965FF0` and replaces the incoming descriptor slot with
the receiver's match at `0x00910BE8..0x00910BEF`. The inherited getter
and setter pass the address of that slot at `0x009110BA..0x009110CC`
and `0x00912900..0x00912912`. In particular the source ViewportSize
ordinal 1 selects Track ordinal 5 on the child write. The Track
info table `0x0107A65C` takes setter slot `+0x0C -> 0x0091B440`,
which invokes `0x0099C210` as registered at `0x00F285CE`. The
float arms pass inherited mode to `0x0098A8B0 -> 0x009B9320`.
The Track constructor's float helper sets holder bit 0 and leaves bit 1
clear from the descriptor flags (`0x009C201F..0x009C2041`).
The writer admits mode 1 with those bits at `0x009B9354..0x009B9373`.
The transfer uses the property text getter and parser, so bit-exact
float copying is outside this join.

STATIC. The viewer supplies the current vertical bar's Maximum,
ViewportSize and Value at `0x009739BF`, `0x009739D6` and `0x009739F0`.
A changed notifying float write reaches `0x00953BA0 -> 0x00590380`.
The latter stores descriptor flags in event `+0x74` at
`0x00590401`. For a changed effective Value, the RangeBase callback
`0x00966CF0` also constructs a notification with Value flags at
`0x00966DF2..0x00966E1F`. The bar's property callback through
`0x0092DF20 -> 0x0093BD80 -> 0x00912AC0` feeds the flags and
current scalar name to the inherited child push at
`0x00912B6E..0x00912BD2`. The Track selector and stores above also
apply to these pushes.

INFERRED for the current attached standard Emote List bar with its
[stock parts and style](sqwt-listbox-constructed-parts.md#selected-viewport-and-basis-bar)
and unoverridden Track holders. Attach can pull values already present.
After a changed drag offset, the panel
[notifies and queues a viewer update](sqwt-listbox-constructed-parts.md#offset-application-and-scrollbar-geometry).
Once that update runs and its writes are admitted, the Track inherits
the refreshed values before a later move. A subsequent pointer sample
before the drain can still see the preceding Track Value. Live first
attachment, dispatch cadence, float text round-trip and pixels remain UNKNOWN.

### Conditional extent substitution

As conditional ordered finite algebra, suppose Orientation is nonzero,
`+0x2C6` bit
`0x20` is clear, `m=0`, `M=extent-viewport`, `V=viewport`,
`v=offset`, extent is nonzero, and the desired-height branch leaves `T=L`.
The requested thumb height then reduces to `L*viewport/extent` and `y`
to `L*offset/extent`. With that flag set instead, the same other assumptions
give `y=L*(extent-viewport-offset)/extent`. These substitutions describe
ordered algebra and leave the actual arranged dimensions and rounding open.

## Width-axis Track request

When the Orientation byte is zero, `0x0099BE2F..0x0099BEEE` uses
the width-axis version of the same finite algebra. For supplied final size
`(L,H)`, read the child's desired width `h` at `+0x128` in
`0x0099BE35`. Compute `D`, `R`, `r` and `q` as above. At
`0x0099BE64` the negative stored difference `r*L-h` takes the
recomputation `T = (L-h)/(R/D)`. Otherwise `T=L`. With a
nonzero `D`, `0x0099BE9F..0x0099BEB5` stores
`x = T*((q-m)/D)`. The rectangle request at `0x0099BFB4` is
`(x,0,T*r,H)`. The copy of the supplied final size is unchanged.
The guards and x87 limitations above apply to the width branch as well.

## Float Slider and its sound configuration styles

The standard install's SQEX containers were decoded with basename-keyed
Blowfish and their XML element and attribute locations checked. The table
identifies the carriers used below. Decoded markup is outside this page.

| Carrier under `client/sqwt` | Bytes | Container SHA-256 |
| --- | ---: | --- |
| `widget/ConfigSoundWidget.form` | 17417 | `c8f1bccce73ac9be0658a061bbbee94bccc70d07ff906ece6f78eae4fc542441` |
| `widget/ConfigSoundWidget.tpl` | 802 | `1481a37ce413c31bf1cdc478c5a77cfa2606f703558d58acd60bd119d139de4e` |
| `common/default.style` | 353783 | `632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0` |
| `common/default.skin` | 141967 | `6788f2986d9cc8aeab83fcdbcf7a9115d3576ecfabf40529cc861f41f0df5640` |

At form lines 59, 76, 97, 118 and 139, the five volume Sliders use
Maximum 100, SmallChange 1 and LargeChange 10. The sound-position Slider at
line 175 uses 80, 10 and 20 respectively. All six specify width 160,
`SqwtStyle=SLD_basis` and select `Style_Slider`. They omit Minimum,
Value, Orientation and direction reversal. Each has four self-targeted
repeat bindings. Left and pad LLeft request `Slider.DecreaseSmall`,
and Right and pad LRight request `Slider.IncreaseSmall`. The pad
attribute has one trailing ASCII space in each row. The visible Dolby
control at line 208 is a separate `TOG_config` ToggleButton.

`Style_Slider` at template lines 2-15 targets Slider, has an empty
`SqwtIsAutoSetSkin` and has no setters. A ValueChanged trigger requests
`UILuaCommands.SliderValueChanged` without a declared parameter. The
three command-trigger sound requests use numbers 20, 57 and 69 for
`SE_SYS_TestSound`, `SE_TestSound` and `SE_VOICE_TestSound` respectively.
The [Lua controls](https://github.com/XIVLegacy/xivl-client-scripts/blob/69b204159fcef6d69ae7eb247db48ce87a41c960/docs/config-sound-widget-contract.md#local-contract)
supply the config consumers. Native delivery of the value to this command
is outside this style trace.

### Sound preview release declarations

Three standard form Sliders add five targetless bindings each after their
four adjustment bindings. MEASURED from the standard form pinned above.

| Owner | Form lines | Command |
| --- | --- | --- |
| `Slider_SystemSE` | 82-86 | `SE_SYS_TestSound` |
| `Slider_SE` | 103-107 | `SE_TestSound` |
| `Slider_Voice` | 124-128 | `SE_VOICE_TestSound` |

Each group declares KeyBinding Left and Right with `IsUp=True`, PadBinding
LLeft and LRight with `IsReleased=True`, and MouseBinding LeftUp with
`HandledEventsToo=True`. Five of the six PadAction strings end in one
ASCII space. The exception is `Slider_SystemSE` LLeft. None declares a
command parameter, target or repeat override. The other three Sliders omit
these cue bindings.

STATIC. The [ordinary key construction](sqwt-command-parameter-consumer.md#actionmenu-keyboard-aliases)
passes IsUp to the gesture at `0x0094755D -> 0x0068C550`.
The matcher `0x0068C5D0` compares the event phase at +0x2B with the
gesture phase at +0x20 before key and modifier checks. The
[pad reader and construction](sqwt-command-parameter-consumer.md#actionmenu-padbinding-source)
pass IsReleased through `0x009488B6..0x009488C5` and
`0x009477A5 -> 0x0068C730`. The pad mask reader uses
`0x005557A0 -> 0x0097FC70`, which searches for each table name
case insensitively and returns on the end of that name. The trailing
space therefore leaves the matching LLeft or LRight bit available.

STATIC. The MouseBinding reader `0x00948720` tests the release
table at `0x00948853 -> 0x0094C1D0`. LeftUp maps to zero in
that table, and a successful match sets markup +0x168 to 1.
The common attribute reader at `0x009483B5..0x00948455` names
the separate HandledEventsToo byte +0x16A. Current event recipient,
actual matcher admission and cue playback remain open.

### Primary release into the Sound preview binding

STATIC. The generic MouseUp dispatcher calls input `+0xC0` at
`0x0091D563`, then, for primary mask 1, dispatches
MouseLeftButtonUp on the same node at `0x0091D58E`. The outer
strategy-0 route visits its target before ancestors. Thumb and float
Slider generic MouseUp cells select `0x0091F520`. Thumb's specialized
left-up cell selects `0x009CA4C0`, which requires the dragging bit and
raises DragCompleted at `0x009CA5BA`. A later ancestor Slider's local
mouse-binding walk at `0x0091F585 -> 0x009212A0` therefore follows the
Thumb completion call, provided the route and current owners survive.
The stop byte can end routed delivery. Each later binding has its own
handled-event gate.

The [completed callback](#float-slider-thumb-drag-and-release) requests
rounded Value and can raise ValueChanged only on an effective change.
The selected style's `UILuaCommands.SliderValueChanged` action has its
default kind-0 record and uses the event source Slider as target.
The preview binding has its own release matcher and command gates. It
can admit an unchanged Value or a release without active dragging.

The three [declared release bindings](#sound-preview-release-declarations)
retain HandledEventsToo. The binding loop admits that flag at
`0x0092132F..0x0092133D`. Release matcher `0x0094D8E0` requires
modifier equality, release flag 1, MouseUp id `0x18`, and primary state
byte `A+0x24` equal zero. After a successful match the gesture wrapper
`0x0094DB20` replaces the binding argument with kind-3 pointer data at
`0x0094DB85..0x0094DBE2`. This supplies the effective mouse parameter.

The cue bindings also omit CommandTarget. The loop's command call at
`0x009213C3` passes null target and null source event. For a resolved
RoutedCommand, `0x0091F590 -> 0x0091EE90` uses a nonnull current
keyboard-focus recipient and an admitted focus pair. Cue delivery
requires that route to visit a Slider with the matching current style,
with CanExecute admission and unhandled PreviewExecuted. Focus remains
a separate condition of the captured Thumb release.

CommandTrigger `0x009B11F0` checks Executed id `0x2A`, exact command
identity and any retained parameter condition. The three stock cue
triggers declare no source or parameter condition. The action walk
can bypass the collection when event bytes `+0x14/+0x15` are both 1.
On the admitted walk the three SoundPlayerActions request file numbers
20, 57 and 69, respectively. Each [SoundPlayerAction](sound-effect-triggers.md#soundplayeraction)
needs a current interface, and retention follows the
[pending-request priority check](sound-effect-triggers.md#pending-request).
Actual cue playback, current focus, attachment lifetime and completion
of the Lua value consumer remain conditional. This join covers primary
pointer release only.

The release instructions and vtables were checked using LLVM disassembly
and file-backed reads of the identified 1.23b executable. The installed
carriers and their decoded markup supply the binding and style entries.

### Keyboard release into the Sound preview binding

MEASURED. Each of the three [preview owners](#sound-preview-release-declarations)
declares separate Left and Right KeyBindings with `IsUp=True`. These six
bindings omit Modifiers, IsRepeat, HandledEventsToo, CommandTarget and
CommandParameter. Their four preceding adjustment bindings remain separate.
`Style_Slider` supplies the matching cue CommandTriggers and file numbers
20, 57 and 69. This section qualifies keyboard release only.

STATIC. The common markup constructor `0x00556D20` clears Modifiers
at `0x00556D6A`, target at `0x00556D87`, and the IsUp, IsRepeat and
HandledEventsToo bytes at `0x00556DAE..0x00556DBA`. The default argument
is initialized through `0x00556D7D -> 0x0052D330`. The selected keys
have no inline modifiers. Named-key table entries `0x012E2E30` and
`0x012E2E40` map Left and Right to `0x25` and `0x27`.
`0x0094755D -> 0x0068C550` transfers the key, modifiers, IsUp and
IsRepeat to gesture fields `+0x18`, `+0x1C`, `+0x20` and `+0x21`.
`0x009475B7 -> 0x006874D0` retains the argument, target and handled flag.
The effective preview defaults are zero modifiers, no repeat admission,
no handled-event override, null target and a kind-0 argument.

The [keyboard record producer](../input/keyboard-movement-bindings.md#keyboard-event-fields)
at `0x00552FE1..0x00553024` publishes the down, up and repeat flags
and current modifier bits before constructing the event at `0x0055303C`.
The root copies the event device's modifiers into `0x01356FC8` at
`0x0091AD3D`. For the up branch, it routes PreviewKeyUp at
`0x0091AD73`, then KeyUp at `0x0091AD82` on the same event.
This is the static normalized-record route.
Delivery retains the [current focus and route guards](../input/player-movement-command-origin.md#conditional-command-recipients).
The route uses the focus at KeyUp.

The float Slider input table `0x010790C4` has KeyUp cell `0x01079154`
pointing to `0x0091F3D0`. That worker visits associated command
bindings at `0x0091F3FA -> 0x00920D80`, optional provider bindings at
`0x0091F429`, then its own bindings at `0x0091F435`, both through
`0x00921110`. Earlier handlers and bindings can therefore change admission.
The explicit binding loop at `0x0092119C..0x009211AD` skips a handled
event unless the binding's HandledEventsToo flag is set. The selected
keyboard previews retain the default false flag.

KeyGesture matcher `0x0068C5D0` requires event `+0x2B` equal gesture
`+0x20`, rejects event repeat byte `+0x29` equal 1 when gesture `+0x21`
is zero, and compares event key `+0x2C` with the single key at `+0x18`.
The current modifier global must equal gesture `+0x1C` at
`0x0068C674..0x0068C67C`. These stock bindings therefore require an
unmodified, nonrepeat Left or Right key-up. The single-key branch keeps
the kind-0 argument and writes its repeat flag at `0x0068C688`.
It reads no Slider Value, retained key-down or prior ValueChanged state.

The loop calls command CanExecute at `0x00921210` and Execute at
`0x00921233`, passing null target and null source event for these bindings.
After result 1 and an unchanged binding collection stamp, it calls the
gesture's completion slot at `0x0092126D`. KeyGesture vtable
`0x00FC5AA4` maps that slot to `0x005584F0`, which sets event `+0x19`.
The null command target follows `0x0091F5AD..0x0091F5BC` to current
focus routing. Cue execution still requires an admitted command route
through the matching current Slider style, CanExecute, unhandled
PreviewExecuted and the [SoundPlayerAction interface and pending request](sound-effect-triggers.md#soundplayeraction).

An admitted release can request its cue when Value is unchanged. It does
not require a prior adjustment or prove completion of the Lua ValueChanged
consumer before preview. Current focus, attachment, command identity,
earlier handlers and playback remain conditional. This trace does not
establish initial focus acquisition, a retained physical press recipient,
pad release delivery or an OS input mapping. The native instructions,
vtables and key table were checked with LLVM disassembly and file-backed
PE reads, independently of the installed binding and style measurements.

### Pad release into the Sound preview binding

The selected [release declarations](#sound-preview-release-declarations)
use PadBinding `LLeft` and `LRight` with `IsReleased=True` on
`Slider_SystemSE`, `Slider_SE` and `Slider_Voice`. They omit repeat,
handled-event, target and parameter overrides. Native reader
`0x00948936..0x0094895D` associates the names at `0x0106D210` and
`0x0106D208` with masks 4 and 8. The trailing spaces in the measured
form retain the [named-mask match](#sound-preview-release-declarations).
`0x009477A5 -> 0x0068C730` constructs the selected gesture with axis
index zero, release byte 1 and repeat byte zero. The retained argument
starts at kind 0 and the target is null. STATIC and MEASURED.

The [configured logical-state producer](../input/controller-mapping.md#game-normalization-and-logical-output)
constructs the button mask before `0x00D32D00..0x00D32D38` compares it
with the previous mask. At `0x00D32D0F` it publishes newly cleared bits
as `(previous XOR current) AND previous` in record `+0x18`, then stores
the current mask at `0x00D32D31`. This is a logical release transition,
not a key-up descriptor or proof of a physical device mapping.

For an admitted pending adapter update, `0x0054827B..0x00548284`
copies the low 16 bits of record `+0x18` to adapter `P+0x40`.
The [adapter dispatch](../input/player-movement-command-origin.md#pad-record-to-routed-event)
requires its current event root, a changed-record admission and pending
byte `P+0x5D=1`. Constructor `0x009824B0` reads `P` slot 9, whose
`0x005483A0` returns `P+0x40`. It writes the result to event `A+0x40`
and its separate mutable copy `A+0x54` at `0x0098258A..0x0098258D`.
The same constructor initializes fresh-down bits `A+0x48` and available
held/repeat masks independently. These are not keyboard phase bytes.

The root routes the same event through PreviewPadChange and PadChange
at `0x0091AD15` and `0x0091AD24`. The current focus, route-entry,
recipient, attachment and stop conditions remain those of the
[pad route](sqwt-command-parameter-consumer.md#routed-padchange-and-repeat-match).
The float Slider input table `0x010790C4` supplies PadChange cell
`0x01079130 -> 0x0091F200`. That worker visits command-associated
matchers, optional provider bindings and its own bindings, in that order
(`0x0091F22A`, `0x0091F259`, `0x0091F265`). Earlier consumers can
change the event's available bits or handled state.

For the selected zero axis index and release byte 1, PadGesture slot 3
at `0x0099A340` takes `0x0099A350..0x0099A380`. It requires nonzero
raw released mask `A+0x40` and all selected mask bits in that raw mask.
With the stock false HandledEventsToo option, it also requires a nonzero
intersection of the selected mask and mutable available-release mask
`A+0x54`. For the single masks 4 and 8 this requires the corresponding
bit in both masks. The alternate true option uses the raw mask for the
intersection instead. The selected release branch reads no repeat byte,
modifier field, keyboard modifier global, retained press owner or Slider
Value. It returns without replacing the retained argument or writing its
repeat flag. In particular, the keyboard preview's exact-modifier and
nonrepeat tests do not apply to this pad matcher branch.

The explicit loop `0x00920340` first skips a handled event unless the
binding allows handled events. Its admitted matcher call at `0x0092042A`
is followed by command CanExecute at `0x00920440` and Execute at
`0x00920463`, with the retained argument, null target and null source
event. Current command routing and exact style-trigger admission lead to
the same [SoundPlayerAction requests](#primary-release-into-the-sound-preview-binding),
file numbers 20, 57 and 69. These retain their interface and pending-request
guards. No direct playback or guaranteed Lua value-consumer ordering follows.

On execution result 1 and an unchanged collection stamp, the loop calls
gesture slot 7 at `0x0092049D`. PadGesture `0x0099A440` passes its mask
and release byte to `0x009825D0`. For release 1, `0x009825EB` clears
only the selected bits in `A+0x54`. It sets handled byte `A+0x19`
only when fresh-down `A+0x48` and remaining release `A+0x54` are both
zero. The raw released mask remains available separately.

An admitted logical release can request a cue when Value is unchanged.
The transition requires prior logical state, but the matcher records no
UI recipient from that earlier state. Current focus and command ownership
at release remain necessary conditions. Initial focus, hardware mapping,
repeat cadence, live delivery, actual playback and completion of the Lua
ValueChanged consumer remain unobserved. LLVM disassembly and direct PE
instruction, vtable and string reads checked this path. Authenticated
installed markup supplies the selected masks, defaults and cue identities.

### Horizontal style parts and construction

The `SLD_basis` parts at style lines 5649-5652 refer to
`Button:BTN_basis_slidebarSlidingH` for HorizontalSlidingThumb and
`Window:SLD_basis_bgH` for HorizontalBackground. The background Frame
at lines 507-517 uses its N skin for Normal and Disabled and its H skin
for Hover, Active and Focused. Their three stretch cells at skin lines
1032-1041 have widths 18, 4 and 18, height 32 and HitMargin 4,0,4,0.
The Thumb's Frame at style lines 1565-1575 uses the same skin for all five
conditions. Its one stretch cell at skin lines 1029-1031 is 10 by 32 with
no HitMargin. Neither part declares a SkinMargin.

The float Slider constructor calls float RangeBase at
`0x009983CC -> 0x00967850`. Its x87 loads and calls to `0x009C1FD0`
initialize the following float properties. The descriptor initializer
range `0x00F23FA0..0x00F24083` associates the descriptors with the
property-name strings. STATIC.

| Property | Descriptor | Constructor call | Initial value |
| --- | --- | --- | --- |
| LargeChange | `0x0135AE1C` | `0x009678C0` | 1.0 |
| Maximum | `0x0135ADC4` | `0x009678E3` | 1.0 |
| Minimum | `0x0135ADA0` | `0x00967906` | 0.0 |
| SmallChange | `0x0135AD7C` | `0x0096792B` | float bits `0x3DCCCCCD` at `0x00FA4968` |
| Value | `0x0135ADF4` | `0x0096794E` | 0.0 |

These are the values after the RangeBase constructor. Before returning, the
float Slider constructor loads float bits `0x41200000` (10.0) from
`0x00FA95A0` at `0x0099856D`, stores the operand at `0x00998579`, and calls
`0x00967500` at `0x00998583`. That setter supplies Maximum descriptor
`0x0135ADC4` at `0x0096750F` and calls the typed float property store
`0x009B9320` at `0x00967528`. The effective constructor Maximum for this
Slider is 10.0 before markup and script writes. STATIC.

The ordinary markup factory below uses this constructor. The named Log
Settings opacity sliders declare SmallChange and LargeChange but omit
Maximum. Their configured initial values reach the separate `Value` setter.
The inline markup and script requests are in the
[Log Settings control declarations](../input/log-setting-opener-press-links.md#font-size-and-opacity-controls).

The float Slider's default template constructor `0x00997C50` calls
`0x00996BD0`, which constructs a Track and names it `PART_Track` at
`0x00996C28`. The Track constructor above constructs its Thumb.
For Slider byte E+0x375 zero, `0x009975AF..0x009975D4` assigns
`Slider:HorizontalBackground` to E. At `0x009975F4..0x00997635`
the same helper receives target `PART_Track:PART_Thumb` and style
part `Slider:HorizontalSlidingThumb`. The nonzero branch requests
the vertical names. This joins the named styles to distinct owners.

The float Slider's template attachment callback at table cell
`0x010792F8 -> 0x00997390` stores the resolved Track at E+0x378.
On the admitted path it writes Track ViewportSize 1.0 at
`0x009974D6` and requests Thumb size (8.0, 8.0) at
`0x00997519 -> 0x00929C40`. The latter call writes the raw
size pair at Thumb+0x280 and +0x284.

The horizontal refresh `0x0099703E` uses the Slider scalar
at E+0x1B4 for the divisor. It reads range fields E+0x344 and
E+0x34C, subtracts them and requests ViewportSize
`(8.0 / divisor) * (maximum - minimum)` at `0x00997089`
via `0x0099C1D0`, descriptor `0x01360F08`. The double
constant is at `0x00F57E48`. The nonzero orientation branch uses
E+0x1AC. The style route at `0x00997793` and table cell
`0x01079278 -> 0x00997370` both reach the refresh.

Thumb cells `0x01084928`, `0x01084954` and `0x01084978` supply
the size accessor `0x008E92C0`, scale getter `0x0092B600` and
resolved-skin callback `0x00938740`. They share the
[skin-derived size path](sqwt-number-input-button-frames.md) with
Button. The callback can replace the raw size pair after a successful
style lookup. Desired width at Track arrangement also passes through
[FrameworkElement measurement](damage-plate-form-rules.md#canvas-measurement).
The final ordering between the attachment write, style publication
and measurement, effective scale, first rectangle and first draw
remain unobserved for this installed form.

### Focus from the float Slider thumb

STATIC. The float Slider, Track and Thumb input tables at `0x010790C4`,
`0x0107A424` and `0x01084764` all select `0x0092EB90` in input slot
`+0xAC`. It calls the base at `0x0092EB99`, then requires an unhandled
event and the complete receiver equal to event original source at
`0x0092EB9E..0x0092EBAF`. The admitted preview left-down calls
`0x0092EA10` at `0x0092EBB7`.

The Thumb constructor requests Focusable false at
`0x009CA754..0x009CA75C -> 0x0093C3C0`, descriptor `0x0135975C`.
Track construction at `0x0099C48C` takes the FrameworkElement
base path and retains the
[UIElement default](sqwt-qualified-property-lookup.md#actionmenu-stackpanel-focus-declarations).
The float RangeBase constructor uses Control, which requests IsTabStop
true at `0x00938F49..0x00938F53` and Focusable true at `0x00939063`.
The installed BGM Slider at form line 59 has no local Focusable or
IsTabStop attribute.

Track inserts its Thumb at `0x0099C65F -> 0x009313C0`. The float
Slider requests its default Track template at
`0x00997CBB -> 0x00938170`. The admitted current-template branch
at `0x00936EB9..0x00936ED7` calls the same attachment helper on
the template root. The helper stores the complete logical parent
at child `+0x240`, including at `0x0093145B`. With those links
retained, the chain is Thumb, Track, Slider.

When the Thumb fails the non-Window receiver checks in `0x0092EA10`,
the branch at `0x0092EB0F` searches logical parents through
`0x0092B150`. On the default chain, an eligible Slider can receive
the input focus request at `0x0092EB25`. The
[ancestor checks](sqwt-number-input-pointer-edit.md#focus-before-the-quantity-step)
and subsequent focus admission still apply. This path requests focus
during preview down.

Thumb input slot `+0xC4` selects MouseDown handler `0x009CA380`.
On the unhandled path it requests capture through input slot `+0x3C`
at `0x009CA420`. The Slider's MouseDown subscriber `0x00996EA0`,
bound at `0x00998478..0x0099848D`, requires original source equal
to the current Track at `0x00996EF0..0x00996EF9`. Only that path
can select the large adjustment commands at `0x00996F83..0x00996F94`.
A Thumb original source fails the comparison. Drag deltas use the
separate callback `0x00996C90`. Pointer containment, retained focus
and actual delivery remain unobserved.

### Float Slider thumb drag and release

STATIC. The selected markup factory table cell `0x0106DF58` selects
`0x00952280`, which calls float Slider constructor `0x009983A0`
at `0x009522EB`. That constructor binds callback
`0x00996C90` into the DragDelta handler at Slider S+0x3B0
(`0x0099849B..0x009984B7`) and callback `0x00996FE0` into the
completed handler at S+0x3E0 (`0x009984C0..0x009984E1`).
Template attachment `0x00997390` first removes those handlers from
its old Track's Thumb (`0x009973D1..0x00997411`). After resolving
PART_Track into S+0x378, it subscribes the delta handler to that
Track's current Thumb, T+0x2C8, for descriptor `0x01363730` at
`0x0099747A..0x0099749B`. It subscribes the completed handler
for `0x0136373C` at `0x0099749D..0x009974C4`. These are
[DragDelta and DragCompleted](../input/sqwt-scroll-and-drag-events.md#thumb-drag-event-names).
The subscription is on the Thumb, with the Slider retained as callback owner.

STATIC. The shared [Thumb pointer route](../input/sqwt-scroll-and-drag-events.md#thumb-pointer-into-the-vertical-listbox-offset)
sets dragging and preferred pointer on an admitted down. A move while
dragging dispatches current-minus-previous sampled coordinates, then stores
the new sample. The float callback checks S+0x378 nonnull at
`0x00996C93..0x00996C9A`. It sends event floats +0x1C and +0x20
to current Track virtual +0x104 at `0x00996CC2`. Track primary
cell `0x0107A650` selects `0x0099BBB0`. The result is stored as
binary32 and passed to float RangeBase Value setter `0x00966C00`
at `0x00996CCA`. The preceding literal 0 and 1 remain arguments
for that setter. Track returns with only the two delta arguments removed.
The current Track result supplies the request directly.

For finite comparable inputs with Minimum `m <= M` Maximum and the
current Thumb present, `0x0099BBB0` uses the following inputs. STATIC.

| Track Orientation | Stored travel D | Selected delta | Instruction range |
| --- | --- | --- | --- |
| zero | Track ActualWidth minus Thumb ActualWidth | deltaX | `0x0099BBB0..0x0099BBFB` |
| nonzero | Track ActualHeight minus Thumb ActualHeight | deltaY | `0x0099BBFD..0x0099BC30` |

A nonpositive D returns Track Minimum. Otherwise the x87 sequence
at `0x0099BC34..0x0099BC3F` computes `(selected delta / D) * (M-m)`
and stores the adjustment as binary32. Mask 0x20 at T+0x2C6 negates
that stored adjustment when set. It adds the adjustment to current
Track Value T+0x2B4, stores the proposal as binary32, floors at m,
then caps at M (`0x0099BC43..0x0099BC9B`). The vertical ScrollBar uses these same inverse-request instructions.

STATIC. The Thumb's admitted up clears dragging and preferred pointer,
then raises DragCompleted. The float
completed callback `0x00996FE0..0x00997028` reads SmallChange at
S+0x354 and requested Value at S+0x35C. It adds half SmallChange,
divides by SmallChange, calls `0x009D6600` at `0x00997000`,
converts the returned integer back to float, multiplies by SmallChange,
and calls `0x00966C00` at `0x00997021`. Constant
`0x00F59898` is the double 0.5. The conversion helper has
CVTTSD2SI at `0x009D6615` and an x87 integer-conversion path
with residual correction at `0x009D6636..0x009D66AA`.
For the ordinary nonnegative Sound range and positive SmallChange,
finite in-range quotients truncate toward zero. Thus release quantizes
to the nearest step, with an exact positive half-step choosing the
higher step. Exceptional arithmetic and nonstandard floating-control modes remain open.

Both move and release use [the same float Value notification](#float-adjustment-and-valuechanged).
An effective change can run the selected ValueChanged style and its Lua
readback. The notification path checks for a changed effective value.
The integer Slider constructor `0x009985A0` binds
`0x00996CE0` at `0x0099869B..0x009986B7`. That adjacent move
callback calls `0x009D6600` before integer setter `0x00967090`
(`0x00996D12..0x00996D1C`). That conversion belongs to the integer path.

INFERRED for the installed Sound selection above when the current visible
Thumb receives down, its capture and current Slider/Track attachment stay
valid, and subsequent move and up are delivered in the same coordinate
space. Fractional moves can reach the existing SliderValueChanged path
before release, whose inherited Lua dispatcher floors its current read.
Release separately quantizes to SmallChange and can publish a final
change. The inverse samples the current Track Value on each move. Inherited
property refresh timing, actual dimensions, scale, event cadence, clipping,
first hit, final pixels and audio application remain runtime inputs. Track
clicking, release cues and persistence have their own routes.

To reproduce, authenticate the executable and the Sound carriers above.
Use LLVM objdump on the constructor, attachment, two callbacks, Track
inverse and conversion ranges. Use Python struct reads to map the file-backed PE sections
to check the callback immediates, event descriptors, Track dispatch cell,
relative call targets, float stores and 0.5 constant. Distinguish static
finite arithmetic checks from a live drag on the installed form.

### Float Slider Track press and large adjustment

STATIC. Float Slider construction retains callback `0x00996EA0` and its
complete Slider owner S in the handler at S+0x380
(`0x00998475..0x0099848D`). The
[template attachment](#float-slider-thumb-drag-and-release) removes that
handler from the old Track's input interface at `0x00997413..0x0099742B`.
After resolving the new Track T into S+0x378, it subscribes the same handler
to T+0xB4 with descriptor `0x013594F0` at
`0x009974DB..0x009974F8`. This is the named `MouseLeftButtonDown`
subscription, distinct from the Thumb's DragDelta and DragCompleted handlers.
The [ScrollBar Track route](../input/sqwt-scroll-and-drag-events.md#primary-press-on-the-standard-emote-list-track)
records the descriptor's id 0x0E, initializer `0x00F22D00` and generic
changed-button-mask-1 sender. Current template attachment and delivery to the
selected Track remain conditions.

STATIC. `0x00996EE1..0x00996EF9` requires the pointee at event+0x10 to be
clear and event OriginalSource at +0x0C to equal S+0x378. A Thumb original
source fails this comparison. The callback takes the point provider from
event+0x2C and calls `0x00919BB0` at `0x00996F08` with S as the relative
receiver. That helper obtains the point through provider virtual +0x28,
copies the pair, subtracts the relative receiver's +0x24/+0x28 translation,
and follows +0xA4 to subtract ancestor translations
(`0x00919BB3..0x00919BF8`). The relative receiver is Slider S, and the Track
helper consumes that same pair. The helper does not apply a scale or rotation
in this instruction range.

The callback passes that point to T virtual +0x108 at
`0x00996F0D..0x00996F20`. Track primary cell
`0x0107A654 -> 0x0099BCA0` selects the same helper used by the vertical
ScrollBar page route. For finite inputs and orientation byte T+0x2C4 zero,
the horizontal arm admits `0 <= x < T.ActualWidth` at
`0x0099BCB2..0x0099BCCE`. It reads current Thumb T+0x2C8 and ThumbLeft
at Thumb+0x24, passes `(x - ThumbLeft, 0)` to T virtual +0x104, then
subtracts T's retained Value at +0x2B4
(`0x0099BCD4..0x0099BD18`). The
[inverse](#float-slider-thumb-drag-and-release) still uses its current
range, Thumb extent, travel and direction mask. The out-of-axis branch at
`0x0099BD83` returns the zero left on the floating-point stack. Thumb
availability and finite dimensions are prerequisites for the admitted arm.

STATIC. The result is stored as binary32 at `0x00996F22`. The comparison
at `0x00996F62..0x00996F7C` loads zero, compares zero with that result,
tests AH mask 0x41 and uses JP for the lower branch. The descriptor choice is:

| Result | Descriptor | Command |
| --- | --- | --- |
| Positive or either signed zero | `0x01360870` | `Slider.IncreaseLarge` |
| Negative | `0x01360910` | `Slider.DecreaseLarge` |

For equality the masked status is 0x40, which has odd parity and does not
take JP. For a positive result it is 0x01, also odd. A negative result gives
masked zero and takes JP. The unordered masked status 0x41 also takes JP,
but exceptional inputs are outside the finite rule above. In particular,
the helper's zero return selects IncreaseLarge rather than no command.
The ASCII names at `0x01078E0C` and `0x01078E24` are associated with those
descriptors by initializers `0x00F27EA0` and `0x00F27F20`, respectively.

The request at `0x00996F94 -> 0x00927FA0` supplies the same Slider input
interface S+0xB4 as explicit target and the initialized empty command
parameter. The callback sets event byte +0x19 to 1 only after that call
returns (`0x00996F9D`). The command route's CanExecute, PreviewExecuted,
Executed and any preceding handlers remain separate gates. This callback
does not resolve its target from stored keyboard focus.

STATIC. The float Executed handler `0x00996DA0` first calls the base store
and requires its incoming handled pointee to be clear. With input-interface
receiver I equal to S+0xB4, the two descriptor branches read I+0x2A8 and
add or subtract I+0x288 at `0x00996DF2..0x00996E1A`. These are S's
requested Value lane +0x35C and LargeChange +0x33C. The RangeBase
constructor associates LargeChange descriptor `0x0135AE1C` with +0x33C
at `0x00967887..0x009678C0`. After storing the proposal and marking the
Executed event handled, the common tail divides by SmallChange
(I+0x2A0, S+0x354), calls `0x009D6600`, multiplies back by SmallChange,
and requests Value through `0x00966C00`
(`0x00996E4A..0x00996E87`). The
[typed Value path](#float-adjustment-and-valuechanged) clamps and publishes
ValueChanged only when the effective float changes. A whole in-range value
with the installed Log Settings SmallChange 1 and LargeChange 2 therefore
proposes a step of 2 before that clamp. This is distinct from the Thumb's
half-step completion rule.

INFERRED for the [selected Log Settings sliders](../input/log-setting-opener-press-links.md#font-size-and-opacity-controls)
when the current default Track and Thumb are retained, the actual original
source is T, the handled gate admits, the supplied point and current native
geometry are finite and the command route succeeds. One delivered named
down can request that large adjustment. A point on the painted rail alone
does not establish the native original source or those current fields.
Slider-relative point units, Track dimensions, ThumbLeft, clipping, scale,
direction state and intervening callbacks remain inputs. The callback has
no local repeat discriminator or repeat-timer setup. These instructions do
not establish a held-repeat rate or lifecycle, a page request on release,
Thumb dragging, or physical OS delivery.

To reproduce, authenticate the executable above and inspect the constructor,
attachment, callback, Track +0x108 helper and float Executed ranges with
Ghidra. Map the PE sections independently to verify the instruction bytes,
the two Track dispatch cells, descriptor-name strings and call targets.
Check the x87 status/parity branch for equality separately from the negative
case. These static checks do not execute the client or observe a rail click.

### Held reports on the default float Slider Track

STATIC. The [stored-state provider](../input/sqwt-rapture-mouse-device.md#concrete-stored-state-virtual-methods)
returns the primary-on mask through slot `+0x14` and the repeat mask through
`+0x1C`. The [held-report producer](sqwt-listbox-constructed-parts.md#primary-hold-reports)
uses the latter for separate PreviewMouseRepeat and MouseRepeat requests at
`0x0091AB1F` and `0x0091AB3D`. The held loop constructs an argument with
pressed byte 1, but assigns descriptors `0x013594C0` and `0x013593B4`,
not MouseDown. Initializers `0x00F22B80` and `0x00F22BB0` associate those
descriptors with ids `0x1B` and `0x1C`.

Ghidra CLI disassembly and Python section-mapped PE reads qualify the
following dispatch join. The generic id map at `0x0091D818` and jump table
at `0x0091D760` select `0x0091D412` for id `0x1B` and `0x0091D424`
for id `0x1C`. These arms call input slots `+0x9C` and `+0xA0`.
The selected default chain has these cells:

| Receiver | PreviewMouseRepeat cell | MouseRepeat cell |
| --- | --- | --- |
| Float Slider | `0x01079160 -> 0x0091C780` | `0x01079164 -> 0x0091C7B0` |
| Track | `0x0107A4C0 -> 0x0091C780` | `0x0107A4C4 -> 0x0091C7B0` |
| Thumb | `0x01084800 -> 0x0091C780` | `0x01084804 -> 0x0091C7B0` |

STATIC. Both functions only forward the current event to the handler store
when owner/store pointers exist and event stop byte `+0x17` is clear
(`0x0091C780..0x0091C7A5`, `0x0091C7B0..0x0091C7D5`). They do not
rewrite it to MouseLeftButtonDown or issue a page command. By contrast,
the [RepeatButton repeat handler](sqwt-listbox-constructed-parts.md#primary-hold-reports)
at cell `0x0107989C -> 0x00998890` has its own admitted Click call at
`0x009988B2`. Track is not that RepeatButton path.

The [handler matcher](sqwt-command-parameter-consumer.md#handler-matching)
requires descriptor identity or a registered handler descriptor with id
`0x59` (`0x005715C5..0x005715DB`). The page callback's subscription above
uses MouseLeftButtonDown descriptor `0x013594F0`, id `0x0E`. It is neither
repeat descriptor nor a wildcard registration.

INFERRED. With this default Track/Thumb chain and page subscription retained,
a repeat report that retains its descriptor cannot invoke that page callback.
One admitted named down can request one large adjustment. Subsequent held
reports introduce no automatic page request through the selected Track or
Slider handlers. Extra registered handlers, descriptor mutation, replacement
parts and further down transitions are outside this finding. Physical OS
delivery and the complete current callback set remain UNKNOWN.

To reproduce, authenticate the executable above, inspect the two descriptor
initializers, producer requests, generic dispatch arms and handler-matching
branch, and read the six input cells from the PE sections. Compare their
target bodies with RepeatButton `0x00998890` and the page subscription
`0x009974DB..0x009974F8`. These checks do not execute a held gesture.

### Float adjustment and ValueChanged

STATIC. Float Slider input table `0x010790C4`, installed at
`0x009983FB`, selects Executed handler `0x010791C8 -> 0x00996DA0`.
The handler calls the base event store at `0x00996DA9` and requires
the handled byte to be clear at `0x00996DB1`. The command initializers
`0x00F27DA0` and `0x00F27E20` pair Slider.IncreaseSmall and
Slider.DecreaseSmall with `0x01360710` and `0x013607D0`.
The matching branches add or subtract SmallChange from current effective
Value at `0x00996DCF..0x00996DDB` and `0x00996DE4..0x00996DF0`.

Both branches store the proposed float and mark Executed handled. The
admitted path divides that proposal by SmallChange, calls the x87
conversion helper `0x009D6600`, multiplies the returned integer by
SmallChange and requests typed Value through
`0x00996E55..0x00996E87 -> 0x00966C00`. The conversion helper has an
SSE truncation path and an x87 path with a residual correction. On the
stock whole-number ranges and small steps above, an exact integral
quotient within the integer range is retained. The full nonintegral and
exceptional conversion boundary is outside this join.

Float Value setter `0x00966C00` supplies descriptor `0x0135ADF4`
and callback `0x00966FF0` to `0x009B9320`. Callback slot 4 copies
the request from E+0x35C to E+0x370 at `0x0096701C..0x00967028`
and calls `0x00966CF0`. For finite comparable values, that path caps
the request at Maximum, then floors it at Minimum. The prior effective
value at E+0x36C gates the event. On a changed admitted value,
`0x00966E43..0x00966EA1` updates the snapshot and routes descriptor
`0x0135ADE8` through `0x0091F1E0` with the Slider as source and
original source. The event holds both new and old floats. The descriptor
initializer at `0x00F23F70` names it ValueChanged.

The selected Style above requests a separate command without a
declared parameter. The [inherited Lua
dispatcher](https://github.com/XIVLegacy/xivl-client-scripts/blob/c0b3540cfd57f586ce0fbbb10868bac202851f4d/docs/config-sound-widget-contract.md#inherited-sound-control-dispatch)
reads and floors the sender's effective Value before delivering it to
ConfigSoundWidget. The routed event's floats are separate from that Lua
read. Actual focused input, initial delivery and audio application remain
conditional.

## Configuration Sound opener

MEASURED. The standard `widget/ConfigWidget.form` container is 2930
bytes with SHA-256
`2029f43c19dd567ad11946553ba09520fe8f4860bfa85c57ae0f00409d972cbf`.
The basename-keyed SQEX decode is 2922 bytes with SHA-256
`6114add8a5e292997ae903575e7c73a044275826ad83cf2275b51f970381ad45`.
Its root is Window_ConfigWidget. Lines 5 and 10 select
`common/WINBasisWithTitle.tpl` and `ControlTemplate_Window_WINBasisWithTitle`.

The childless Button_Sound at line 21 declares UILuaCommands.Operate,
Content @1310 and SqwtStyle BTN_basis. It has no local CommandTarget,
CommandParameter or Template. The [ConfigWidget
script](https://github.com/XIVLegacy/xivl-client-scripts/blob/ad36e3b559f4bebf3e3d62a70f4ccc598818b5f3/docs/config-sound-widget-contract.md#configuration-menu-opener)
installs a confirm condition on that name and requests the sound child
when the matching Operate arrives. The [ordinary Button Click
path](sqwt-command-parameter-consumer.md#button-mouse-source) qualifies
the native command request. Actual pointer delivery and child lifetime
remain conditional.

## Sound Configuration Dolby toggle

MEASURED. The standard ConfigSoundWidget form at line 208 declares the
childless `ToggleButton_DOLBY`, IsChecked True, command
`UILuaCommands.ToggleButton`, SqwtStyle `TOG_config`, Width 120,
Margin 0,2,0,2 and HorizontalAlignment Left. There is no local CommandTarget.
The carrier hashes are in the [sound configuration styles](#float-slider-and-its-sound-configuration-styles)
table above.

In `default.style` lines 3448-3451, `TOG_config` redirects CheckedButton
to Button style `TOG_config_leftOn` and UncheckedButton to Button style
`TOG_config_rightOn`. Their Frame rows are at lines 1577-1600. For each
prefix, Normal uses its N skin, Disabled its D skin, and Hover, Active,
Anchored and Reserved use its H skin. Focused and Droppable use NULL.
There is no SkinMargin or SkinOffset on either Frame.

In `default.skin` lines 1042-1061 and 1584-1593, the six referenced
CellSkins use a 3-by-1 grid. Their stretch cells are 24, 2 and 24 pixels
wide, each 26 pixels high. HitMargin is 0,0,0,2.

STATIC. The native [ToggleButton own-key and render selection](action-menu-timer-icon-style.md#conditional-initial-toggle-skin)
uses UncheckedButton:Frame as group zero and CheckedButton:Frame as
group one. Its [checked-state callback](../input/game-controller-startup.md#checked-state-callback-changes-the-image-part-index)
requests the corresponding image-part index. With the current frame
resources admitted, that selects one Frame row for the owner. It joins
the named checked and unchecked art to the control without a separate
visual child. Effective layout after HitMargin, first paint and routed
Dolby command admission remain open.

## ScrollBar measure and Track request

The custom branch of ScrollBar measure `0x00989D60..0x00989EE4` and
arrange `0x00989EF0..0x0098A0AD` requires `+0x38C` bit `0` to be set.
When that bit is clear, the functions delegate to the Control pair described
in the [parts study](sqwt-tab-scroll-text-parts.md#layout-rules). STATIC.

Custom measure passes the same supplied available size to each non-null child
at `+0x384`, `+0x388` and `+0x380` through `0x0093CD90`. Absent
children contribute zero. For nonzero Orientation at `+0x37C`, ordered
child comparisons select the maximum desired width and the result height is
the sum of desired heights. Those components are read at `+0x128/+0x12C`.
This finite algebra does not define nonfinite inputs as ordinary maxima.

Custom arrange submits `(0,0,W,H)` to each non-null end button at
`+0x384` and `+0x388` through `0x0093A870`. After each request it
reads `+0x1B4` and `+0x1AC` from that child. With nonzero Orientation,
it submits `(0,a,W,H-a-b)` to the non-null Track at `+0x380`, where
`a` and `b` are the first and second `+0x1AC` post-request scalar
reads. With Orientation zero it instead submits `(c,0,W-c-d,H)`, where `c` and
`d` are the first and second `+0x1B4` post-request scalar reads. Missing
child contributions remain zero. It returns `(W,H)` unchanged.
STATIC. There is no clamp of `H-a-b` in this body.

The scalar reads are inputs to this request. Their broader semantic identity
and the end buttons' final dimensions and positions remain UNKNOWN. The
full-rectangle requests do not establish overlapping final button placement.

Track's inherited measure at `0x0092A250..0x0092A2F4` seeds its result
from virtual slot `39` at `+0x9C`, enumerates children through `+0x254`,
and measures each with the supplied available size through `0x0093CD90`.
Each result component is raised only when the child desired component at
`+0x128/+0x12C` is greater. STATIC. The seed and child desired sizes
remain inputs. Thumb inherits Control arrange and measure, with no separate
geometry override at slots `54/55`.

## Vertical Thumb value request

STATIC. Track primary cell `0x0107A650` selects `0x0099BBB0`.
The [ScrollBar Thumb move](../input/sqwt-scroll-and-drag-events.md#thumb-pointer-into-the-vertical-listbox-offset)
passes both coordinates of the current move delta to that slot.
With nonzero Track Orientation, `0x0099BBFD..0x0099BC0F` subtracts
the retained Thumb's `+0x1AC` from Track `+0x1AC` and stores the result
as a float. These fields hold
[ActualHeight](sqwt-tab-scroll-text-parts.md#plain-logwidget-caret-rectangle).
For finite inputs, a nonpositive difference returns Track Minimum directly
(`0x0099BC13..0x0099BC22 -> 0x0099BBE0`).

For positive travel `D` from that stored difference, the ordered
finite arithmetic is as follows. `M`, `m` and `v` are the current
Track Maximum, Minimum and Value, with `m <= M`.

1. Compute `(deltaY / D) * (M-m)` through the x87 instructions at
   `0x0099BC24..0x0099BC3F`. The input is the second float.
2. If IsDirectionReversed is set, negate that adjustment at
   `0x0099BC45..0x0099BC4B`.
3. Add it to `v`. Floor the proposal at `m`, then cap it at `M`,
   through `0x0099BC4F..0x0099BC9B`.

The travel, adjustment and proposed value have float stores
in this body. The algebra describes the direction and boundaries
for finite ordinary inputs. Nonfinite arithmetic and effective
pixel dimensions remain UNKNOWN.

### Direction on the standard Emote List Track

STATIC. Track construction clears mask `0x20` at `0x0099C563`.
The remaining constructor writes to that byte install descriptor
flags in masks `0x02` and `0x01`. The reflected IsDirectionReversed
getter at `0x0099BFF4 -> 0x0093E220` reads mask `0x20`.
Setter ordinal 0 at `0x0099C225..0x0099C246` selects the same field.
An admitted changed Boolean sets or clears the mask at
`0x0099C7CF..0x0099C7F1` through the string setter's
`0x00932247 -> 0x0099C780` path.

The vertical factory `0x00972500` takes the default ScrollBar
constructor. It supplies Orientation 1 at `0x0098A2D0`, and the
custom constructor path creates and attaches its own Track
(`0x0098A78F..0x0098A80D`). Track itself receives Orientation 1
at `0x0099C55A..0x0099C55E`. The checked custom construction,
part application and arrange bodies contain no reversal write.
The ScrollBar's own descriptor table at `0x012E6090` adds only
Orientation and ViewportSize to its inherited property lists.
IsDirectionReversed flags `0x24` admit the inheritable destination
flag but lack the `0x10` source propagation flag.

MEASURED. The [standard Emote List carrier pair and title template](../input/sqwt-tab-header-selection.md#standard-emotelist-headers)
contain no Track declaration or IsDirectionReversed property.
The pinned style's `LIB_basis` and `SCB_basis` parts at lines
5726-5732 and 5623-5632, and the two basis sliding Thumb styles
at lines 1253-1274, declare no override of this property.

INFERRED for the retained constructed Track under that standard
vertical selection. With the constructor direction retained, downward
motion increases the proposed offset and upward motion decreases it
within the active range. The
[viewer notification and inherited refresh](#scrollbar-inheritance-into-track)
can update Track Value before a later move. Moves before the drain
can still sample the preceding value. ActualHeight, dispatch cadence
and drawn pixels remain layout or runtime inputs.

## Arrange request boundary

The helper `0x0093A870..0x0093AAA1` substitutes a shared zero rectangle
when Visibility byte `+0x158` is zero. It checks pending layout and cached
rectangle fields. Its core path stores the supplied components into
`+0x168/+0x16C/+0x170/+0x174` when visibility is nonzero and dispatches
virtual slot `26` at `+0x68`. A cache path can skip that dispatch when
dimensions are unchanged and update position through `0x00940110`.
The helper itself has no finite or positive clamp. STATIC.

The downstream slot-26 core and `0x00940110` behavior remain UNKNOWN.
Effective constraints, margins, alignment, pixel rounding, final geometry,
current owner and lifetime, live state and rendering are not established by
these rectangle requests.

The [parts study's unresolved-part question](sqwt-tab-scroll-text-parts.md#open-questions)
also remains open. The missing VerticalBackground resolver/default-record/draw
consumer join and the eight float roles and three pointer roles in the default
records are UNKNOWN. This page establishes no fallback or no-draw result.

## Reproduction

Use an executable with the stated size and SHA-256. Read its PE32 section
headers and map each cited VA by subtracting `0x00400000` and locating the
corresponding section's raw data. Walk each vftable's preceding COL, confirm
its zero offset and type descriptor, and compare slots `54/55` with the
public RTTI and slot catalogs.

Use focused Ghidra disassembly of the complete inclusive ranges above.
For example, `ghidra disasm 0x0099BD90 -n 250 --json` includes the full
Track arrange body. Limit interpretation to that body's end at
`0x0099BFD9`. Independently compare instruction bytes and relative branch
destinations with the mapped executable. Read the five property-name strings
and follow their initializer descriptor associations into the constructor.
Preserve the x87 store and comparison order when evaluating the conditional
algebra. Final layout requires separate evidence from the downstream paths.
