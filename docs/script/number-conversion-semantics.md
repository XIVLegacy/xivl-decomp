# Script number conversion and arithmetic

`lua_Number` in this client is a 64-bit double, as the constant pool in
[Lua bytecode format](lua-bytecode-format.md) also shows. Native `int`
arguments truncate toward zero, native `float` arguments round to single
precision, and integer arguments of the Lua libraries round with the x87
rounding mode. The traced Lua frame tick runs on the startup thread, where the
C runtime selects 53-bit x87 precision.

Labels: STATIC means read from instructions or data in the pinned executable.
INFERRED means a conclusion drawn from STATIC facts and a stated assumption.
UNKNOWN means not established. No client code ran.

## Inputs

| Item | Identity |
| --- | --- |
| Executable | `ffxivgame.exe`, 1.23b `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000`. Addresses are VAs |
| Tools | zword instruction listings over the original file bytes. Cross references are from zword and a byte scan of the image. Vtable names and table words were read from the PE bytes. The `FLDCW` screen used Capstone 5.0.7 |

## Value type

STATIC.

| Address | Operation |
| --- | --- |
| `0x00DCE170` | Push number. Loads a qword double, stores it at `TValue +0` and sets the type dword at `+8` to 3. The stack slot is `0x10` bytes |
| `0x00DCE190` | Push integer. `FILD` of a signed dword, then the same qword store |
| `0x00DCDED0` | To number. Returns the qword at `TValue +0`, or 0.0 for a value that is neither a number nor convertible by `0x00DDE8B0` |
| `0x00DCDF10` | To integer. Loads the double and stores it with `FISTP dword`. No control word change |

## Arithmetic

STATIC. The arithmetic helper `0x00DDF320` loads two doubles, applies one x87
operation (`FADDP` at `0x00DDF3E9`, `FSUBP` at `0x00DDF3F5`, `FMULP` at
`0x00DDF401`, `FDIVP` at `0x00DDF40D`) and stores the result with
`FSTP qword`. The interpreter has inline forms of the same shape, for example
`FADD` at `0x00DDF8A4`, `FSUB` at `0x00DDF92D`, `FMUL` at `0x00DDF997` and
`FDIV` at `0x00DDFA01`. Modulo is `a - floor(a / b) * b`
(`0x00DDFA69..0x00DDFA94`, and `0x00DDF419..0x00DDF438` in the helper).

`math.floor` (`0x00DD7540`) calls `0x009DA940`. That routine takes an SSE2
bit-manipulation path only when the dword at `0x0137B8E4` is nonzero, all
`MXCSR` exception masks are set and the low seven bits of the x87 control word
are set. Otherwise it branches to `0x009EB8D2`. The result goes back through
`0x00DCE170`. The library table with the names and functions is at
`0x01131D50`. `math.ceil` is recorded in
[Lua math ceil registration and numeric paths](lua-math-ceil-paths.md).

INFERRED. With 53-bit precision control, each Lua operation gives the IEEE
double result of that single operation, apart from the wider x87 exponent range
at extreme magnitudes. An implementation that evaluates the same expression in
the same operation order in doubles gets the same value before `floor` or
`ceil`.

## Native arguments and returns

### Arguments

STATIC.

| Declared type | Reader | Conversion |
| --- | --- | --- |
| `int` | `0x00CFAC40`, vftable cell `0x0110DF3C` of `StackOperator<int>` | To number, then `0x009D6600`. Truncation toward zero |
| `float` | `0x00CFADF0`, vftable cell `0x0110DF64` of `StackOperator<float>` | To number, then `FSTP dword` at `0x00CFAE70`. Rounds to single precision by the x87 rounding mode |

The `int` path, its `Nil` case, its missing range test, the two branches of
`0x009D6600` and the writer of the dword that selects between them are recorded
in
`xivl-client-structs:docs/command-talk-native-contract.md`, section Int
arguments. In short, with a nonzero dword at `0x0137B8E8` the routine applies
`CVTTSD2SI` to a 32-bit register (`0x009D6615`), so a value outside the signed
32-bit range, an infinity or a NaN gives `0x80000000`.

