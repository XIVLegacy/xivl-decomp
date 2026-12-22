# Server heading records 0x00D4 and 0x00D5

The CharaElement receiver `0x0058CCA0` handles the s2c opcodes `0xD4` and
`0xD5` with the heading routine `0x00587C10`. The routine stores a heading at
element `+0xAC` and posts record `0x30`, which reaches the turn start described
on the [turn page](chara-turn-and-field-consumers.md#turn-request). The packet
payload offsets below count from the game-message payload, the dword that the
case for `0xD3` calls payload dword 0 (`esi+0x10` in the case bytes).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Case `0xD4` (`0x0058CFBC` to `0x0058CFD1`) calls `0x00587C10` with the float at payload 0, the word at payload 6, the word at payload 4 and the post flag 1, in that stack order | STATIC | [Cases](#cases) |
| Case `0xD5` (`0x0058CFDB` to `0x0058CFF0`) calls `0x00587C10` with the float returned by `0x004DD8B0(1)`, two zero words and the post flag 1, and reads no payload byte | STATIC | [Cases](#cases) |
| `0x004DD8B0` with argument 1 returns `+0xAC` when the dword at `+0x98` is zero, and otherwise `+0xAC` plus the same routine run on the object at `+0x98`, wrapped by whole circles | STATIC | [Cases](#cases) |
| `0x00587C10` ends without a write when the angle equals the element heading as a float compare and both bytes `+0x264` and `+0x265` are zero | STATIC | [Routine](#routine) |
| Otherwise it stores the angle at `+0xAC` and then the angle wrapped by whole circles (`0x00F62FE0` is 2 pi, `0x00F62F48` is pi) | STATIC | [Routine](#routine) |
| With the flag nonzero it posts record `0x30` through `0x004D7980` with 8 bytes: the unwrapped float angle, the word of payload 4 at record +4 and the word of payload 6 at record +6 | STATIC | [Routine](#routine) |
| Which element state sets the bytes `+0x264` and `+0x265`, and what the object at `+0x98` is, were not traced | UNPROVED | [Routine](#routine) |
| No retail capture sample holds an `0xD4` or `0xD5` payload, so no payload length is observed | NOT FOUND | [Cases](#cases) |

STATIC means read from instructions in the pinned executable
(`ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`), disassembled with Capstone from the file bytes. The ghidra-cli
project leaves the case bodies unanalyzed, so its decompiler output was not used
for them. UNPROVED means no evidence addresses it. NOT FOUND means the
[captures derived samples](https://github.com/XIVLegacy/xivl-captures) hold no
row for the opcode.

## Cases

Both cases jump to `0x0058D67D` after the call. The `0xD4` bytes load
`movzx eax, word [esi+0x14]`, `fld dword [esi+0x10]` and
`movzx ecx, word [esi+0x16]`, then push 1, `eax`, `ecx` and the float. The
routine therefore takes the angle first, the word of payload 6 second, the word
of payload 4 third and the flag last.

The `0xD5` bytes push 1, 0, 0 and 1, call `0x004DD8B0` with the last 1 and push
the float it returns as the angle. With the dword at `+0x98` zero the routine
reads `+0xAC` and the float is that heading. The case then carries no data of
the packet, and the manifest row
[`fun_0058cca0_walk.json`](https://github.com/XIVLegacy/xivl-client-structs/blob/main/manifests/fun_0058cca0_walk.json)
for `0xD5` names the same shared handler.

## Routine

`0x00587C10` is a `thiscall` that returns with `ret 0x10`. It computes the
current heading as `+0xAC`, or as the wrapped sum of `+0xAC` and `0x004DD8B0(1)` run
on the object at `+0x98` when that dword is nonzero. When the angle differs, or either byte `+0x264` or
`+0x265` is set, it stores the angle at `+0xAC` and stores it again wrapped by
`angle - trunc((angle +/- pi) / 2 pi) * 2 pi`, with the sign of the pi term
following the sign of the angle. The post at `0x00587D33` is skipped when the
flag byte at stack `+0x1C` is zero. The record buffer is the float at +0, the
third argument at +4 and the second argument at +6.

The record number `0x30` is the same one that the
[turn page](chara-turn-and-field-consumers.md#turn-request) says reaches the
turn start with the mode word mapping and a zero last argument.
