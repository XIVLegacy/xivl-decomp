# Sqwt font property inheritance

[Documentation index](../README.md) |
[TimerLabel](sqwt-timer-label.md) |
[FontSize bridge](sqwt-font-size-property-bridge.md) |
[FontType bridge](sqwt-font-type-property-bridge.md) |
[FontEdge bridge](sqwt-font-edge-property-bridge.md)

FontSize, FontType and FontEdge reach a child control by a copy into the
child's own property holder. The copy is pulled when the child is attached and
pushed when a parent value changes. INFERRED, within the bounds of the
[style application search](#deferred-style-application): a style name request
on a [TimerLabel](sqwt-timer-label.md) writes none of those three on the label.

## Identity and method

The input is retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. The observations use ghidra-cli
with Ghidra for cross-references and data reads, and LLVM objdump for
instructions. Decompiler renderings supplied leads. STATIC identifies
instructions and original data. INFERRED identifies a bounded interpretation.
UNKNOWN retains an unresolved edge. No client execution or visible frame was
observed.

## Descriptor flags

STATIC. The flag dword is at descriptor `+0x18`. Bit `0x10` propagates a value
to children. Bit `0x20` marks an inheritable property.

| Property | Descriptor | Flag value | Initializer locator |
|---|---|---:|---|
| FontSize | `0x013591FC` | `0x3A` | `0x00F22469` |
| FontType | `0x0135928C` | `0x3A` | `0x00F22439` |
| FontEdge | `0x0135913C` | `0x3A` | `0x00F225B9` |
| Foreground | `0x01359244` | `0x38` | `0x00F22559` |
| FontEdgeColor | `0x013590C4` | `0x38` | `0x00F22589` |
| Style | `0x01358958` | `0x3F` | `0x00F220D9` |

## Inheritable list

STATIC. Initializer `0x00F22664..0x00F2267E` builds Control info `0x013592B0`
through `0x0098B250` from 18-entry table `0x012E0E80`. Its zero-based entries 5,
6 and 13 are FontSize, FontType and FontEdge. While byte `0x012E62F0`, initially
1 in the file, is 1, `0x0098B250` queues each table. `0x0098B310`, called during
DesktopWindow construction at `0x0091B201`, copies every queued descriptor with
bit `0x20` into the vector at `0x0135F700` (`0x0098B38C..0x0098B39B`) and then
clears the byte.

## Inheritance gates

STATIC. Pull on attach. `0x009313C0` stores the parent at child `+0x240` and
calls `0x00912C10` at `0x00931489`. For each listed descriptor, that function
reads from the parent (slot `+0x0C`, target `0x0092B5D0`) with mode 1 and writes
the child with mode 1. A mode 1 get through `0x00911020` requires bit `0x10`
(`0x00911100`) and, when the object lacks the property, recurses to its parent
(`0x0091113B..0x00911159`). A mode 1 set through `0x00912850` requires bit
`0x20` (`0x0091294E`) and, when the object lacks the property, forwards to its
children (`0x00912A5B..0x00912A95`).

STATIC. Push on change. Generic notification `0x00912AC0` tests bit `0x10` in
the change record, reads the changed descriptor's value from the object and
writes that descriptor to each child with mode 1
(`0x00912B6E..0x00912BD2`). The
[trigger order finding](sqwt-window-trigger-order.md) owns the route into this
notification.

STATIC. Admission. Control holders take bit 0 from descriptor bit 5, which is
set for these three, and bit 1 from bit 7, which is clear. The FontType and
FontSize holders are built through `0x009BD240`
(`0x00938D55..0x00938D8E`). The FontEdge holder is built inline in packed byte
`+0x333` (`0x00938FAB..0x00938FFC`). It reads the descriptor flag dword at
`0x00938FCE` and `0x00938FE6`, as in the
[FontEdge bridge](sqwt-font-edge-property-bridge.md#fe-01-named-descriptor-and-conditional-callback).
A mode 1 write is accepted while bit 0 stays set. An admitted local mode 0
write clears it.

INFERRED. A control with these three holders and no local write receives the
values that its parents supply through these two operations. This reading
assumes that attachment goes through `0x009313C0`. In
`0x0090F000..0x009D0000`, a scan for direct stores to `+0x240` and address
formation of `+0x240` from a non-stack register found these sites:

| Site | Use |
|---|---|
| `0x0092F9A2` | constructor initialization |
| `0x0092FC69` | detach |
| `0x009313D9` | attach |
| `0x0092F08F`, `0x0092F0BF`, `0x0092F0EF` | `add ecx, 0x240` in wrappers `0x0092F070`, `0x0092F0A0` and `0x0092F0D0` |

STATIC. The three wrappers pass Parent descriptor `0x01358B3C` and the
`+0x240` holder address to store helpers `0x00926F10`, `0x009A5DF0` and
`0x009CA040`. They are further Parent write paths beside attach. A search of the
executable for a direct rel32 call or jump to the three wrapper entries, and for
their absolute addresses as little-endian dwords, found none. This bounds the
callers found and does not exclude computed transfers. The scan also does not
exclude computed or out-of-range writes. The caller that parents a particular
live control was not traced.

STATIC. A direct call scan finds no caller of native font wrapper
`0x00937E60` and one caller of `0x00937E90`, at `0x00688867` in another
widget. Indirect calls are outside the scan.

## Style name request

STATIC. The TimerLabel constructor requests `LAB_null` through `0x0092F4C0`.
That function writes the Style property: `0x009BA4E0` preprocesses through
`0x00916310`, stores through `0x00983FE0` and, on a change, reaches property
changed handler `0x0092DAB0`. This handler dispatches by descriptor index. Style
has index `0x16`. That case queues the element through `0x0092D9E0` on context
list `+0x2060` and passes the style name to the drawing peer. Peer slot `+0x58`
(`0x0055A1C0`) copies the name into its record. The handler case does not apply
style setters.

STATIC. The generic change notification for this write can push the changed
descriptor, Style, to children. It forwards no other descriptor.

## Deferred style application

STATIC. Frame tick `0x0093D6C0` (call `0x0093D742`) runs queue drain
`0x0092CEA0`. The loader also reaches the drain from `0x0096A8B5`. The drain
calls `0x0092A5F0` at `0x0092CF5B`. That function calls `0x00929C40`, resolves
the style through `0x00934210` and `0x00933E70` and then calls element slot
`+0xEC`. The resolver fills a local structure and is not passed the element.
TimerLabel table `0x00FCACF4` supplies `0x00938740` at that slot, which calls
base body `0x00931720`. This slot applies the resolved style to the element.

STATIC. The element writes found on this route have fixed targets:

| Body | Element write |
|---|---|
| `0x00938740` | Descriptor `0x0135907C`, Control list entry 3 with flag value 4, holder `+0x2B8`, through `0x00931B10` (`0x009388B7..0x009388D8`). Its callback `0x00937A70` takes the default branch for index 3. A binding on that descriptor can be cancelled through `0x009157C0` at `0x00938851`. |
| `0x00931720` | Size members through `0x00929C40` and `0x00929D00`. `0x0092C360` takes size maxima through `0x009297C0`. |
| `0x0092A5F0` | Two flag bits at `+0x2A0`. |

The element virtuals reached here receive no style data. Slot `+0x5C`
(`0x0093B130`) sets a flag or queues the element on a context list. Slot
`+0xC8` (`0x0092B600`) forwards to the parent's slot or returns a constant.
Slots `+0xF8` and `+0xFC` return without work.

A direct call closure from the request and application functions and the
bodies for slots `+0x5C` and `+0xC8` reaches none of setter `0x00912850`,
getter `0x00911020`, font wrappers `0x00937E60` and `0x00937E90`, notification
`0x00912AC0`, Content store `0x009367B0` or colour store `0x00939200`. No
visited Sqwt body names the FontSize, FontType or FontEdge descriptor.

INFERRED. On the followed route, the `LAB_null` request does not write
FontSize, FontType or FontEdge on the TimerLabel. This negative is bounded by
the search. The closure does not follow indirect calls or expand
targets outside `0x0090F000..0x009D0000`. Parent class overrides of slot
`+0xC8`, which receive no style data, the style object virtuals inside the
resolver, which are not given the element, and the target behind preprocess
predicate `0x00548610`, which receives only the string, were not walked.

## Limits

The [TimerLabel draw join](sqwt-timer-label.md#draw-join) follows the copied
font holders to the generated ContentLabel under the admitted presenter path.
Installed style and form contents, live font values, slot `+0xEC` overrides of
child classes, style frame colours at draw time and glyph raster results remain
outside this finding.
