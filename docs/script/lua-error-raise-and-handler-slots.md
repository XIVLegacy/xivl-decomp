# Lua error raise helpers and ErrorHandler slot survey

The script engine reports through one object, the `ErrorHandler` held at
engine `+0x1CC`. Its vtable has 68 slots, or 69 in the Client subclass. This
page surveys every slot in the three cataloged vtables, the engine routine
that dispatches each one, and the helpers that turn a text into a Lua error.

The outcome is short. Six slots carry text out of the engine, and only the
Client subclass gives them a body. The other 58 report slots are bare returns
in all three classes, so the diagnostics the engine formats for them are
built and dropped. Three helpers raise a Lua error with a stack trace
appended. One of them backs the script globals `assert` and `error`.

## Input and method

Input: retail Windows 1.23b `ffxivgame.exe`, PE32 x86, preferred image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are preferred VAs. No client code ran.

Instructions were read with `llvm-objdump` 21.0.0 (`-d`, Intel syntax) over
the original file. Vtable words, string literals and initialized data words
were read from the file bytes through the PE section table with Python.
Caller lists are byte scans of `.text` for `E8 rel32` calls to the stated
target. Where a routine has no such caller, the same scan was repeated for
`E9 rel32` jumps and for the four byte address anywhere in the file. A scan
covers direct references only. The zword decompiler gave leads for
`0x00D00D70` and `0x00D01220`, and no claim rests on its output alone. RTTI
names and slot counts come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`.

Tiers: STATIC is read from instructions or data at the cited address.
INFERRED is a join across cited facts that no single instruction states.
UNPROVED has a lead and no closing evidence.

Other pages already record parts of this subject, and this page links them
instead of repeating them:

- [Native argument failure routes](native-argument-failure-routes.md) lists
  the eleven call sites of `0x00CF38A0` and their texts.
- [Require reentry](require-reentry.md#test-before-any-load) records the
  body of `0x00CF38A0` and the throw below `0x00DCEBC0`.
- [Delegate command producer](delegate-command-producer.md#lua-error-inside-the-called-function)
  records the error record types, the three reporters reached from
  `0x00CCFFE0`, Client slots 1, 4 and 5, the `0x012D` diagnostic text and
  code `0x9C40`.
- [Rapture walk gate state](../net/rapture-walk-gate-state.md) records every
  store to handler byte `+0x08` and its readers.
- [Work ErrorMessage](../net/work-error-message.md#after-the-call) records
  the one call of `0x00CD4370`.

## Verdict

| Claim | Tier |
| --- | --- |
| The three `ErrorHandler` vtables hold the same body in slots 6 to 65. Slots 6 to 63 are 58 distinct bare returns, `0x00CD2D50` to `0x00CD30E0` in steps of `0x10`. Slots 64 and 65 are the shared `ret` at `0x006CE2E0` | STATIC |
| Slots 0 to 5 and 66 are bare `ret 4` in the `GameEngine` and `Common` vtables and have bodies only in the `Client` vtable | STATIC |
| The engine dispatches each of slots 6 to 63 from exactly one wrapper routine. Of those 58 wrappers, 30 have no direct reference in the file, 27 have `rel32` callers and one is reached by a `rel32` jump | STATIC |
| A report through any of slots 6 to 63 has no effect in this build beyond the string work in the wrapper, whichever of the three classes is installed | INFERRED |
| The `Common::ErrorHandler` vtable address is stored at three sites in the file: its constructor `0x0078F330`, `0x0078F3B5` and its deleting destructor. The constructor has one direct caller, the `Client::ErrorHandler` constructor | STATIC |
| `Common::ErrorHandler` is constructed only as the base of `Client::ErrorHandler`, and no routine installs it on its own | INFERRED |
| `0x00CF38A0` stores true in the registry under the state pointer. Among the 15 direct callers of the light userdata push `0x00DCE380`, the only one that reads the registry under that key is in `0x00CF39E0`, and that routine has no direct reference in the file | STATIC |
| The registry mark changes no behavior in this build | INFERRED |
| `0x00CD4220` has three callers, the engine closures installed as the globals `assert`, `error` and `type`. Their texts start `Assert!! `, `Error!! ` and `bad argument #1 to 'type'` | STATIC |
| `0x00CD4220`, `0x00CD4370` and the error arm of `0x00CD3540` append a newline and the `0x00CD3280` string to the text before raising. That string starts with `stack trace:` and a newline | STATIC |
| A script cannot produce an error text that starts with `[servererror]` or `[clientversionerror]` through the global `error`, because the closure prefixes `Error!! ` | INFERRED |
| The two `PrepareStackForCallBaseClassFunction_` raises sit in `0x00CCCF90`, not in `0x00CCCD80`. Line `0x167` follows a class record whose parent link `+0x0C` is zero. Line `0x17A` follows a parent lookup that did not yield a function | STATIC |
| The Lua panic function is `0x00D08960`, pushed at `0x00CD89D8` and passed to the setter `0x00CF3210` at `0x00CD89E3`. It holds the only direct call of the slot 0 reporter `0x00CD3800` | STATIC |
| The byte write at `0x00CCF1A0` has the same condition as its twin at `0x00CCEDB6..0x00CCEDE3`: after the result receiver walk, the stack index local is not above the stack height | STATIC |
| That condition means the called function left more values than the receivers consumed | INFERRED |
| Any call site that dispatches Client slot 66, the one live slot that is not an error reporter | UNPROVED |

## Handler objects and vtables

STATIC. The three vtables and the stores of their addresses:

| Class (RTTI) | Vtable | Slots | Stores of the vtable address |
| --- | --- | --- | --- |
| `Component::Lua::GameEngine::ErrorHandler` | `0x0110E564` | 68 | Constructor `0x00CD37D0` (`0x00CD37D4`), `0x00CD37F0`, deleting destructor `0x00CD6A90` (`0x00CD6A98`) |
| `Application::Lua::Script::Common::ErrorHandler` | `0x00FE0FAC` | 68 | Constructor `0x0078F330` (`0x0078F365`), `0x0078F3B5`, deleting destructor `0x007920F0` (`0x00792118`) |
| `Application::Lua::Script::Client::ErrorHandler` | `0x00FE0184` | 69 | Constructor `0x00764840` (`0x00764877`), `0x007648EA` |

