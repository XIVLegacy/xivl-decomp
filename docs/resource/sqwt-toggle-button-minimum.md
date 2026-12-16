# Sqwt ToggleButton layout minimum

A ToggleButton reads its layout minimum through the same virtual slots as a Button, so an
unsized ToggleButton takes the skin floor that
[the Button layout minimum](sqwt-number-input-button-frames.md#layout-minimum) describes.

## Input and method

Target is FINAL FANTASY XIV 1.23b build 2012.09.19.0001, `ffxivgame.exe`,
PE32 i386, base `0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. The evidence is the primary vtable of each class, read from the
analyzed image with `ghidra memory read` and agreeing with the
`Sqwt::Controls::Primitives::ToggleButton` rows of `config/ffxivgame.vtable_slots.jsonl`.
The executable was not run.

## Shared slots

The ToggleButton primary vtable is `0x0106F2B4` and the Button primary vtable is
`0x01073CAC`. The four slots that the Button minimum walk uses hold the same function in both.
STATIC.

| Slot offset | Role in the Button walk | Function in both |
|---|---|---|
| `+0x6C` | measure | `0x0092B880` |
| `+0x9C` | minimum-size read, returns `+0x288` | `0x008E92C0` |
| `+0xC8` | layout scale | `0x0092B600` |
| `+0xEC` | part callback that installs the skin floor | `0x00938740` |

The callback at `+0xEC` stores the floor at object `+0x280` and `+0x288` through `0x00931720`,
as the Button page records. A ToggleButton with no written `Width` or `Height` therefore measures
to the largest one-cell source extent of the style part it resolves, less that skin's first
nonzero HitMargin, times the layout scale. STATIC for the shared code path.

## Open

Which of the CheckedButton and UncheckedButton parts the callback receives at the first measure
is not traced. For a style whose two parts have equal floors the answer does not change the
result. In the installed `common/default.skin` the `TOG_basis_checkBox` Checked and Unchecked
frames both leave a 16 by 16 floor by the Button rule above (a derived check, not a client run).