The integral test `0x00CF3670` calls `0x009D6636` directly and compares the
64-bit truncation with the original value, so it accepts integral values that
the 32-bit branch cannot hold.

### Value of the dword at 0x0137B8E8

STATIC. A byte scan for the address found one store, at `0x009F6600` in the
routine `0x009F65FB`, which stores the result of `0x009F659B`. A pointer to
`0x009F65FB` sits at `0x00F53CFC`, in a table of code pointers in `.rdata`.
`0x009F659B` returns 1 when `CPUID` leaf 1 `EDX` bit 26 (SSE2) is set
(`0x009F65DF`) and the probe `0x009F654B` runs its SSE2 instruction without an
access violation or illegal instruction exception. Otherwise it returns 0.

STATIC. The integer return wrapper `0x00584F70` executes SSE2 instructions
without a test (`PXOR` at `0x00584F9A`, `MOVQ` at `0x00584FA3`).

INFERRED. On any host that can run these natives the probe succeeds, the dword
is 1 and `0x009D6600` takes the `CVTTSD2SI` branch. This assumes that the
table at `0x00F53CFC` is a C runtime initializer table and that it ran, neither
of which was observed.

### Returns

STATIC. A native `int` result is a tag 0 cell. Its push routine `0x00CF9940`
(vftable cell `0x0110DF40`) converts it with `FILD dword` at `0x00CF99FA`, so
it is signed. An unsigned 32-bit value of `0x80000000` or more would appear as
a negative Lua number. A `float` result is pushed by `0x00CF9A50`, which widens
the single exactly (`0x00CF9B0A..0x00CF9B11`). Both reach push number through
`0x00CF3300`.

### Library integer arguments

STATIC. The integer argument check `0x00DD0DB0` calls `0x00DCDF10`,
so it rounds with the current x87 rounding mode where native `int` arguments
truncate. `math.random` (`0x00DD7962`, `0x00DD7970`) and `math.randomseed`
(`0x00DD7A17`) use it.

INFERRED. Under the default round-to-nearest mode, `math.random(1.5, 2.5)` sees
the bounds 2 and 2.

## Math natives

The generator step, the integer and float result rules, the clamps and the
seeded forms of the four `Math` natives are recorded in
`xivl-client-structs:docs/binding-map-native-contract.md`,
`xivl-client-structs:docs/chara-world-native-contract.md`, section Random
float, and `xivl-client-structs:docs/debug-console-native-contract.md`, section
Seeded Math natives. Only the precision dependence is added here, with `r` the
15-bit draw and `n = hi - lo + 1`.

INFERRED. The `_randomInteger` result does not depend on whether precision
control is 24, 53 or 64 bits. `r * n / 32768` is stored as a single before the
truncation, and a 24-bit multiply rounds once to the same single. For `n` up to
512 the product is exact in single precision. For larger `n` the single store
may round up to the next integer, so an implementation should keep the round to
single before truncating. The `_randomFloat` sum is formed on the x87 stack
before its single store, so it can depend on precision control.

STATIC. `math.random` (`0x00DD7900`) is a different generator. It takes C
`rand()` (`0x009D576E`) modulo 32767 and divides by 32767.0 to get `x`. With no
argument it returns `x`, with one argument `u` it returns `floor(x * u) + 1`,
and with two arguments `l, u` it returns `floor(x * (u - l + 1)) + l`
(`0x00DD790C..0x00DD79FA`). `math.randomseed` passes its argument to
`0x009D5761`.

## Thread and precision control

### Thread of the Lua frame tick

STATIC. The call path from the startup thread is:

