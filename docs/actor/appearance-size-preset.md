# Appearance size preset

Record dword 1 of the appearance block, wire index 1 of `0x00D6` and
`0x00D7`, is not a path input. It selects one of the size values that the
model's skeleton size record (`cibb`) holds, and the client applies that value
as a uniform scale.

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. All addresses are VA. Instructions were read with
`capstone`. A caller statement rests on a scan of `.text` for relative calls
and jumps to the address, plus a search of the image for its absolute value.
Tiers follow [evidence and claims](../ai_agents/evidence-and-claims.md)
and the labels STATIC and INFERRED. No live observation was made.

## From record dword to the scale component

STATIC.

1. `0x006B7840` copies record dword 1 to helper `+0x60`
   (`0x006B789B..0x006B789E`). In a displacement search of the CharaVisual code
   at `0x006B59E0..0x006B6C60`, `0x006B7840..0x006B8B70` and
   `0x006BB080..0x006BE500`, the only read of helper `+0x60` is the one in
   step 2. Code outside these ranges was not searched.
2. In the mode 3 step of the CharaVisual stage handler, after the model and
   the actor setup `0x00664890`, `0x006BE4DB..0x006BE4E1` passes helper `+0x60`
   to `0x0065C080` on the CharaActor. This is the only direct call of
   `0x0065C080`.
3. `0x0065C080` calls `0x00853070` on the component at `actor+0x1650`, which
   stores the value at component `+0x08` and writes 0.0 to component `+0x1C`.
4. The component constructor `0x00853480` sets `+0x08` to 2
   (`0x008534BA`), and so does the component reset `0x00853150`
   (`0x00853184`). Step 2 replaces it with the record value, including 0.

Actor setup sets bit 0 of the component's first byte (`0x00664A5D` calls
`0x00853050`). The reset `0x00664460` clears it (`0x0066464B` calls
`0x00853150`).

## Per-frame application

STATIC. The CharaActor per-frame update calls `0x008531C0` (`0x00667AAF`).
It does nothing unless bit 0 above is set. When component `+0x1C` is not above
0 and `actor+0x2B10` is nonzero, it reads the preset value through
`0x0065B5C0(index)` with the index at component `+0x08` and stores the vector
`(f, f, f, 1)` at component `+0x10` (`0x008531E2..0x0085323B`). It then passes
the current vector to the actor's virtual `+0x98` when the W lane of that
vector is not below 1.0 (`0x008532DF..0x008532FA`). For the CharaActor table that slot is the scale
setter `0x00660CD0`, described in the
[mount resolver finding](goobbue-mount-resolver.md).

## Preset value

STATIC. `0x0065B5C0` returns 1.0 when `actor+0x2B10` is zero. When
`actor+0xE0` equals `0x7FFFFFFF` it uses `0x00852160`, otherwise
`0x00852150`, which calls `0x00850C70` with mode 1. Both read a signed 16-bit
value from the installed `cibb` record, divide it by the binary64 1000.0 at
`0x00F91C48` and return 1.0 when bit 7 of record byte 3 is clear or the index
is past the bound. The index compare is unsigned.

| Reader | Record byte 0 | Indices | Value offset |
|---|---:|---|---|
| `0x00850C70`, mode 1 | 1 | 0..7 | `+0x44 + 2 * index` |
| `0x00850C70`, mode 1 | 1 | 8 | `+0x32` |
| `0x00850C70`, mode 1 | 1 | 9 | `+0x40` |
| `0x00850C70`, mode 1 | other than 1 | 0..7 | `+0x04 + 2 * index` |
| `0x00852160` | not tested | 0..7 | `+0x04 + 2 * index` |

The jump tables are at `0x00850D98`, `0x00850DC0` and `0x008521F4`. The
installed record lengths and the flag that the installer sets are recorded in
`xivl-client-data:docs/skeleton-cib-and-ik-members.md` and
[Cibb pointer and record flag](cibb-pointer-and-record-flag.md).

STATIC. The class row resolver `0x0055D2B0` copies `actorclass_graphic` numeric
column 7 to record dword 1 (`0x0055D3B5..0x0055D3C0`). That column is the size
ordinal of `xivl-client-data:docs/actor-appearance-crosswalk.md`.

INFERRED. An actor's size on the wire is an index into the size table of its
own skeleton, so one index can give a different scale on different models.

## Other writers of the component

The cut clips that change an actor's size by preset index or by factor reach
the same component through other setters, as recorded in
[cut scheduler clip payloads](../resource/cut-scheduler-clip-payloads-ranks-14-22.md).
The mounted carrier scale is in the
[mount resolver finding](goobbue-mount-resolver.md).

## Open

- The preset values of the installed skeletons are not recorded here.
- What `actor+0xE0 == 0x7FFFFFFF` marks.
- The writers of component `+0x1C` above 0, which pause the preset path.
- Whether a retail server sent index values past 7. The reader accepts 8 and 9
  only through `0x00850C70` and only for a record whose byte 0 is 1.