`0x00CD37D0` zeroes the dword at `+0x04` and the bytes at `+0x08` and
`+0x09`. Its two direct callers are the engine constructor (`0x00CDC65B`,
recorded in [define class repeat definition](define-class-repeat-definition.md#failure-reports))
and `0x0078F358` in the `Common` constructor. `0x0078F330` has one direct
caller, `0x00764868` in the `Client` constructor. INFERRED from those
references: an object with the `Common` vtable exists only while a `Client`
object is under construction or destruction. A construction through a
computed pointer is not visible to the scan.

The setter `0x00CD8310` calls slot 67 of the old handler with argument 1
when it is not null and differs from the new one
(`0x00CD831E..0x00CD8330`), stores the new
handler at engine `+0x1CC` (`0x00CD8332`) and copies engine `+0x1C0` into
handler `+0x04` (`0x00CD8338..0x00CD8341`). The engine destructor makes the
same slot 67 call at `0x00CDC1A5..0x00CDC1AD`. The wrappers below read the
current thread as `[[handler+4]+0x34]`, for example at
`0x00CD32D6..0x00CD32D9`.

## Slot table

"Args" is the `ret` immediate of the slot body divided by 4, so it counts
stack arguments and not the receiver in `ECX`.

### Slots 0 to 5

STATIC. Each of these slots is called from one engine reporter. A reporter
takes a text, sets handler byte `+0x08`, builds the `0x00CD3280` string,
joins text, newline and that string and passes the result to the slot. The
exceptions inside `0x00CD3E70` are recorded on the delegate command page.
Slot 4 has a second caller, the report arm of `0x00CD3540`.

| Slot | `GameEngine` and `Common` body | `Client` body | Args | Reporter (slot call) | Reporter call sites |
| --- | --- | --- | --- | --- | --- |
| 0 | `0x00CD2CF0`, `ret 4` | `0x0076F210` | 1 | `0x00CD3800` (`0x00CD390F`) | `0x00D089D8` |
| 1 | `0x00CD2D00`, `ret 4` | `0x0076F270` | 1 | `0x00CD3990` (`0x00CD3AAD`) | `0x00CCEC24`, `0x00CCF51F`, `0x00CD00FF`, `0x00CD7EFF`, `0x00CDA7E6`, `0x00D0C287`, `0x00D0CBD7`, `0x00D0CD61` |
| 2 | `0x00CD2D10`, `ret 4` | `0x0076F2D0` | 1 | `0x00CD3B30` (`0x00CD3C49`) | `0x00CD7EC1`, `0x00D0CC5C` |
| 3 | `0x00CD2D20`, `ret 4` | `0x0076F300` | 1 | `0x00CD3CD0` (`0x00CD3DE9`) | `0x00D0D1B7` |
| 4 | `0x00CD2D30`, `ret 4` | `0x0076F360` | 1 | `0x00CD3E70` (`0x00CD402B`), `0x00CD3540` (`0x00CD373B`) | `0x00CCEBF9`, `0x00CCF4F4`, `0x00CD00D7`, `0x00CD7F27`, `0x00CDA7BE`, `0x00D0C2B1`, `0x00D0CD8B`, `0x00D2AC85`, `0x00D2ACFC` for `0x00CD3E70` |
| 5 | `0x00CD2D40`, `ret 4` | `0x0076F570` | 1 | `0x00CD4080` (`0x00CD4199`) | `0x00CCEC4F`, `0x00CCF54A`, `0x00CD0127`, `0x00CD7F4F`, `0x00CDA80E`, `0x00D0C2DB`, `0x00D0CDB5` |

The entry points of `0x00CD3540` are listed under
[Raise helpers](#0x00cd3540-entry-points).

STATIC. The reporter call sites group by the routine that runs a chunk or a
function and then tests the error record. The type tests are `0x00CF3D60`
(first dword equals 4), `0x00CF3D70` (3), `0x00CF3D80` (2) and `0x00CF3D90`
(5), each called before the matching reporter.

| Routine | VM entry call | Slot 1, type 4 | Slot 4, type 2 | Slot 5, type 5 | Slot 2, type 3 |
| --- | --- | --- | --- | --- | --- |
| `0x00CCEAC0` | `0x00CF4230` at `0x00CCEBCA` | `0x00CCEC24` | `0x00CCEBF9` | `0x00CCEC4F` | none |
| `0x00CCF290` | `0x00CF4230` at `0x00CCF4BF` | `0x00CCF51F` | `0x00CCF4F4` | `0x00CCF54A` | none |
| `0x00CCFFE0` | `0x00CF4010` or `0x00CF4230`, see [the call](lua-callback-dispatcher.md#the-call) | `0x00CD00FF` | `0x00CD00D7` | `0x00CD0127` | none |
| `0x00CD7DC0` | `0x00CF4680` at `0x00CD7E61`, `0x00CF4010` at `0x00CD7ED2` | `0x00CD7EFF` | `0x00CD7F27` | `0x00CD7F4F` | `0x00CD7EC1` |
| `0x00CDA690` | `0x00CF4010` at `0x00CDA792` | `0x00CDA7E6` | `0x00CDA7BE` | `0x00CDA80E` | none |
| `0x00D0C070` | `0x00CF4230` at `0x00D0C259` | `0x00D0C287` | `0x00D0C2B1` | `0x00D0C2DB` | none |
| `0x00D0CA50` | `0x00CF4680` at `0x00D0CB7D`, `0x00CF4010` at `0x00D0CD32` | `0x00D0CBD7`, `0x00D0CD61` | `0x00D0CD8B` | `0x00D0CDB5` | `0x00D0CC5C` |

The two remaining slot 4 sites, `0x00D2AC85` and `0x00D2ACFC`, pass a
catalog text with no VM entry and are recorded on the
[Work ErrorMessage](../net/work-error-message.md#slot-67-and-68-sites) page.
The slot 3 site `0x00D0D1B7` sits in the require routine `0x00D0CFB0` and
passes a text that ends with the literal ` not found` (`0x0110F184`, pushed
at `0x00D0D179`). The slot 0 site is the panic function described
[below](#unprotected-raise-and-the-panic-function). INFERRED: slot 2 is the
load failure report, because both of its sites follow the chunk loader
`0x00CF4680` and neither follows a run.

STATIC. The six `Client` bodies queue one state value through `0x00C9B410`
on handler `+0x10` and call `0x0076F120`. Slots 0, 1 and 3 first call the
diagnostic sender `0x0076E270` (`0x0076F239`, `0x0076F299`, `0x0076F329`).
Slots 2 and 5 do not.

| Slot | Body | State queued | Calls `0x0076E270` |
| --- | --- | --- | --- |
| 0 | `0x0076F210` | 0 (`0x0076F246`) | Yes |
| 1 | `0x0076F270` | 1 (`0x0076F2A6`) | Yes |
| 2 | `0x0076F2D0` | 2 (`0x0076F2DC`) | No |
| 3 | `0x0076F300` | 3 (`0x0076F336`) | Yes |
| 4 | `0x0076F360` | 4, 6 or 7 by text prefix, as the delegate command page records | Only for state 4 |
| 5 | `0x0076F570` | 5 (`0x0076F57C`) | No |

What `0x0076F120` and `0x0076E270` do is recorded on the delegate command
page.

### Slots 6 to 63

STATIC. The body at each slot is the same address in all three vtables. Each
is a single `ret` with the listed immediate. For each slot the range
`0x00CD44C0..0x00CD69F2` holds one wrapper that loads the slot through the
receiver vtable and calls it through a register. A wrapper builds a script
position string through `0x00CD3410` from handler `+0x04` before the call.
In 27 of them a second string is built first through `0x00CD3510`, which
copies its string argument or, when that is empty, the string at `+0x70` of
the current thread (`0x00CD3517..0x00CD3536`). "Wrapper args" is the
wrapper's own `ret` immediate divided by 4.

| Slot | Offset | Body | Return | Args | Wrapper (slot call) | Wrapper args | Direct calls to the wrapper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6 | `+0x18` | `0x00CD2D50` | `ret 0x10` | 4 | `0x00CD44C0` (`0x00CD4542`) | 3 | none |
| 7 | `+0x1C` | `0x00CD2D60` | `ret 0x10` | 4 | `0x00CD4590` (`0x00CD460D`) | 3 | none |
| 8 | `+0x20` | `0x00CD2D70` | `ret 0x10` | 4 | `0x00CD4650` (`0x00CD46CD`) | 3 | none |
| 9 | `+0x24` | `0x00CD2D80` | `ret 0x10` | 4 | `0x00CD4710` (`0x00CD4792`) | 3 | none |
| 10 | `+0x28` | `0x00CD2D90` | `ret 0x10` | 4 | `0x00CD47E0` (`0x00CD4862`) | 3 | `0x00CF9715`, `0x00CFABC7` |
| 11 | `+0x2C` | `0x00CD2DA0` | `ret 0xC` | 3 | `0x00CD48B0` (`0x00CD492A`) | 2 | none |
| 12 | `+0x30` | `0x00CD2DB0` | `ret 0xC` | 3 | `0x00CD4970` (`0x00CD49EA`) | 2 | `0x00CCEDDE`, `0x00CCF19B`, `0x00CCF418`, `0x00CCF692` |
| 13 | `+0x34` | `0x00CD2DC0` | `ret 0xC` | 3 | `0x00CD4A30` (`0x00CD4AAA`) | 2 | none |
| 14 | `+0x38` | `0x00CD2DD0` | `ret 0x14` | 5 | `0x00CD4AF0` (`0x00CD4B7A`) | 4 | none |
| 15 | `+0x3C` | `0x00CD2DE0` | `ret 0x10` | 4 | `0x00CD4BC0` (`0x00CD4C42`) | 3 | none |
| 16 | `+0x40` | `0x00CD2DF0` | `ret 0x10` | 4 | `0x00CD4C90` (`0x00CD4D12`) | 3 | none |
| 17 | `+0x44` | `0x00CD2E00` | `ret 0x8` | 2 | `0x00CD4D60` (`0x00CD4DD2`) | 1 | none |
| 18 | `+0x48` | `0x00CD2E10` | `ret 0x8` | 2 | `0x00CD4E20` (`0x00CD4E92`) | 1 | none |
| 19 | `+0x4C` | `0x00CD2E20` | `ret 0x8` | 2 | `0x00CD4EE0` (`0x00CD4F52`) | 1 | none |
| 20 | `+0x50` | `0x00CD2E30` | `ret 0x8` | 2 | `0x00CD4FA0` (`0x00CD5012`) | 1 | `0x00D04C8C`, `0x00D04E1B` |
| 21 | `+0x54` | `0x00CD2E40` | `ret 0x8` | 2 | `0x00CD5060` (`0x00CD50D2`) | 1 | `0x00D04CF4`, `0x00D04E70` |
| 22 | `+0x58` | `0x00CD2E50` | `ret 0x8` | 2 | `0x00CD5120` (`0x00CD516C`) | 1 | `0x00CD9231` |
| 23 | `+0x5C` | `0x00CD2E60` | `ret 0x8` | 2 | `0x00CD51A0` (`0x00CD51EC`) | 1 | `0x00CD93CA`, `0x00CD9A3D`, `0x00CDCC1A`, `0x00CDDFB9` |
| 24 | `+0x60` | `0x00CD2E70` | `ret 0x8` | 2 | `0x00CD5220` (`0x00CD526C`) | 1 | `0x00CD93FD`, `0x00CD9A56`, `0x00CDCC33`, `0x00CDDFFF` |
| 25 | `+0x64` | `0x00CD2E80` | `ret 0x8` | 2 | `0x00CD52A0` (`0x00CD52EC`) | 1 | `0x00CD9248` |
| 26 | `+0x68` | `0x00CD2E90` | `ret 0x8` | 2 | `0x00CD5320` (`0x00CD536C`) | 1 | `0x00CD8958` |
| 27 | `+0x6C` | `0x00CD2EA0` | `ret 0xC` | 3 | `0x00CD53A0` (`0x00CD53F1`) | 2 | `0x00CD9832`, `0x00CD9A8D`, `0x00CDCEE6` |
| 28 | `+0x70` | `0x00CD2EB0` | `ret 0xC` | 3 | `0x00CD5420` (`0x00CD5471`) | 2 | `0x00CF1500` |
| 29 | `+0x74` | `0x00CD2EC0` | `ret 0x8` | 2 | `0x00CD54A0` (`0x00CD54EC`) | 1 | `0x00CD9AD1`, `0x00CDCDF3` |
| 30 | `+0x78` | `0x00CD2ED0` | `ret 0x8` | 2 | `0x00CD5520` (`0x00CD556C`) | 1 | `0x00CDCC60` |
| 31 | `+0x7C` | `0x00CD2EE0` | `ret 0x8` | 2 | `0x00CD55A0` (`0x00CD55EC`) | 1 | `0x00CDCDA1` |
| 32 | `+0x80` | `0x00CD2EF0` | `ret 0x8` | 2 | `0x00CD5620` (`0x00CD566F`) | 1 | `0x00CD92A4`, `0x00CD9AE2`, `0x00CD9F81`, `0x00CDA0F1`, `0x00CDA231`, `0x00CDCE08`, `0x00CDE0E1` |
| 33 | `+0x84` | `0x00CD2F00` | `ret 0x8` | 2 | `0x00CD56A0` (`0x00CD5715`) | 1 | none |
| 34 | `+0x88` | `0x00CD2F10` | `ret 0xC` | 3 | `0x00CD5760` (`0x00CD57B4`) | 2 | none |
| 35 | `+0x8C` | `0x00CD2F20` | `ret 0x8` | 2 | `0x00CD57E0` (`0x00CD5855`) | 1 | none |
| 36 | `+0x90` | `0x00CD2F30` | `ret 0x8` | 2 | `0x00CD58A0` (`0x00CD5915`) | 1 | none |
| 37 | `+0x94` | `0x00CD2F40` | `ret 0x8` | 2 | `0x00CD5960` (`0x00CD59D5`) | 1 | `0x00CCCF03` |
| 38 | `+0x98` | `0x00CD2F50` | `ret 0x8` | 2 | `0x00CD5A20` (`0x00CD5A6F`) | 1 | `0x00D08824` |
| 39 | `+0x9C` | `0x00CD2F60` | `ret 0x8` | 2 | `0x00CD5AA0` (`0x00CD5B15`) | 1 | `0x00CCEF97` |
| 40 | `+0xA0` | `0x00CD2F70` | `ret 0xC` | 3 | `0x00CD5B60` (`0x00CD5BB4`) | 2 | `0x00CD6C28` |
| 41 | `+0xA4` | `0x00CD2F80` | `ret 0xC` | 3 | `0x00CD5BE0` (`0x00CD5C5D`) | 2 | none |
| 42 | `+0xA8` | `0x00CD2F90` | `ret 0x8` | 2 | `0x00CD5CA0` (`0x00CD5CEF`) | 1 | `0x00CDCC93` |
| 43 | `+0xAC` | `0x00CD2FA0` | `ret 0x8` | 2 | `0x00CD5D20` (`0x00CD5D6F`) | 1 | `0x00CDB0B2` |
| 44 | `+0xB0` | `0x00CD2FB0` | `ret 0x4` | 1 | `0x00CD5DA0` (`0x00CD5DEA`) | 0 | `0x00D2C9DE` |
| 45 | `+0xB4` | `0x00CD2FC0` | `ret 0x8` | 2 | `0x00CD5E10` (`0x00CD5E5F`) | 1 | `0x00CDCCBF` |
| 46 | `+0xB8` | `0x00CD2FD0` | `ret 0x8` | 2 | `0x00CD5E90` (`0x00CD5EDF`) | 1 | none |
| 47 | `+0xBC` | `0x00CD2FE0` | `ret 0x8` | 2 | `0x00CD5F10` (`0x00CD5F5F`) | 1 | `0x00D2C9D1` |
| 48 | `+0xC0` | `0x00CD2FF0` | `ret 0x8` | 2 | `0x00CD5F90` (`0x00CD5FDF`) | 1 | `0x00D2C93F` |
| 49 | `+0xC4` | `0x00CD3000` | `ret 0xC` | 3 | `0x00CD6010` (`0x00CD6064`) | 2 | none |
| 50 | `+0xC8` | `0x00CD3010` | `ret 0x10` | 4 | `0x00CD6090` (`0x00CD6115`) | 3 | none |
| 51 | `+0xCC` | `0x00CD3020` | `ret 0x8` | 2 | `0x00CD6160` (`0x00CD61AF`) | 1 | none |
| 52 | `+0xD0` | `0x00CD3030` | `ret 0x10` | 4 | `0x00CD61E0` (`0x00CD6265`) | 3 | none |
| 53 | `+0xD4` | `0x00CD3040` | `ret 0x8` | 2 | `0x00CD62B0` (`0x00CD62FF`) | 1 | `0x00D0891B` |
| 54 | `+0xD8` | `0x00CD3050` | `ret 0x8` | 2 | `0x00CD6330` (`0x00CD63A5`) | 1 | `0x00CCCF62`, `0x00CCCFF4`, `0x00D0869A` |
| 55 | `+0xDC` | `0x00CD3060` | `ret 0x4` | 1 | `0x00CD63F0` (`0x00CD643A`) | 0 | none. One `rel32` jump, `0x00CD284A` |
| 56 | `+0xE0` | `0x00CD3070` | `ret 0x8` | 2 | `0x00CD6460` (`0x00CD6553`) | 1 | none |
| 57 | `+0xE4` | `0x00CD3080` | `ret 0x8` | 2 | `0x00CD65A0` (`0x00CD6693`) | 1 | none |
| 58 | `+0xE8` | `0x00CD3090` | `ret 0x14` | 5 | `0x00CD66E0` (`0x00CD673E`) | 4 | none |
| 59 | `+0xEC` | `0x00CD30A0` | `ret 0x14` | 5 | `0x00CD6770` (`0x00CD67CE`) | 4 | none |
| 60 | `+0xF0` | `0x00CD30B0` | `ret 0x8` | 2 | `0x00CD6800` (`0x00CD684F`) | 1 | none |
| 61 | `+0xF4` | `0x00CD30C0` | `ret 0x8` | 2 | `0x00CD6880` (`0x00CD68CF`) | 1 | none |
| 62 | `+0xF8` | `0x00CD30D0` | `ret 0x8` | 2 | `0x00CD6900` (`0x00CD694F`) | 1 | none |
| 63 | `+0xFC` | `0x00CD30E0` | `ret 0x8` | 2 | `0x00CD6980` (`0x00CD69CF`) | 1 | none |

For the 30 wrappers marked "none" the scan also found no `rel32` jump and no
four byte address in a section that holds pointers. The bytes of
`0x00CD6800` occur three times in `.text`, at `0x00482844`, `0x00562CE7` and
`0x00562E47`, and each is the tail of one instruction and the head of the
next (`push 0xCD` at `0x00562CE8` and `0x00562E48`).

INFERRED. In this build a report through slots 6 to 63 changes no state that
a later instruction reads, whichever handler class is installed. What the
caller does after the wrapper returns is the caller's own code. Two existing
readings are affected, as [Conflicts](#conflicts-with-other-pages) records.

Call sites that other pages already place:

| Slot | Site | Recorded in |
| --- | --- | --- |
| 10 | `0x00CF9715`, `0x00CFABC7` | [Stack operator table](stack-operator-table.md) |
| 12 | `0x00CCEDDE` | [Results](lua-callback-dispatcher.md#results) |
| 12 | `0x00CCF19B` | [Leftover value report](#leftover-value-report), below |
| 22, 25, 26, 32 | The four wrappers, without a list of their call sites | [Failure reports](define-class-repeat-definition.md#failure-reports) |
| 37, 54 | `0x00CCCF03`, `0x00CCCF62` | [Missing callback](lua-callback-dispatcher.md#missing-callback) |
| 38 | `0x00D08824` | [Widget work members](widget-work-members.md) |
| 40 | `0x00CD6C28` | [0x0138, 0x018E and 0x0192 element consumers](../net/s2c-0138-018e-0192-element-consumers.md) |
| 43 | `0x00CDB0B2` | [Item transaction internals](../net/item-transaction-internals.md) |
| 55 | `0x00CD284A` | [Restrict yield function](restrict-yield-function.md) |

The other sites in the table were not traced on this page.

### Slots 64 to 68

STATIC.

| Slot | Offset | `GameEngine` | `Common` | `Client` | Dispatch found |
| --- | --- | --- | --- | --- | --- |
| 64 | `+0x100` | `0x006CE2E0`, `ret` | same | same | Thunk `0x00CD31B0` (`jmp` through the slot). No direct reference to the thunk |
| 65 | `+0x104` | `0x006CE2E0`, `ret` | same | same | Thunk `0x00CD31C0`. No direct reference to the thunk |
| 66 | `+0x108` | `0x00CD30F0`, `ret 4` | same | `0x00763090`, `ret 4` | None found |
| 67 | `+0x10C` | `0x00CD6A90` | `0x007920F0` | `0x0077D520` | `0x00CD8330`, `0x00CDC1AD`, both with argument 1 |
| 68 | `+0x110` | not present | not present | `0x00759100` | None found |

`0x006CE2E0` is a shared one byte routine with 373 direct callers elsewhere
in the image, so it is not specific to this class.

Slot 67 is the deleting destructor in each class: the body tests bit 0 of
its argument and calls `0x009D1B17` on the object when it is set
(`0x00CD6A90..0x00CD6AA1`).

Client slot 66, `0x00763090`, takes one string. It makes three calls to
`0x0075BC90` on an object read through handler `+0x0C`: with the UTF-16
literal at `0x00FD8800`, with its argument, and with the UTF-16 literal at
`0x00FD8870` (`0x007630EC`, `0x00763109`, `0x0076312B`). Both literals read
`***** `, three arrow characters, `warning warning warning`, three arrow
characters and ` *****`. The arrows are U+2193 in the first and U+2191 in
the second. `0x0075BC90` builds the literal `<debug>` (`0x00FDF6B4`) and
calls `0x004D6D90` with the value `0x1F` (`0x0075BCBC..0x0075BCE2`). That
sink is outside this page. INFERRED: slot 66 is a warning report that
raises no error and does not touch handler byte `+0x08`.

Client slot 68, `0x00759100`, adds `0x0C` to `ECX` and jumps to
`0x00CC7EA0`, which is one of the entries to `0x00CD3540` listed below.

## Raise helpers

### 0x00CF38A0 and the registry mark

The body and the eleven call sites are recorded on the pages linked above.
This section adds the reader.

STATIC. `0x00CF38A0` pushes the state pointer as a light userdata
(`0x00DCE380` at `0x00CF38A7`), pushes true (`0x00DCE360` at `0x00CF38B1`)
and stores the pair in the registry (`0x00DCE680` with index `0xFFFFD8F0` at
`0x00CF38BE`) before `0x00DCEBC0`.

STATIC. `0x00DCE380` has 15 direct callers in `.text`. Eight are in the
engine wrapper range and seven are above `0x00DD6B00`. Of the eight:

- `0x00CF38A7` is the store above.
- `0x00CF3A00` pushes the state pointer and reads the registry with
  `0x00DCE460` at `0x00CF3A0D`. It is inside `0x00CF39E0`.
- `0x00CF3CAC`, `0x00CF3CED`, `0x00CF3EED` and `0x00CF3F3D` push the dword at
  `0x0130D4E0`, the engine key, and not the state pointer.
- `0x00CF3CB9` pushes a caller argument as the value stored under the engine
  key.
- `0x00CF32C8` is a plain wrapper that pushes its argument.

The seven callers above `0x00DD6B00` push the address `0x0113193E` or
`0x01132A30` as a key (`0x00DD6BB5`, `0x00DD6CC0`, `0x00DD6CF8`,
`0x00DDCA07`), or push a register or stack value and then index the table
fetched under `0x0113193E` with the stack relative index -2 or -3 and not
the registry index (`0x00DD6BCD..0x00DD6BD5`, `0x00DD6DBC..0x00DD6DCB`,
`0x00DD6E6B..0x00DD6E73`). The value pushed at `0x00DD6BCD` is the
routine's own state argument, so that site reads the `0x0113193E` table
under a state pointer and not the registry.

So among the callers of `0x00DCE380`, `0x00CF39E0` is the only routine that
reads the registry under the state pointer. It calls `0x00DCEAB0` on the
state (`0x00CF39E6`) and returns 1 at once when the result is neither 0 nor 1. Otherwise it reads the registry
entry, returns 1 when the entry is a boolean that tests true
(`0x00CF3A19..0x00CF3A36`) and 0 when it is not, and pops the entry. The
scan finds no `rel32` call or jump to `0x00CF39E0` and no copy of its
address in the file.

INFERRED. `0x00CF39E0` is an "in error" test that the build no longer
calls, and the mark is written on every raise and read by nothing. No
routine was found that clears the entry either. The neighbour `0x00CF39C0`,
which tests `0x00DCEAB0` against 1, is the test the engine uses, with seven
direct callers.

### 0x00CD4220: assert, error and type

STATIC. `0x00CD4220` runs on the handler. It copies the state handle of the
current thread into a local through `0x00CD3100` (`0x00CD4255`), and that
local is the receiver of the two calls named last here. It joins the caller's
text, the newline literal `0x0110E540` and the `0x00CD3280` string
(`0x00CD428F..0x00CD42C7`), pushes the result through `0x00CF3340`
(`0x00CD42DC`) and calls `0x00CF38A0` (`0x00CD432F`). It does not store to
handler byte `+0x08`.

STATIC. Its three direct callers are C closures that the engine initializer
`0x00CD8990` installs as globals. Each install pushes a name, builds the
closure through `0x00CF32E0` and stores it through `0x00CF3A70`, which calls
`0x00DCE680` with the globals index `0xFFFFD8EE`.

| Global | Name literal | Closure | Install | `0x00CD4220` site |
| --- | --- | --- | --- | --- |
| `assert` | `0x0110E840` | `0x00D08ED0` | `0x00CD8F67..0x00CD8F82` | `0x00D09069` |
| `error` | `0x0110E848` | `0x00D090C0` | `0x00CD8F87..0x00CD8FA2` | `0x00D091E7` |
| `type` | `0x0110E850` | `0x00D09240` | `0x00CD8FA7..0x00CD8FC2` | `0x00D092BC` |

`xivl-client-structs:docs/lua-class-system.md`, section Lua stdlib overrides
relevant to the class system, records that these three globals and `pcall`
are engine overrides. `xivl-client-structs:docs/lua-base-library-arity.md`
records the `type` closure, including its `0x00CD4220` call with no
arguments. The text there is `bad argument #1 to 'type'` (`0x0110F0DC`,
pushed at `0x00D0929E`).

STATIC. `assert`, `0x00D08ED0`:

- With no arguments it returns 0 results and raises nothing
  (`0x00D08F2E..0x00D08F3B`, exit at `0x00D09096`).
- It passes when argument 1 is not nil (`0x00CF3760` at `0x00D08F43`) and is
  either not a boolean (`0x00CF3700` at `0x00D08F52`) or a boolean that
  tests true (`0x00CF35E0` at `0x00D08F61`). It then pushes a copy of every
  argument and returns that count (`0x00D08F6A..0x00D08F9A`).
- Otherwise the message is argument 2 when `0x00CF3720` accepts it
  (`0x00D08FAA`, a call to `0x00DCDD90`), and the empty string object at
  `0x01266B10` when it does not (`0x00D08FEE`). The text is the literal
  `Assert!! ` (`0x0110F0C4`, `0x00D08FFA`) followed by the message. The
  receiver of `0x00CD4220` is the dword at `+0x1CC` of the object
  `0x00CF3CE0` returns (`0x00D09054..0x00D09069`).

STATIC. `error`, `0x00D090C0`:

- The message is argument 1 when at least one argument is present and
  `0x00CF3720` accepts it (`0x00D09120..0x00D0913F`). Otherwise it is the
  empty string object (`0x00D0916C`).
- The text is the literal `Error!! ` (`0x0110F0D0`, `0x00D09178`) followed
  by the message, passed to `0x00CD4220` at `0x00D091E7`.
- No instruction of the closure reads a second argument.

INFERRED from those listings:

- A raised script error text has the form `Error!! <message>`, a newline,
  `stack trace:` and the trace lines. An assertion failure has the same form
  with `Assert!! `.
- An error value that is not a string or a number is replaced by the empty
  message. A script cannot pass a table as an error value through `error`.
- The level argument of the stock `error` has no effect.
- `assert()` with no arguments is silent, where the stock function raises.
- A text raised through the global `error` cannot begin with `[servererror]`
  or `[clientversionerror]`. The Client slot 4 prefix tests recorded on the
  delegate command page therefore match only texts that native code passes,
  such as the two entries below.

### 0x00CD4370

STATIC. `0x00CD4370` has the same shape as `0x00CD4220` with `0x00CD3100`
at `0x00CD43A5`, newline literal `0x0110E544` (`0x00CD43B4`), `0x00CD3280`
at `0x00CD43DF`, `0x00CF3340` at `0x00CD442C` and `0x00CF38A0` at
`0x00CD447F`. It has no store to handler byte `+0x08`. Its one caller,
`0x00D1D36D`, and the catalog text it passes are recorded on the
[Work ErrorMessage](../net/work-error-message.md#slot-29-site) page.

### 0x00CD3540 entry points

The two arms of `0x00CD3540` and their guards are recorded in
[Utf8String report arm](native-argument-failure-routes.md#utf8string-report-arm)
and in
[TimeSpan return selection](../resource/sqwt-timer-icon-recast-inputs.md#timespan-return-selection).
The error arm raises through `0x00CF38A0`. The report arm calls slot 4
(`0x00CD373B`).

STATIC. Entries to `0x00CD3540`:

| Entry | From | Text |
| --- | --- | --- |
| Call `0x00CFB0A0` | `Utf8String` reader `0x00CFAFA0` | `<type name> is not string`, recorded on the argument page |
| Call `0x00CF975C` | `0x00CF9630` | Recorded in [stack operator table](stack-operator-table.md) |
| Call `0x00CCF448` | `0x00CCF290` | `Component::Lua::GameEngine::LuaThreadImpl::Resume` (`0x0110E4CC`, pushed at `0x00CCF424`), after the slot 12 report at `0x00CCF418` |
| Call `0x00CD6A51` | `0x00CD6A00` | A position string from `0x00CD3410`. `0x00CD6A00` has no direct reference in the file |
| Jump `0x00CC7EA8` | `0x00CC7EA0` | The caller's string. `0x00CC7EA0` loads `[[ECX]+0x1CC]` and jumps |

`0x00CC7EA0` has two direct callers, plus the Client slot 68 thunk:

| Site | Literal | Recorded in |
| --- | --- | --- |
| `0x008A022B` | `[servererror]` (`0x01057280`) | [UserData receiver](../event/user-data-receiver.md#first-tag-and-materialized-arguments) |
| `0x00774C7C` | `[clientversionerror]` (`0x00FDF510`), pushed when the guard `0x0078FA80` returns false (`0x00774C47..0x00774C57`) | The guard is described in [tagged parameter stream](../net/tagged-parameter-stream.md) |

### 0x00CCCF90, lines 0x167 and 0x17A

STATIC. The calls to `0x00CF38A0` at `0x00CCD08B` and `0x00CCD13C` are not
inside `0x00CCCD80`. That routine ends with `ret 8` at `0x00CCCF8D`, and a
new frame setup starts at `0x00CCCF90`. `0x00CCCF90` has one direct caller,
`0x00CCF97D` in `0x00CCF950`, which `0x00CD25F0` calls (`0x00CD260E`).
`xivl-client-structs:docs/door-initialization-native-contract.md`, section
on superclass dispatch, records the chain from the `_callSuperClassFunction`
callback down to `0x00CCCF90` and the class selection through `0x00CFFC50`.

STATIC. Steps of `0x00CCCF90` on thread T with entry E and a name:

1. When `0x00CE1BB0` returns true for E, it calls the slot 54 wrapper
   `0x00CD6330` with the name and returns 0 (`0x00CCCFE1..0x00CCCFFB`).
2. It replaces E by the record that `0x00CD8870` returns for the class
   reference from `0x00CFFC50`, when that reference is not empty
   (`0x00CCD01F..0x00CCD04A`).
3. It loads the dword at record `+0x0C` (`0x00CCD04C`). When that is zero it
   drops two stack values, formats `%s,%i` (`0x0110E3E4`) with the name
   literal at `0x0110E390` and `0x167`, pushes the text and calls
   `0x00CF38A0` (`0x00CCD053..0x00CCD08B`).
4. Otherwise it pushes the table of the record at `+0x0C` through
   `0x00CD7A50`, looks the name up through `0x00CD7B00`
   (`0x00CCD0AB..0x00CCD0D8`) and tests the result with `0x00CF37C0`, which
   compares the Lua type with 6 (`0x00CCD0F5`).
5. When the result is not a function it drops four stack values, formats
   the same pattern (`0x0110E444`) with the name literal at `0x0110E3F0` and
   `0x17A`, and calls `0x00CF38A0` (`0x00CCD100..0x00CCD13C`).
6. Otherwise it returns 1 (`0x00CCD155..0x00CCD175`), and `0x00CCF950` calls
   `0x00CCECB0` (`0x00CCF98E`).

Record `+0x0C` is the parent link, as
[define class repeat definition](define-class-repeat-definition.md) records.
The two texts are
`Component::Lua::GameEngine::LuaThreadImpl::PrepareStackForCallBaseClassFunction_,359`
and the same name with `378`.

INFERRED. Line 359 is a super call from a class with no parent. Line 378 is
a super call for a method that no ancestor defines. Neither text carries
the method name or the class. `0x00CCF950` runs none of this while handler
byte `+0x08` is set (`0x00CCF95C..0x00CCF960`).

## What happens to the error text

### The appended stack trace

STATIC. `0x00CD3280` has nine direct callers: the six reporters, and
`0x00CD3540`, `0x00CD4220` and `0x00CD4370` (`0x00CD358C`, `0x00CD384F`,
`0x00CD39EA`, `0x00CD3B86`, `0x00CD3D26`, `0x00CD3F46`, `0x00CD40D6`,
`0x00CD428F`, `0x00CD43DF`). It builds its result in this order:

1. A copy of the string that the dword at `0x0130CEFC` points to
   (`0x00CD32C8..0x00CD32EB`). In the file that dword holds `0x0110E510`,
   the literal `stack trace:` followed by a newline.
2. The string `0x00D00D70` builds from the container at thread `+0xD4`
   (`0x00CD3311..0x00CD3332`).
3. The string `0x00D01220` builds from the same container, through
   `0x00CD31E0` (`0x00CD3363`, `0x00CD3391`).
4. A copy of the string at thread `+0x1C` (`0x00CD2CB0`), appended only
   when `0x00445DB0` reports that it differs from piece 3
   (`0x00CD33A2..0x00CD33B2`).

The thread is `[[handler+4]+0x34]` (`0x00CD32D6..0x00CD32D9`). Each piece
is added through `0x004488F0`, a jump to `0x00447C80`, which grows the
receiver by the argument length and copies the argument at the old end
(`0x00447C8F..0x00447CAA`). The container at `+0xD4` holds the `0x3C` byte
call records that the pages linked above describe. `0x00D00D70` pushes the
literals newline (`0x0110EF84`, at `0x00D00EAD`), `:` (`0x0110EF88`) and two
spaces (`0x0110EF8C`). `0x00D01220` pushes `program => ` (`0x0110EF90`, at
`0x00D013B5`), ` => ` (`0x0110EF9C`), `:` (`0x0110EFA4`) and `:??? => `
(`0x0110EFA8`, at `0x00D015D6`).

INFERRED. The appended string is a trace of the engine call records, with a
class and method per record. The line format was not derived here.

STATIC. The slot 4 reporter `0x00CD3E70` searches its text for the same
header string (`0x00CD3ECA..0x00CD3EFE`, find through `0x00446F70`) and
appends a newline and the `0x00CD3280` string only when the header is
absent (`0x00CD3F1D..0x00CD3F79`).

INFERRED. A text raised through `0x00CD3540`, `0x00CD4220` or `0x00CD4370`
already carries the trace taken at the raise, so the reporter adds none.
The seven `%s,%i` raises and the `invalid argument` raise carry no trace,
so the reporter appends one taken after the VM entry returned.

### Protected raise

The route from `0x00DCEBC0` through the VM entry wrappers `0x00CF4010` and
`0x00CF4230` to an error record of type 2, and from there to the slot 4
reporter and the Client handler, is recorded on the delegate command page.
The table under [Slots 0 to 5](#slots-0-to-5) lists every routine that has
the reporter triple. This page found no other consumer of the raised text.

### Unprotected raise and the panic function

STATIC. The engine initializer passes `0x00D08960` to `0x00CF3210`
(`0x00CD89D8..0x00CD89E3`), which calls `0x00DCDA90`. That routine stores
its argument at `+0x58` of the object at state `+0x10` and returns the old
value (`0x00DCDA90..0x00DCDAA1`). `0x00DCF9C0` calls the function held at
that same `+0x58`, when it is not null, on the path taken when state
`+0x70` is zero (`0x00DCF9ED..0x00DCFA06`) and then calls `0x009D910E` with
1.

STATIC. `0x00D08960` reads the string at stack index -1 through
`0x00CF3600` (`0x00D089A3..0x00D089B0`), calls the slot 0 reporter
`0x00CD3800` on engine `+0x1CC` with it (`0x00D089C8..0x00D089D8`) and
returns -1. `0x00CD3800` sets handler byte `+0x08` (`0x00CD384B`), builds
the trace, joins text, the newline literal `0x0110E528` and the trace, and
calls slot 0 (`0x00CD390F`).

INFERRED. With the Client handler installed, an error raised outside any
protected call sends the diagnostic text, queues state 0 and requests code
`0x9C40` through `0x0076F120`, and the process exit call follows when the
panic function returns. Whether any native runs with state `+0x70` zero is
open on the argument page and stays open here.

### Script pcall

STATIC. The global `pcall` is the closure `0x00D093B0` (installed at
`0x00CD8FF6..0x00CD9005`). It sets byte `+0x38` of the last call record of
the current thread (`0x00D0941F`, `0x00D0037D`), fetches the global `_pcall`
(`0x0110F108`, `0x00D09424..0x00D09436`), calls it with every argument and
every result through `0x00CF3DB0` (`0x00D09455..0x00D0945C`) and then calls
`0x00CCE150` on the thread (`0x00D09463`). `0x00CCE150` calls `0x00CCDED0`
until `0x00D00230` accepts the last record, then calls `0x00CD31D0` on the
handler, which clears bytes `+0x08` and `+0x09` when `+0x08` is set, and
jumps to `0x00D00390` (`0x00CCE15D..0x00CCE1B4`). When the container runs
out of records first it returns without those two steps
(`0x00CCE16D..0x00CCE192`, exit at `0x00CCE1B9`).

INFERRED. An error raised under a script `pcall` returns to the script as
the results of `_pcall`. The engine pops its call records back to the
marked one and clears the handler error byte, so no reporter runs and the
Client handler receives nothing. `_pcall` is the stock function according
to the `xivl-client-structs` page named above, which this page did not
recheck.

## Leftover value report

[Delegate command producer](delegate-command-producer.md#lua-error-inside-the-called-function)
leaves the condition of the byte write at `0x00CCF1A0` open. Its twin in
`0x00CCECB0` is recorded in [Results](lua-callback-dispatcher.md#results).

STATIC, `0x00CCEE30`:

- The walk is reached only when `0x00CF39C0` returned zero (`0x00CCF090`),
  the `0x00CCFFE0` result byte is zero (`0x00CCF09D`), `0x00CCFAE0` returns
  true for the container at T `+0xD4` (`0x00CCF0A7..0x00CCF0B4`) and the
  byte saved from `0x00CE1BB0` is zero (`0x00CCF0BA`). `0x00CCFAE0` returns
  true when the container holds no `0x3C` byte record.
- A stack index local is set from `EBX` (`0x00CCF0F9`), which holds the
  stack height read before the call minus 1 (`0x00CCEFF5..0x00CCF00E`).
- The loop `0x00CCF114..0x00CCF16A` calls `0x00CFAAE0` once per element of
  a pointer vector, passing the thread state, the address of the index
  local and the object at `EBP` (`0x00CCF14D..0x00CCF154`).
- After the loop the index local is compared with the stack height
  (`0x00CCF16C..0x00CCF177`). When the index is not above the height, the
  slot 12 wrapper `0x00CD4970` is called on the handler with T `+0x70` and
  the height minus the index plus 1 (`0x00CCF179..0x00CCF19B`), and the
  local byte is set to 1 (`0x00CCF1A0`).

The twin has the same compare (`0x00CCEDB6`), the same two arguments
(`0x00CCEDBC..0x00CCEDDE`) and the same flag store (`0x00CCEDE3`). The two
differ in the walk: `0x00CCECB0` walks through `0x00CD0840` with callback
`0x00CCFE80`, and `0x00CCEE30` loops inline. `0x00CCEE30` also has the
empty container test, which the twin lacks.

INFERRED. The condition is "the called function returned more values than
the result receivers consumed", and the count passed is the number of
values left. Slot 12 is a bare `ret 0xC`, so the only effect in this build
is the local byte, which selects the `0x00CCDBC0` call the delegate command
page records.

STATIC. `0x00CD4970` has two more call sites, both in `0x00CCF290`. At
`0x00CCF692` the same compare follows a `0x00CFAAE0` loop
(`0x00CCF660..0x00CCF692`). At `0x00CCF418` the wrapper is called when a
cursor local is below the count of `0x10` byte cells in a supplied vector
after the `0x00CF9630` loop (`0x00CCF3E6..0x00CCF418`), and the `Resume`
raise through `0x00CD3540` follows at `0x00CCF448`.

## Conflicts with other pages

- [Native argument failure routes](native-argument-failure-routes.md) lists
  `0x00CCD08B` and `0x00CCD13C` under function `0x00CCCD80`. The listing
  places both in `0x00CCCF90`.
- [Define class repeat definition](define-class-repeat-definition.md) states
  that the only caller of the setter `0x00CD8310` is `0x00CC9870`, which has
  no direct caller. `0x00CC9870` is the call instruction. It lies in the
  routine `0x00CC9830`, whose one direct caller is `0x00763623`, as the
  delegate command page states.
- [Item transaction internals](../net/item-transaction-internals.md) infers
  that `0x00CD5D20` queues a destroy for a later call. `0x00CD5D20` is the
  slot 43 wrapper, and slot 43 is `ret 8` in all three vtables.
- [0x0138, 0x018E and 0x0192 element consumers](../net/s2c-0138-018e-0192-element-consumers.md)
  leaves open whether the range report through `0x00CD5B60` stops the
  insert. `0x00CD5B60` is the slot 40 wrapper, and slot 40 is `ret 0xC` in
  all three vtables, so the report itself stops nothing.

## Open

- A dispatch of Client slot 66 or slot 68. No load of `+0x108` or `+0x110`
  followed by a register call was found near a load of `+0x1CC` in `.text`.
  A dispatch through a copied handler pointer is not excluded.
- The wrapper call sites for slots 20 to 53 that no linked page places, and
  the condition and text at each.
- The line format of the trace built by `0x00D00D70` and `0x00D01220`, and
  the string at thread `+0x1C`.
- Whether any routine clears the registry entry that `0x00CF38A0` writes. A
  store through a computed key is not visible to the scan.
- The block that each reporter runs when dword `+0x10` of the current
  thread is nonzero (`0x00CD386C..0x00CD38A0` in `0x00CD3800`), which calls
  `0x00CE1740` and `0x00CF0D20`.
- The identity of the closure `0x00D08890`, which holds the slot 53 site
  `0x00D0891B`. Its address is pushed at `0x00CD8B6D`.
- The caller side of `0x00CDA690`, which has the reporter triple. It has no
  `rel32` call and one `rel32` jump, at `0x00CC77C6`, which was not traced.
- Which shipped scripts call `assert`, `error` or `pcall`, and with what
  arguments. No script was read for this page.
- No client run was made. Every outcome above is read from instructions.

## Reproduction

1. Verify the executable size and SHA-256 above.
2. Read 69 dwords at each of `0x0110E564`, `0x00FE0FAC` and `0x00FE0184`
   and the first three bytes at each distinct target.
3. Disassemble `0x00CD3100..0x00CD6B40` and, for each register call, take
   the vtable displacement loaded before it and the `ret` immediate after
   it. Scan `.text` for `E8` and `E9` references to each routine start.
4. Disassemble `0x00CF38A0..0x00CF3A4A`, `0x00CCCF90..0x00CCD19E`,
   `0x00CCF950..0x00CCF99F`, `0x00D08ED0..0x00D0949A`,
   `0x00D08960..0x00D08A0F`, `0x00CD8F3E..0x00CD9005`,
   `0x00CCF04D..0x00CCF250`, `0x00CCED40..0x00CCEE25`,
   `0x00CCE150..0x00CCE1BC`, `0x0076F120..0x0076F360`,
   `0x00763090..0x00763151` and `0x00DCF9C0..0x00DCFA12`.
5. Scan `.text` for `E8` calls to `0x00DCE380` and read the pushes before
   each.
