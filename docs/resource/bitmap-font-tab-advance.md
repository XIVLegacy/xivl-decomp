# Bitmap font tab advance

The BitmapFont draw routine `FUN_00CAC330` moves the pen for a tab character
(code `0x09`) to the next 64-unit stop, then adds the draw-origin auxiliary
offset. This page records the stop function, the draw branch and the measure
branch. It does not establish the unit of the pen, a rendered tab, or which
text reaches a tab.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | `ghidra-cli` disassembly, memory read and decompilation as a lead |

All addresses are VA. This was static analysis without client execution.
STATIC means read directly from instructions or data at the cited address.

## TA-01: Stop function

`FUN_00CBFE70` takes one stack argument `x` and returns
`trunc((x + 64) / 64) * 64`, with the quotient rounded toward zero
(`0x00CBFE70..0x00CBFE83`: add `0x40`, `CDQ`, `AND EDX,0x3F`, add, `SAR 6`,
`SHL 6`). For `x >= 0` the result is the next multiple of 64 strictly above
`x`, so `x = 0` gives 64 and `x = 64` gives 128. STATIC.

## TA-02: Draw branch

In `FUN_00CAC330`, the unit loop compares each code against `0x1E`, `0x09`,
`0x20` and `0x1D` (`0x00CAC490`, `0x00CAC66B`, `0x00CAC680`, `0x00CAC685`). For
`0x09` the pen becomes `FUN_00CBFE70(pen)` plus the dword saved at
`[ESP+0x1C]` (`0x00CAC670..0x00CAC67E`). The tab draws no glyph. STATIC.

The saved dword is the result of owner virtual offset `0x44` called with the
caller flags and the two scale floats (the decompiled call before the loop). The pen starts as that same result
plus the caller x position. For the table at `0x0110C194` the slot is
`0x00CAC080`, which returns zero when the retail version dword is 4 or more or
flag bit 1 of the caller flags is clear, and otherwise a scaled value of the
raw R metric (`0x00CAC080..0x00CAC0E6`). STATIC for the slot, INFERRED for the
join between the slot and the saved dword.

## TA-03: Measure branch

`FUN_00CBFEA0` handles `0x09` at `0x00CC0026..0x00CC003A`: it forms the stop
function result inline from the running width in `EBX` and jumps to
`0x00CC0001`, where the running width adds that result. The measure branch
therefore adds the stop value to the width and does not replace the width with
it. The caller flags and the unit of the width are not traced here. STATIC for
the instructions, UNKNOWN for whether the sum is the intended width.

## Reproduction

| Range | Bytes | SHA-256 |
|---|---:|---|
| `[0x00CBFE70,0x00CBFE86)` stop function | 22 | `081b1e6a54a41be8d210638c9e73188487e8739467e5907588d0e68773cab980` |
| `[0x00CAC670,0x00CAC680)` draw tab branch | 16 | `e38315735923216647c235b2735f29806a2a0f65618b6f268592a0050cf3bf92` |
| `[0x00CC0026,0x00CC003C)` measure tab branch | 22 | `a656b1221409599d2e48886424ac2baafb91f541d42ddf90e50ebae9e59ea361` |
