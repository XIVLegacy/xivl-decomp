# Receive dispatcher ranges

The dispatcher at VA `0x004DC690` reads the opcode word at `[esi+2]`. Its
three dispatch intervals are `0x0002..0x00E5`, `0x012E..0x013D`, and
`0x0143..0x01A8`. Table-default values and codes outside these intervals
branch to the common exit at `0x004DD3A9`. Instruction listings were exported
with `tools/ghidra_scripts/DumpFunctions.java` and checked against the pinned
PE. This page records the durable observations and table identities.

The low range subtracts `2`, reads a byte from the 228-byte table at RVA
`0x00DD414`, then uses that byte as an index into the 17-entry target table at
RVA `0x00DD3D0`. The high range subtracts `0x0143`, reads a byte from the
102-byte table at RVA `0x00DD5B4`, then indexes the 47-entry target table at
RVA `0x00DD4F8`. The middle range branches directly to `0x004DCFFF`. At that
shared path, the dispatcher looks up an object through `0x004D9910`, then
calls the object's virtual slot at offset `+0x24`; this does not assign
meaning to the opcode or object.

The four dispatch-table regions were byte-checked in the pinned executable:

| Table | RVA | Size | SHA-256 |
|---|---:|---:|---|
| Low opcode indexes | `0x00DD414` | 228 bytes | `b496745266c596809122131b391162f084ae764a3359f3de14c201f364406236` |
| Low target addresses | `0x00DD3D0` | 68 bytes | `979c02e9e41ba691a49e1678b18a4de26c4dca5aac009841504f8d4da6428b96` |
| High opcode indexes | `0x00DD5B4` | 102 bytes | `9f9e3652415ea5326302dab091701d930f7f7da17f782eb17cd62e12b5f0a211` |
| High target addresses | `0x00DD4F8` | 188 bytes | `ce4a7f64b168ef3966f8cfa0cfa1b7d04b4af169fdd1e7b54ab977b22d2ea930` |

| Opcode range | Table index | Target VA | Observed route |
|---|---:|---:|---|
| `0x0002` | 0 | `0x004DCC2C` | Dedicated low-table handler |
| `0x0003` | 1 | `0x004DC750` | Dedicated low-table handler |
| `0x0004` | 2 | `0x004DCD4C` | Dedicated low-table handler |
| `0x0005`, `0x000D`, `0x0010` | 3 | `0x004DCBF7` | Shared low-table handler |
| `0x0006` | 4 | `0x004DC7D6` | Dedicated low-table handler |
| `0x0007` | 5 | `0x004DC8DC` | Dedicated low-table handler |
| `0x0008` | 6 | `0x004DC7E6` | Dedicated low-table handler |
| `0x0009` | 7 | `0x004DC82D` | Dedicated low-table handler |
| `0x000A` | 8 | `0x004DC869` | Dedicated low-table handler |
| `0x000B` | 9 | `0x004DC89D` | Dedicated low-table handler |
| `0x000C` | 10 | `0x004DCC12` | Dedicated low-table handler |
| `0x000E` | 11 | `0x004DCC65` | Dedicated low-table handler |
| `0x000F`, `0x00CC..0x00D0`, `0x00D3..0x00E5` | 12 | `0x004DCFFF` | Shared object lookup and virtual slot `+0x24` |
| `0x0011` | 13 | `0x004DCC92` | Dedicated low-table handler |
| `0x0012..0x00C9`, `0x00D1..0x00D2` | 16 | `0x004DD3A9` | Common exit |
| `0x00CA` | 14 | `0x004DCCBF` | Dedicated low-table handler |
| `0x00CB` | 15 | `0x004DCCF6` | Dedicated low-table handler |
| `0x012E..0x013D` | Direct | `0x004DCFFF` | Shared object lookup and virtual slot `+0x24` |
| `0x0143` | 0 | `0x004DD021` | Dedicated high-table handler |
| `0x0144..0x0145`, `0x0157..0x016C`, `0x016F..0x0170`, `0x0175`, `0x0177`, `0x0179`, `0x017B`, `0x018E`, `0x0192`, `0x0194..0x0195`, `0x0197`, `0x0199..0x01A2`, `0x01A4..0x01A8` | 1 | `0x004DCFFF` | Shared object lookup and virtual slot `+0x24` |
| `0x0146` | 2 | `0x004DD1CA` | Dedicated high-table handler |
| `0x0147`, `0x0171..0x0174`, `0x0178`, `0x018C` | 46 | `0x004DD3A9` | Common exit |
| `0x0148..0x0156` | 3..17 | `0x004DD1DE..0x004DD2F6` | Dense one-opcode high-table handlers |
| `0x016D..0x016E` | 18..19 | `0x004DD30A..0x004DD31E` | Two dedicated high-table handlers |
| `0x0176` | 20 | `0x004DD32B` | Dedicated high-table handler |
| `0x017A` | 21 | `0x004DD147` | Dedicated high-table handler |
| `0x017C..0x018B` | 22..37 | `0x004DD044..0x004DD157` | Dense one-opcode high-table handlers |
| `0x018D` | 38 | `0x004DD167` | Dedicated high-table handler |
| `0x018F..0x0191` | 39..41 | `0x004DD33C..0x004DD35E` | Three dedicated high-table handlers |
| `0x0193` | 42 | `0x004DD36F` | Dedicated high-table handler |
| `0x0196` | 43 | `0x004DD384` | Dedicated high-table handler |
| `0x0198` | 44 | `0x004DD39E` | Dedicated high-table handler |
| `0x01A3` | 45 | `0x004DD391` | Dedicated high-table handler |

