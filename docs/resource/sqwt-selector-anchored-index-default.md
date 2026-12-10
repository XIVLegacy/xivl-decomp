# Selector AnchoredIndex default

## Build identity

`ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`.

## Constructor

STATIC. The `Sqwt::Controls::Primitives::Selector` constructor at `0x0096F7B0`
initializes the property storage at object `+0x498` for the `AnchoredIndex`
descriptor `0x0135B620`. The call at `0x0096F879` to `0x009BD240` receives, in
argument order, the object, the callback `0x0096F440`, 0, the descriptor
`0x0135B620` (pushed at `0x0096F866`), the value -1 (pushed at `0x0096F864`) and
0.

STATIC. `0x009BD240` stores its fifth stack argument as the first dword of the
storage it is called on. A new Selector therefore holds `AnchoredIndex` -1.

STATIC. The neighbouring call at `0x0096F85C` passes -1 in the same position for
the `MouseEnteredIndex` descriptor `0x0135B5D8` and the storage at `+0x490`.

## Limits

INFERRED. A `_getProperty` read of `AnchoredIndex` on a ListBox that no anchor
write reached returns this stored -1. The ListBox constructor path to this
constructor and the script side read conversion are not traced here.
The [pointer route](../input/sqwt-pointer-route.md#enter-and-leave) page records
the anchor writer `0x0096FAA0`.