| Step | Site |
| --- | --- |
| C runtime startup calls `0x00403640`, whose loop calls `0x004014B0` | `0x009D4B3C`, `0x00403932` |
| `0x004014B0` calls slot 1 of the vftable of the object embedded at `+0x34` | `0x00401599..0x004015A2` |
| That vftable is `Application::Rapture` `0x00F8CC1C`, installed at `+4` of the member that the constructor `0x00401750` builds at `+0x30` | `0x0040178E`, `0x004B3B9C` |
| Slot 1 (`0x004B3C50`) calls `0x004DAA10`, which jumps to `0x004DA680` | `0x004B3DD4`, `0x004DAB41` |
| `0x004DA680` calls `0x00578970` under a byte test | `0x004DA93B..0x004DA948` |
| `0x00578970` calls `0x00CC98A0` | `0x005789D3` |
| `0x00CC98A0` calls `0x00CDA330`, which calls the `_onLoop` scheduler `0x00CEF510` | `0x00CC98A6`, `0x00CDA5C8` |
| `0x00CC98A0` calls the wait update loop `0x00CF1B50` | `0x00CC98B5` |

`0x00CEF510` fires the
[`_onLoop` interval scheduler](loop-interval-scheduler.md). Script waits are
resumed by the update loop `0x00CF1B50`, see
`xivl-client-structs:docs/scheduler-item-native-contract.md`.
`xivl-client-structs:docs/client-architecture.md` describes the tick as
dispatched from the scene thread's packet queue. The only stored reference
to `0x004B3C50` found in the image is slot 1 of the `Application::Rapture`
vftable (`0x00F8CC20`), and the path above reaches it from the startup thread.
The further gates inside `0x00578970` are recorded in
`xivl-client-structs:docs/achievement-sheet-loader.md`. The first three rows
build on the thread identification in
[Timer and icon recast inputs](../resource/sqwt-timer-icon-recast-inputs.md#startup-device-and-timer-threads).

INFERRED. Timed script resumes, and script callbacks dispatched synchronously
from this update, run on the startup thread. Other entries into the Lua state
were not enumerated.

### Control word on that thread

STATIC. The startup CRT step selects 53-bit precision, as recorded under
[CRT and device precision setup](../resource/sqwt-timer-icon-recast-inputs.md#crt-and-device-precision-setup).
`__controlfp_s` (`0x009F63A8`) has one caller found, the default precision
routine at `0x009DF016`, and `__control87` (`0x009FB819`) is called only from
`__controlfp_s`. The `CreateDevice` call without `D3DCREATE_FPU_PRESERVE` runs
on the scene worker, not on the startup thread.

STATIC screen. A linear Capstone disassembly of `.text` found 298 `FLDCW` sites. At 258
of them the preceding 45 instructions OR a rounding mode value (`0x400`,
`0x800` or `0xC00`) into a register, the pattern of a temporary rounding
change. The other 40 were not all classified. They include math library
routines that load `0x027F` (53-bit) from `0x01088778` and the load inside
`__control87`. A linear sweep can decode data as code, and the screen does not
prove that every site restores the word.

INFERRED. The x87 control word is per thread, so the Direct3D single-precision
default applied by device creation on the scene worker does not change the
startup thread. Script arithmetic on the startup thread then runs at 53-bit
precision with round-to-nearest.

## Consequences for shipped formulas

INFERRED, under the precision conclusion above:

- A script expression such as `floor(base * m)` or `floor(factor * 100)` is
  evaluated in doubles. Cases where a double result falls just below the
  decimal value floor one lower, as they do in any double implementation.
- A value passed from script to a native `int` parameter is truncated toward
  zero. A value passed to a library integer parameter is rounded.

These statements cover client evaluation only. They do not show which formula,
precision or rounding a server applied to a price, cost, degrade or reward.

## Not established

- A live read of the x87 control word on any thread.
- Whether Direct3D, a driver, an overlay or another loaded module changes the
  startup thread's control word, including on a device reset.
- The thread and control word of script entries outside the traced tick path,
  and whether any script runs on the scene worker.
- The run-time value of the dwords at `0x0137B8E8` and `0x0137B8E4`.
- The string to number routine `0x00DDE8B0`, the power operator, `math.pow`,
  `math.fmod` and the integer forms of `string.format`.
- The initial state of the `Math` generator and the seed of `rand()`.