## Element-routed opcodes

These opcodes reach `0x004DCFFF`, which looks up the element by key and calls
its slot 9. The set follows from the range tests and the table cells above.

`0x000F`, `0x00CC..0x00D0`, `0x00D3..0x00E5`, `0x012E..0x013D`,
`0x0144..0x0145`, `0x0157..0x016C`, `0x016F..0x0170`, `0x0175`, `0x0177`,
`0x0179`, `0x017B`, `0x018E`, `0x0192`, `0x0194..0x0195`, `0x0197`,
`0x0199..0x01A2`, and `0x01A4..0x01A8`.

`0x0005`, `0x000D`, and `0x0010` also use slot 9, on the one object at
dispatcher `+0x4E0` instead of a looked-up element. See
[Layout element](seam-layout-staging.md#layout-element). Which of the element-routed opcodes a CharaElement admits while its rebuild
gate is closed is owned by
`xivl-client-structs:docs/client-architecture.md`, "The per-actor rebuild
transaction".

## Pre-switch at 0x004CE190

The dispatcher begins with a gate: the byte at `[edi+0x54B]` and the result
of the call to `0x00575740`. When either is set, only opcode `4` continues and
every other opcode jumps to `0x004DD3A9`. After the gate and before either
switch, the dispatcher calls `0x004CE190` at `0x004DC715`.

`0x004CE190` reads the opcode word at `[eax+2]`, adds `-0x1C3`, bounds the
result at `0x1E`, and jumps through the 31-entry dword table at `0x004CE38C`.
Out of range values go to `0x004CE388`, which is `RET 8`. The covered range is
`0x01C3..0x01E1`, and all 31 entries have a case body. Each of the 31
case bodies adds `0x10` to the record pointer to form the payload address and
calls one function:

| Opcodes | Case bodies | Callees |
|---|---|---|
| `0x01C3`, `0x01C4`, `0x01C5` | `0x004CE1BD`, `0x004CE1CC`, `0x004CE1AE` | `0x004C9B20`, `0x004C9B70`, `0x004B5EF0` |
| `0x01C6`, `0x01C7`, `0x01C8` | `0x004CE1F9`, `0x004CE1EA`, `0x004CE1DB` | `0x004C9D60`, `0x004B5F50`, `0x004C9BB0` |
| `0x01C9..0x01CE` | `0x004CE208..0x004CE253`, stride `0x0F` | `0x004CDB60`, `0x004C9FF0`, `0x004CDCF0`, `0x004CA410`, `0x004CA600`, `0x004CA7E0` |
| `0x01CF..0x01D6` | `0x004CE262..0x004CE2CB`, stride `0x0F` | `0x004C3DE0`, `0x004B6030`, `0x004CA9D0`, `0x004B60C0`, `0x004B6140`, `0x004B6160`, `0x004CAA30`, `0x004B61B0` |
| `0x01D7..0x01DD` | `0x004CE2DA..0x004CE334`, stride `0x0F` | `0x004B61F0`, `0x004B6210`, `0x004B6230`, `0x004B6250`, `0x004B6270`, `0x004B6290`, `0x004B62C0` |
| `0x01DE` | `0x004CE352` | `0x004D0DA0` |
| `0x01DF` | `0x004CE361` | `0x004C77B0` |
| `0x01E0` | `0x004CE376` | `0x004C78A0` |
| `0x01E1` | `0x004CE343` | `0x004B6320` |

Opcode `0x01C2` is below the range and has a dedicated `RET 0Ch` stub in the
Down callback dispatcher but no consumer found in either switch. See
[Client opcode handling bounds](opcode-handling-bounds.md) for the full bounds
across channels. The payload and role of each callee are not covered here.

## Target dwords

The byte index selects these exact target dwords:

| Low table index | Target VA |
|---:|---:|
| 0 | `0x004DCC2C` |
| 1 | `0x004DC750` |
| 2 | `0x004DCD4C` |
| 3 | `0x004DCBF7` |
| 4 | `0x004DC7D6` |
| 5 | `0x004DC8DC` |
| 6 | `0x004DC7E6` |
| 7 | `0x004DC82D` |
| 8 | `0x004DC869` |
| 9 | `0x004DC89D` |
| 10 | `0x004DCC12` |
| 11 | `0x004DCC65` |
| 12 | `0x004DCFFF` |
| 13 | `0x004DCC92` |
| 14 | `0x004DCCBF` |
| 15 | `0x004DCCF6` |
| 16 | `0x004DD3A9` |

| High table index | Target VA |
|---:|---:|
| 0 | `0x004DD021` |
| 1 | `0x004DCFFF` |
| 2 | `0x004DD1CA` |
| 3 | `0x004DD1DE` |
| 4 | `0x004DD1F2` |
| 5 | `0x004DD206` |
| 6 | `0x004DD21A` |
| 7 | `0x004DD22E` |
| 8 | `0x004DD242` |
| 9 | `0x004DD256` |
| 10 | `0x004DD26A` |
| 11 | `0x004DD27E` |
| 12 | `0x004DD292` |
| 13 | `0x004DD2A6` |
| 14 | `0x004DD2BA` |
| 15 | `0x004DD2CE` |
| 16 | `0x004DD2E2` |
| 17 | `0x004DD2F6` |
| 18 | `0x004DD30A` |
| 19 | `0x004DD31E` |
| 20 | `0x004DD32B` |
| 21 | `0x004DD147` |
| 22 | `0x004DD044` |
| 23 | `0x004DD067` |
| 24 | `0x004DD077` |
| 25 | `0x004DD087` |
| 26 | `0x004DD097` |
| 27 | `0x004DD0A7` |
| 28 | `0x004DD0B7` |
| 29 | `0x004DD0C7` |
| 30 | `0x004DD0D7` |
| 31 | `0x004DD0E7` |
| 32 | `0x004DD0F7` |
| 33 | `0x004DD137` |
| 34 | `0x004DD107` |
| 35 | `0x004DD117` |
| 36 | `0x004DD127` |
| 37 | `0x004DD157` |
| 38 | `0x004DD167` |
| 39 | `0x004DD33C` |
| 40 | `0x004DD34D` |
| 41 | `0x004DD35E` |
| 42 | `0x004DD36F` |
| 43 | `0x004DD384` |
| 44 | `0x004DD39E` |
| 45 | `0x004DD391` |
| 46 | `0x004DD3A9` |

The grouped ranges preserve shared table destinations; a `table index` is an
internal dispatch-table index, not a protocol identifier or handler meaning.
Opcode-to-payload schemas, owner identities, caller coverage, and runtime
behavior remain unresolved. This is a static map of the checked dispatcher,
not a complete protocol catalog.

The pinned executable has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
