# Frame task phase table

The client orders its per-frame work with a table of named task priorities.
The names start with `DRAW_`, `UPDATE_` or `INTERVAL_`. This page lists the
table, the manager that holds one ring of task records per priority, the way a
record joins a ring, the order in which the frame routine walks the rings, and
the record that each named phase receives.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`. Addresses are VAs. `llvm-objdump -d -M intel`
disassembled the cited ranges. A Python read of the file through the PE section
table supplied table words, strings, vtable cells and two scans of `.text`: one
for the four little-endian bytes of an address, one for `rel32` calls and jumps
to a target. Neither scan sees a call through a register or a value computed at
run time. Class names come from `config/ffxivgame.rtti.json` by vtable VA. Tiers
are STATIC (instructions or data), INFERRED and UNPROVED. No client ran.

The record layout, the enrollment arithmetic for the Framework records, the
ring walker and the two dispatch shims are already recorded in the
[constructed record](../resource/action-queue-scheduler-handoff.md#constructed-record-and-group-membership)
and [dispatch](../resource/action-queue-scheduler-handoff.md#dispatch-and-argument-cleanup)
sections. That page calls the priority a group. This page uses the client's
own word, priority, which the assertion text below supplies.

## Verdict

| Claim | Tier |
| --- | --- |
| The table at `0x01093440..0x0109372F` holds 94 pairs of {u32 priority, name pointer}: 34 `DRAW_`, 48 `UPDATE_`, 12 `INTERVAL_` | STATIC |
| Five more `UPDATE_` names, one `INTERVAL_` and two `DRAW_` names with the suffix `_RAPTURE` live outside the table. Their only `.text` references are in the SceneThreadImpl constructor | STATIC |
| The manager is the object at Framework `+0x64`, published at `0x01364A90`, with 550 priorities and two rings per priority | STATIC |
| A record joins the ring at `A + 8 + 8 * (sublist + 2 * priority)`. The enrollment and re-link sites read here inline the insert | STATIC |
| No shared registration function exists | UNPROVED, not every site that references `0x01364A90` was read |
| The walker `0x00A00DD0` visits priorities in ascending order. It passes the name of the first record it takes from a ring to the label call `0x009FE250` | STATIC |
| Inside one ring the walker takes the record linked last first and re-links it the same way, so a ring with several records is reversed by each walk | STATIC for the link operations, INFERRED for the alternating order |
| The frame routine `0x00A49B10` walks draw priorities first, then 100..499, then 500..549 | STATIC |
| The walker, both dispatch shims and the four adapters call each record target directly, so every target starts on the thread that runs the frame routine | STATIC |
| The three helper thunks that reach J have `rel32` callers in four phase targets only. Of those, `UPDATE_MODEL_MOTION` and `UPDATE_MODEL_UPDATE_MATRIX` contain a branch that wraps their work in a worker task object | STATIC for the scan, UNPROVED that no other phase target hands work off |
| The `UPDATE_MODEL_MOTION_WAIT` and `UPDATE_MODEL_UPDATE_MATRIX_WAIT` targets call virtual `+0xA4` of the same object J and so act as joins for those worker tasks | STATIC for the calls, INFERRED for the join |
| Which branch the two worker capable phases take in a live client | UNPROVED |
| Actor owned records are re-linked at a per-actor priority offset through `Actor::SetBaseTaskPriorityOffset`, which asserts when the offset is above 200 | STATIC |
| Ten `UPDATE_` names have no reader of their table cell in `.text` | STATIC for the scan, UNPROVED for "unused" |

## The table

STATIC. Pairs start at `0x01093440` and end before `0x01093730`. The dword at
`0x0109343C` is 0 and the pair at `0x01093730` does not point at a name. Each
row below gives the pair index, the VA of the priority cell, the priority and
the string the second cell points at. The name cell is the priority cell plus 4.
The strings sit at `0x01092C80..0x0109343B` in reverse table order. The task
anchors are `UPDATE_BEGIN` `0x010931AC`, `UPDATE_SPURS_JOB_WAIT` `0x01092F8C`
(name cell `0x0109360C`) and `UPDATE_CLOTH_PHYSICS` `0x01092E38`.

The record column names the record built from that row's two cells. A record
is written as owner `+offset`, adapter letter, target. "bound" means the cell is
read only as a walk bound in `0x00A49B10` or as an argument of the call
`0x00DE6D00` at `0x00A4AC88`. "none found" means the
byte scan found no `.text` reference to either cell of the row.

Adapter letters, all complete bodies:

| Letter | Adapter | Call it makes |
| --- | --- | --- |
| A | `0x004EB9A0` | ECX = receiver + adjustment, tail jump to the target, no argument forwarded |
| B | `0x00A68EF0` | ECX = receiver + adjustment, pushes the walker argument X, calls the target |
| C | `0x00A51D20` | ECX = receiver, tail jump to the target, no adjustment |
| D | `0x0060D230` | ECX = receiver, pushes X, calls the target, no adjustment |

Framework targets are thunks of the form `MOV EAX,[ECX]` then `JMP [EAX+n]`,
five bytes long up to slot 31 and eight bytes long from slot 32. The table gives the slot and the cell value in the Framework
table `0x0109B16C`, then the SceneThreadImpl table `0x00F931D4` value when it
differs. Other slot targets were resolved the same way against the named table.

### Draw rows

| # | Cell | Priority | Name | Record |
| --- | --- | --- | --- | --- |
| 0 | `0x01093440` | 0 | `DRAW_BEGIN` | bound |
| 1 | `0x01093448` | 10 | `DRAW_FRAMEWORK_BEGIN` | Framework `+0xC0`, A, slot 19 `0x00A496D0` |
| 2 | `0x01093450` | 20 | `DRAW_3D_BEGIN` | bound |
| 3 | `0x01093458` | 22 | `DRAW_MULTI_SCREEN_MANAGER_BEGIN` | G1 `+0x60`, C, `0x00A55DC0` |
| 4 | `0x01093460` | 24 | `DRAW_SETUP_CAMERA` | BaseWorld `+0x28`, A, `0x00A5E4B0` |
| 5 | `0x01093468` | 26 | `DRAW_SHADOW` | FrameworkDrawManager `+0x40`, A, slot 2 `0x00A52560` |
| 6 | `0x01093470` | 28 | `DRAW_MSAA_BEGIN` | G1 `+0x88`, C, `0x00A56B40` |
| 7 | `0x01093478` | 30 | `DRAW_GRID` | MayaGrid `+0x18`, C, `0x00A50D00` |
| 8 | `0x01093480` | 32 | `DRAW_MODEL` | FrameworkDrawManager `+0x68`, A, slot 1 `0x00A52720` |
| 9 | `0x01093488` | 34 | `DRAW_LAY_DEBUG` | Framework `+0x110`, A, slot 21 `0x00A489D0` |
| 10 | `0x01093490` | 36 | `DRAW_FRAMEWORK_3D` | Framework `+0xE8`, A, slot 20 `0x00A489B0`, `0x004E8900` |
| 11 | `0x01093498` | 38 | `DRAW_MSAA_END` | G1 `+0xB0`, C, `0x00A56860` |
| 12 | `0x010934A0` | 40 | `DRAW_POST_EFFECT_BEFORE` | none found |
| 13 | `0x010934A8` | 42 | `DRAW_POST_EFFECT` | G3 `+0xA0`, A, `0x00A57D70` |
| 14 | `0x010934B0` | 44 | `DRAW_POST_EFFECT_AFTER` | none found |
| 15 | `0x010934B8` | 46 | `DRAW_VFX_D3_DEBUG` | QixManager `+0xB8`, A, `0x00A4B610` |
| 16 | `0x010934C0` | 48 | `DRAW_MULTI_SCREEN_MANAGER_END` | G1 `+0xD8`, C, `0x00A55E00` |
| 17 | `0x010934C8` | 59 | `DRAW_3D_END` | bound |
| 18 | `0x010934D0` | 60 | `DRAW_2D_BEGIN` | none found |
| 19 | `0x010934D8` | 62 | `DRAW_COMPOSITE_MANAGER_BEGIN` | G2 `+0x10`, C, `0x00A5C430` |
| 20 | `0x010934E0` | 64 | `DRAW_COMPOSITE` | FrameworkDrawManager `+0x90`, A, slot 3 `0x00A52C50` |
| 21 | `0x010934E8` | 66 | `DRAW_MOVIE` | none found |
| 22 | `0x010934F0` | 68 | `DRAW_MENU` | FrameworkDrawManager `+0xB8`, A, slot 4 `0x00A52A90` |
| 23 | `0x010934F8` | 70 | `DRAW_FRAMEWORK_2D` | Framework `+0x138`, A, slot 22 `0x00A489E0` |
| 24 | `0x01093500` | 72 | `DRAW_PLANE_FADE` | G4 `+0x40`, C, `0x00A59B90` |
| 25 | `0x01093508` | 74 | `DRAW_COMPOSITE_MANAGER_END` | G2 `+0x38`, C, `0x00A5BFA0`. Also bound |
| 26 | `0x01093510` | 76 | `DRAW_BACK_BUFFER_BEGIN` | none found |
| 27 | `0x01093518` | 78 | `DRAW_BACK_BUFFER` | G2 `+0x60`, C, `0x00A5C100` |
| 28 | `0x01093520` | 80 | `DRAW_DEBUG_MENU` | Framework `+0x160`, A, slot 23 `0x00A489F0`, `0x004E89A0` |
| 29 | `0x01093528` | 82 | `DRAW_VFX_D2_DEBUG` | QixManager `+0xE0`, A, `0x00A4B620` |
| 30 | `0x01093530` | 84 | `DRAW_BACK_BUFFER_END` | none found |
| 31 | `0x01093538` | 89 | `DRAW_2D_END` | none found |
| 32 | `0x01093540` | 90 | `DRAW_FRAMEWORK_END` | Framework `+0x188`, A, slot 24 `0x00A49730`, `0x004E89B0` |
| 33 | `0x01093548` | 99 | `DRAW_END` | bound |

The one scan hit for the `DRAW_MOVIE` cell, `0x004DB747`, is the opcode byte
and the first three displacement bytes of a `CALL 0x004EC080` and not an
operand. `0x00C5894A` also reads the `DRAW_MODEL` priority cell. The two
instructions before it select a `DRAW_MODEL0..9` or `DRAW_MODEL00` string
(see below). No store to a record follows in the lines read and the use of
the value there was not traced.

### Update rows

| # | Cell | Priority | Name | Record |
| --- | --- | --- | --- | --- |
| 34 | `0x01093550` | 100 | `UPDATE_BEGIN` | bound |
| 35 | `0x01093558` | 102 | `UPDATE_FRAMEWORK_BEGIN` | Framework `+0x1B0`, B, slot 25 `0x00A48930` |
| 36 | `0x01093560` | 120 | `UPDATE_LOOP_BEGIN` | none found |
| 37 | `0x01093568` | 122 | `UPDATE_COMMUNICATOR_PLAYER` | none found |
| 38 | `0x01093570` | 124 | `UPDATE_FRAMEWORK` | Framework `+0x200`, B, slot 27 `0x00A48980`, `0x004E89C0` |
| 39 | `0x01093578` | 128 | `UPDATE_SYSTEM` | none found |
| 40 | `0x01093580` | 130 | `UPDATE_CUT_SCHEDULER` | Framework `+0x1D8`, B, slot 26 `0x00A48970` |
| 41 | `0x01093588` | 144 | `UPDATE_AI` | no record at 144. See `UPDATE_AI_RAPTURE` below |
| 42 | `0x01093590` | 148 | `UPDATE_STATEMACHINE` | none found |
| 43 | `0x01093598` | 150 | `UPDATE_ACTOR_BEGIN` | none found |
| 44 | `0x010935A0` | 158 | `UPDATE_SCHEDULE_CONTROLLER` | ScheduleController `+0xD8`, B, slot 6 `0x00A65BA0` |
| 45 | `0x010935A8` | 162 | `UPDATE_ROOT_MOVE` | ModelObject `+0x2A0`, B, `0x00A61730` |
| 46 | `0x010935B0` | 166 | `UPDATE_CHARACTER_CONTROLLER` | CharacterController `+0x28`, B, `0x00A68500` |
| 47 | `0x010935B8` | 170 | `UPDATE_MODEL_TRANSFORM` | Actor `+0x68`, B, `0x00A61180` |
| 48 | `0x010935C0` | 182 | `UPDATE_MODEL_MOTION_INIT` | none found |
| 49 | `0x010935C8` | 184 | `UPDATE_MODEL_MOTION` | MotionController `+0x5E0`, B, `0x00A6F2C0` |
| 50 | `0x010935D0` | 186 | `UPDATE_MODEL_MOTION_WAIT` | MotionController `+0x608`, B, `0x00A6E5A0` |
| 51 | `0x010935D8` | 188 | `UPDATE_MODEL_SKINNING_WAIT` | ModelObject `+0x2C8`, A, slot 10 `0x00A612B0`, a bare `RET` |
| 52 | `0x010935E0` | 190 | `UPDATE_MODEL_UPDATE_MATRIX` | ModelObject `+0x2F0`, A, slot 8 `0x00A62630` |
| 53 | `0x010935E8` | 192 | `UPDATE_MODEL_UPDATE_MATRIX_WAIT` | ModelObject `+0x318`, A, slot 9 `0x00A612A0` |
| 54 | `0x010935F0` | 194 | `UPDATE_MODEL_PHYSICS` | ModelObject `+0x340`, B, slot 11 `0x00A61820` |
| 55 | `0x010935F8` | 196 | `UPDATE_MODEL_PHYSICS_WAIT` | ModelObject `+0x368`, B, slot 12 `0x00A61930` |
| 56 | `0x01093600` | 399 | `UPDATE_ACTOR_END` | none found |
| 57 | `0x01093608` | 400 | `UPDATE_SPURS_JOB_WAIT` | FrameworkDrawManager `+0x130`, B, slot 7 `0x00A520B0`, a bare `RET 4` |
| 58 | `0x01093610` | 402 | `UPDATE_MODELS_PHYSICS` | P `+0x00`, D, `0x00AC8E00` |
| 59 | `0x01093618` | 404 | `UPDATE_PHYSICS` | no record at 404. See `UPDATE_RESET_PHYSICS_RAPTURE` below |
| 60 | `0x01093620` | 406 | `UPDATE_COMMUNICATOR_CAMERA` | none found |
| 61 | `0x01093628` | 408 | `UPDATE_SCENE` | no record at 408. See the two `_RAPTURE` rows below |
| 62 | `0x01093630` | 420 | `UPDATE_LAY` | Framework `+0x228`, B, slot 28 `0x00A49360` |
| 63 | `0x01093638` | 422 | `UPDATE_VFX_BEGIN` | QixManager `+0x108`, A, `0x00A4B570` |
| 64 | `0x01093640` | 424 | `UPDATE_VFX_QIX_ROOT` | QixManager `+0x130`, B, `0x00A4B5A0` |
| 65 | `0x01093648` | 426 | `UPDATE_VFX_GRAPH_HIGH` | QixManager `+0x1A8`, A, `0x00A4B5F0` |
| 66 | `0x01093650` | 428 | `UPDATE_VFX_QIX_HIGH` | QixManager `+0x158`, A, `0x00A4B5C0` |
| 67 | `0x01093658` | 430 | `UPDATE_VFX_GRAPH_LOW` | QixManager `+0x1D0`, A, `0x00A4B600` |
| 68 | `0x01093660` | 432 | `UPDATE_VFX_QIX_LOW` | QixManager `+0x180`, A, `0x00A4B5D0` |
| 69 | `0x01093668` | 434 | `UPDATE_VFX_QIX_DRAW_CONSTRUCT` | QixManager `+0x1F8`, A, `0x00A4B5E0` |
| 70 | `0x01093670` | 449 | `UPDATE_LOOP_END` | none found |
| 71 | `0x01093678` | 450 | `UPDATE_MODEL_CLIP` | FrameworkDrawManager `+0xE0`, B, slot 5 `0x00A52080` |
| 72 | `0x01093680` | 452 | `UPDATE_MODEL_SKINNING` | ModelObjectContainer `+0x30`, A, slot 1 `0x00A71C90` |
| 73 | `0x01093688` | 454 | `UPDATE_CLOTH_PHYSICS` | P `+0x28`, D, `0x00AC8E30`, a bare `RET 4` |
| 74 | `0x01093690` | 456 | `UPDATE_MODEL` | ModelObjectContainer `+0x58`, A, slot 2 `0x00A71C00` |
| 75 | `0x01093698` | 458 | `UPDATE_MULTI_SCREEN_MANAGER` | G1 `+0x100`, C, `0x00A55D50` |
| 76 | `0x010936A0` | 460 | `UPDATE_DRAW_MANAGER` | FrameworkDrawManager `+0x108`, B, slot 6 `0x00A52090` |
| 77 | `0x010936A8` | 462 | `UPDATE_COMPOSITE_MANAGER` | none found |
| 78 | `0x010936B0` | 464 | `UPDATE_FADE` | G4 `+0x68`, D, `0x00A59A40`. G5 `+0x40`, D, `0x00A5A690` |
| 79 | `0x010936B8` | 466 | `UPDATE_SOUND_MANAGER` | Framework `+0x250`, B, slot 29 `0x00A496C0`. Also bound |
| 80 | `0x010936C0` | 468 | `UPDATE_FRAMEWORK_END` | Framework `+0x278`, B, slot 30 `0x00A48990`, `0x004E89E0` |
| 81 | `0x010936C8` | 499 | `UPDATE_END` | bound |

### Interval rows

| # | Cell | Priority | Name | Record |
| --- | --- | --- | --- | --- |
| 82 | `0x010936D0` | 500 | `INTERVAL_BEGIN` | bound |
| 83 | `0x010936D8` | 502 | `INTERVAL_FRAMEWORK_BEGIN` | Framework `+0x2A0`, B, slot 31 `0x00A48A00` |
| 84 | `0x010936E0` | 504 | `INTERVAL_VFX_SETTLE` | QixManager `+0x220`, A, `0x00A4B580` |
| 85 | `0x010936E8` | 506 | `INTERVAL_VFX_EXRESOURCE` | none found |
| 86 | `0x010936F0` | 508 | `INTERVAL_MULTI_SCREEN_MANAGER` | G1 `+0x128`, C, `0x00A56830` |
| 87 | `0x010936F8` | 510 | `INTERVAL_FRAMEWORK` | Framework `+0x2C8`, B, slot 32 `0x00A48A10`, `0x004EAB20` |
| 88 | `0x01093700` | 512 | `INTERVAL_COMPACTION_MANAGER` | CompactionManager `+0x08`, A, `0x00A53FB0` |
| 89 | `0x01093708` | 514 | `INTERVAL_VFX_ENDED_GC` | QixManager `+0x270`, A, `0x00A4B590` |
| 90 | `0x01093710` | 516 | `INTERVAL_FRAMEWORK_END` | Framework `+0x2F0`, B, slot 33 `0x00A48A20` |
| 91 | `0x01093718` | 518 | `INTERVAL_DEBUG_MENU` | Framework `+0x318`, B, slot 34 `0x00A48A60`, `0x004E8A10` |
| 92 | `0x01093720` | 520 | `INTERVAL_FRAMEWORK_SWAP` | Framework `+0x340`, A, slot 35 `0x00A48A70`, `0x004E8D40`. Also bound |
| 93 | `0x01093728` | 549 | `INTERVAL_END` | bound |

### Names outside the table

STATIC. The SceneThreadImpl constructor `0x004EA870` builds eight more records
at `0x004EA9A2..0x004EAAE7`. Each takes a table cell plus a signed constant as
its priority and a string outside the table as its name. `0x004EBF80` writes
adapter A, `0x004EC000` writes adapter B. The receiver is the SceneThreadImpl
object T and the adjustment and sublist are 0.

| Record | Priority | Name | Target |
| --- | --- | --- | --- |
| T `+0x440`, A | 36 + 1 | `DRAW_DEBUG_3D_RAPTURE` `0x00F920F0` | `0x004E8AA0` |
| T `+0x468`, A | 72 + 1 | `DRAW_RAPTURE_WORLD_RAPTURE` `0x00F92108` | `0x004E8AB0` |
| T `+0x490`, B | 144 + 1 | `UPDATE_AI_RAPTURE` `0x00F92124` | `0x004E9700` |
| T `+0x4B8`, B | 194 - 1 | `UPDATE_MODEL_PHYSICS_RAPTURE` `0x00F92138` | `0x004E8B20` |
| T `+0x4E0`, B | 404 - 1 | `UPDATE_RESET_PHYSICS_RAPTURE` `0x00F92158` | `0x004E8B30` |
| T `+0x508`, B | 408 + 1 | `UPDATE_MODIFY_JOINT_RAPTURE` `0x00F92178` | `0x004E8B40` |
| T `+0x530`, B | 408 + 3 | `UPDATE_CAMERA_RAPTURE` `0x00F92194` | `0x004E8B50` |
| T `+0x558`, B | 518 + 1 | `INTERVAL_DEBUG_MENU_RAPTURE` `0x00F921AC` | `0x004E8A20` |

STATIC. The `DRAW_RAPTURE_WORLD_RAPTURE` target `0x004E8AB0` draws the
[movie player](../resource/vfx-qix-remainder-and-movie-player.md#drawing) when
T `+0x42C` is nonzero. It then calls RaptureWorld slot 9 (`0x0060C220`) at
`0x004E8B0F`, which draws the
[desktop window tree](../resource/sqwt-draw-commands.md#order-of-children-and-windows).
Both come directly after the
[plane fade](../resource/plane-fade-scene-record.md#draw-position).

The `UPDATE_AI_RAPTURE` record and its place in the actor update are covered by
the [retained ordinary update order](../resource/footstep-detector-and-ground-material.md#retained-ordinary-update-order).
With the 48 table names this gives 53 `UPDATE_` names. The `.rdata` scan for
names of this form found no others. `DRAW_MODEL0..9` at
`0x010F5D54..0x010F5DC0` are the ten entries of a pointer array at
`0x01309F3C`. `0x00C5893C..0x00C58943` loads `DRAW_MODEL00` (`0x010F5DCC`) or,
for an index below 10, the array entry. Those are the only `.text` references
to the array and to `DRAW_MODEL00`, and none is in a record constructor.

### Record owners

STATIC for each constructor address and the vtable it stores. The class name is
the RTTI catalog entry for that vtable.

| Owner | Constructor | Vtable |
| --- | --- | --- |
| `SQEX::CDev::Engine::Fw::Framework::Framework` | `0x00A4A730` | `0x0109B16C` |
| `Application::Scene::SceneThreadImpl` | `0x004EA870` | `0x00F931D4` |
| `SQEX::CDev::Engine::Fw::Framework::Qix::QixManager` | `0x00A4BAE0` | `0x0109B254` |
| `SQEX::CDev::Engine::Fw::Framework::Draw::FrameworkDrawManager` | `0x00A53550` | `0x0109BA7C` |
| `SQEX::CDev::Engine::Fw::Framework::Graphics::MayaGrid` | `0x00A51CB0` | `0x0109B894` |
| `SQEX::CDev::Engine::Fw::Framework::Memory::CompactionManager` | `0x00A54200` | `0x0109BCE8` |
| `SQEX::CDev::Engine::Fw::SceneObject::BaseWorld` | `0x00A5E6E0` | `0x0109C818` |
| `SQEX::CDev::Engine::Fw::SceneObject::Actor` | `0x00A60B80` | `0x0109CA94` |
| `SQEX::CDev::Engine::Fw::SceneObject::ModelObject` | `0x00A62CA0` | `0x0109CE2C` |
| `SQEX::CDev::Engine::Fw::SceneObject::ModelObjectContainer` | `0x00A71DF0` | `0x0109E74C` |
| `SQEX::CDev::Engine::Fw::SceneObject::MotionController` | `0x00A6FA00` | `0x0109E464` |
| `SQEX::CDev::Engine::Fw::SceneObject::Controllers::ScheduleController` | `0x00A66C10` | `0x0109D61C` |
| `SQEX::CDev::Engine::Fw::SceneObject::Controllers::CharacterController` | `0x00A68CB0` | `0x0109D924` |

G1 to G5 and P store no vtable in their constructors and keep placeholder
names.

| Placeholder | Constructor | Call site | Note |
| --- | --- | --- | --- |
| G1 | `0x00A56E30` | `0x00A47BF8`, 0x168 bytes | stores itself at `0x01365550` |
| G2 | `0x00A5C580` | `0x00A47C7E`, 0x88 bytes | |
| G3 | `0x00A58510` | `0x00A47D04`, 0xC8 bytes | stores itself at `0x01365554` |
| G4 | `0x00A59FB0` | `0x00A47E90`, 0x90 bytes | stores itself at `0x01365560` (`0x00A5A082`). It is the [plane fade object](../resource/plane-fade-scene-record.md#fade-object) |
| G5 | `0x00A5A930` | `0x00A47F12`, 0x68 bytes | |
| P | `0x0060DC80` | `0x0060DE2D` | holds two records only. Their receiver is the constructor argument |

INFERRED. The five G call sites follow assertion pushes of the string
`SQEX::CDev::Engine::Fw::Framework::Graphics::GraphicsManager::Initialize`
(`0x0109AEC8`, pushed at `0x00A47AC3` and `0x00A47B09`), so G1 to G5 are
objects that GraphicsManager initialization creates. Their phase names suggest
a multi screen manager, a composite manager, a post effect object and two fade
objects. No RTTI or string names them.

The receiver of the two P records is the object built by `0x0060DD70`, called
at `0x0060C86E` inside the routine that installs the
`Application::Scene::RaptureWorld` table `0x00FB6F44` at `0x0060C308`. That
object stores no vtable in `0x0060DD70`.

QixManager also builds three empty records at `+0x248`, `+0x298` and `+0x2C0`
with null adapter, receiver, target, adjustment and name and with priority
and sublist -1 (`0x00A4BDBA..0x00A4BE7C`). Their later use was not traced.

## Manager and rings

STATIC. `0x00A00C70`, called at `0x00A4A78B` with ECX = Framework `+0x64`,
clears the manager M and stores M at `0x01364A90` (`0x00A00C9E`). It writes
the constant `0x01364A94` to M `+0x14` and -1 to M `+0x18`. M `+0x20` and
`+0x24` are the dispatch pointers that `0x00A4B470` sets before each walk.

`0x00A00CB0`, called at `0x00A4AC53` at the end of the Framework constructor,
receives the count 550 (`PUSH 0x226` at `0x00A4AC44`) and stores it at M `+0x08`.
It allocates an 0x18 byte holder H through `0x00A00F20` and stores it at
M `+0x0C`. `0x00A00F20` stores the count at H `+0x08`, allocates
`count << 4` bytes for the ring array A at H `+0x0C` and self-links two eight
byte ring heads per count step (`0x00A00F80..0x00A00FA9`). It also allocates
one sixteen byte pair of work rings at H `+0x10`. The allocation tag string is
`CDev.Engine.Common.Task` at `0x01093ECC`.

The count 550 equals the `INTERVAL_END` priority 549 plus one.

The enrollment sites read here compute the head as
`A + 8 + 8 * (u32(record + 0x1C) + 2 * u32(record + 0x18))` with
`A = u32(u32(u32(0x01364A90) + 0x0C) + 0x0C)` and link the record before the
head, at the ring tail. They are `0x00A48BE8..0x00A48C1A` for the first
Framework record, inside the routine `0x00A48BE0`,
`0x00A5E734..0x00A5E75C` inside the BaseWorld constructor and
`0x0060DCFF..0x0060DD26` for P. No call to a shared insert function appears at
those sites. The P enrollment is skipped when the byte at `0x01328058` is 0
(`0x0060DCF6`).

Record `+0x18` is the priority and record `+0x1C` is the sublist. Every named
record on this page is built with sublist 0. The walker reads only the head at
`A + 8 + 16 * priority`, which is the sublist 0 head. By the same formula a
sublist 1 head is `A + 16 + 16 * priority`, the first head of the next
sixteen byte step, and the head at `A + 0` is reached by no sublist 0 or 1
record. No reader of a sublist 1 head was found.

### Priority offsets on actor records

STATIC. `0x00A60900` is slot 58 of the Actor table `0x0109CA94` and of
`Application::Scene::RaptureActor` `0x00FEA50C`. Its assertion block names it
`SQEX::CDev::Engine::Fw::SceneObject::Actor::SetBaseTaskPriorityOffset`
(`0x0109CA48`, file `.\Actor.cpp`) and carries the condition text
`diff <= (PriorityDatabase::GetActorPriorityOffset()*4)` (`0x0109C9E4`). It
returns early when virtual `+0xEC` already equals the argument. Otherwise it
computes k as the byte at Actor `+0x45` plus the argument, asserts when k is
above 200 (`0x00A60924`) and continues, and re-links the Actor record at
`+0x68` into the ring of priority 170 + k (`0x00A6096B..0x00A609AC`). The
re-link reads the sublist at record `+0x1C` and does not write record `+0x18`.
After the calls below it stores the low byte of the argument at Actor `+0x44`
(`0x00A609DB`). It passes k to:

- `0x00A687D0` at `0x00A609B7`, on the object at Actor `+0x18` when it is not
  null. It moves the record at `+0x28` of that object, the CharacterController
  record offset, to 166 + k unless virtual `+0x38` of the object at its `+0x08`
  returns 3 or 2
- `0x00A65810` at `0x00A609C4`, on the object at Actor `+0x1C` when it is not
  null. It moves the record at `+0xD8` of that object, the ScheduleController
  record offset, to 158 + k
- virtual `+0x160` of the object at Actor `+0x0C` at `0x00A609D9`. For
  ModelObject that slot is `0x00A61BA0`, which moves the records at `+0x2A0`,
  `+0x2C8`, `+0x2F0` and `+0x318` to 162 + k, 188 + k, 190 + k and 192 + k,
  moves `+0x340` and `+0x368` to 194 + k and 196 + k when bit 4 of the dword
  at `+0xC0` of an object returned by two virtual calls is set
  (`0x00A61CCD..0x00A61CF0`), and calls `0x00A6E690` at `0x00A61D93` and
  `0x00A61DA3`. That routine moves the records at `+0x5E0` and `+0x608` of its
  receiver, the MotionController record offsets, to 184 + k and 186 + k

INFERRED. The gap between `UPDATE_MODEL_PHYSICS_WAIT` 196 and
`UPDATE_ACTOR_END` 399 is the room for k up to 200. An actor with a higher
offset runs each of its phases after every actor with a lower offset has run
all of its phases up to that name plus the lower offset. The values of k that
the game assigns were not traced.

## Frame order

STATIC. `0x00A49B10` is the frame routine. Its assertion block at `0x00A49EBF`
pushes `SQEX::CDev::Engine::Fw::Framework::Framework::Idle` (`0x0109B0C4`) and
`.\Framework.cpp` (`0x0109B008`). The
[framework callback entry](../resource/action-queue-scheduler-handoff.md#framework-callback-entry)
records its caller, SceneThread slot 2 `0x004E9320`, and the AL test at
`0x00A49BE0`. Label strings are passed to `0x009FE250` and closed by
`0x009FE770`.

On the AL zero branch the walks run in this order. Each is a call to
`0x00A4B470(low, high, X)`, which calls the walker `0x00A00DD0` with inclusive
bounds.

1. Label `Framework::Idle::STEP2` (`0x0109B110`, `0x00A49BE8`). The four draw
   walks below run only when the byte at Framework `+0x3C` is 0 (`0x00A49BF5`).
2. Priorities 0 to 19 at `0x00A49C43`. The high bound is the `DRAW_3D_BEGIN`
   cell minus 1.
3. Priorities 20 to 59 at `0x00A49C66`, repeated n times, where n is the
   return of `0x00A55C30` on G1 (`0x00A49C23`). The walk is skipped when n is 0.
4. Priorities 60 to 74 at `0x00A49C8C`.
5. Priorities 75 to 99 at `0x00A49DBC`.
6. Label `Framework::Idle::STEP3` (`0x0109B0F8`, `0x00A49E61`), which holds
   the assertion block above and no walk.
7. Label `Framework::Idle::STEP4` (`0x0109B080`, `0x00A4A0A9`), then priorities
   100 to 499 at `0x00A4A118`. This is every `UPDATE_` row.
8. Label `SwapManager::SyncDraw` (`0x0109B068`) around `0x00A4FC20`.
9. Priorities 500 to 549 at `0x00A4A215`. This is every `INTERVAL_` row.
10. Label `SwapManager::Swap` (`0x0109B054`) around `0x00A4FC30`.

On the AL nonzero branch (`0x00A4A2B7`) only priority 466 at `0x00A4A2EB` and
priority 520 at `0x00A4A30E` are walked, with `0x00A4FC20` between them and
`0x00A4FC30` after.

Within one frame the draw rows therefore run before the update rows. The
update rows run in table order, with the `_RAPTURE` records and the offset
actor records at the priorities given above.

Inside one ring the walker splices the whole ring onto the work ring at
`u32(H + 0x10) + 8` (`0x00A00E0A..0x00A00E23`). It then repeats: take the
record R that the work ring head's `+4` link names (`0x00A00E36`), unlink R,
link R into its priority ring through that head's `+4` link
(`0x00A00E54..0x00A00E66`) and call R. Enrollment uses the same `+4` side link.
The record linked last is therefore called first.

INFERRED. Because each record is re-linked in the order it is called, a ring
with several records is reversed by every walk, and the call order inside one
priority alternates from one walk to the next. This applies to the two
`UPDATE_FADE` records and to actor records that share a priority.

STATIC. For the first record taken from a ring the walker passes record
`+0x20`, the name, to `0x009FE250` (`0x00A00E69..0x00A00E6F`) and closes the
label after the last record (`0x00A00E8F`). The names are label arguments. No
code was found that selects a record by its name.

## Threads

STATIC. The walker contains no hand-off. `0x00A00E82` calls the dispatch
pointer M `+0x20` directly. `0x00A4B470` sets that pointer to `0x00A4B200` or
`0x00A4B220`, as the
[dispatch](../resource/action-queue-scheduler-handoff.md#dispatch-and-argument-cleanup)
section records. The shim `0x00A4B200` tail jumps to the record adapter, the
shim `0x00A4B220` calls the record adapter at `0x00A4B290`, and each of the
four adapters calls or jumps to the target. Every record target therefore
starts on the thread that runs `0x00A49B10`.

Two targets can pass their work on. Both load ECX from `0x0132987C` and call a
helper. The helpers `0x004233D0`, `0x004233E0` and `0x004233C0` replace ECX
with `u32(ECX)`, the object called J here, and jump through J virtual `+0xA8`,
`+0xAC` and `+0xA4`. J is therefore the object whose pointer is the first
dword of the object that `0x0132987C` points at. The `rel32` scan finds these
callers of the three helpers only:

| Phase | Target | Behaviour |
| --- | --- | --- |
| `UPDATE_MODEL_MOTION` | `0x00A6F2C0` | When J virtual `+0xA8` returns 1 in AL it builds a task through `0x00A70360` with receiver MotionController, function `0x00A6EF50`, its own stack argument and the constant `0xFF000005`, and passes it to J virtual `+0xAC`. Otherwise it calls `0x00A6EF50` directly |
| `UPDATE_MODEL_MOTION_WAIT` | `0x00A6E5A0` | Calls J virtual `+0xA4`, then MotionController virtual `+0x68` |
| `UPDATE_MODEL_UPDATE_MATRIX` | `0x00A62630` | When J virtual `+0xA8` returns 1 in AL it builds a task through `0x00A633C0` with receiver ModelObject, function `0x00A61780` and the constant `0xFF000006`, and passes it to J virtual `+0xAC`. Otherwise it jumps to `0x00A61780` |
| `UPDATE_MODEL_UPDATE_MATRIX_WAIT` | `0x00A612A0` | Tail jumps to J virtual `+0xA4` |

The task built by `0x00A70360` stores vtable `0x0109E374`, RTTI
`SQEX::CDev::Engine::Dw::RenderInterface::D3d9::Rapture::WorkerTask<SQEX::CDev::Engine::Fw::SceneObject::MotionController,SQEX::CDev::Engine::Common::Timer::FrameTime>`.
The task built by `0x00A633C0` stores vtable `0x0109CC20`, RTTI
`SQEX::CDev::Engine::Dw::RenderInterface::D3d9::Rapture::VoidWorkerTask<SQEX::CDev::Engine::Fw::SceneObject::ModelObject>`.
`0x00A70360` stores adapter B and `0x00A633C0` stores adapter A at task
`+0x08`. Both store the receiver at `+0x0C` and the function at `+0x10`.

The scan covers `rel32` references to the three helpers only. `.text` holds
245 byte references to `0x0132987C` in all, and none lies in
`0x00A61800..0x00A61A40`. A phase target that loads J and calls one of its
virtuals without the helpers would not appear in this scan.

INFERRED. J virtual `+0xA8` reports whether worker execution is available,
`+0xAC` queues a worker task and `+0xA4` waits for queued tasks. The class
names carry the word worker and the two `_WAIT` phases follow their producers
by priority. The class of J and the three slot bodies were not read, so the
thread that runs a queued task is not established.

STATIC. `UPDATE_MODEL_SKINNING_WAIT` reaches a bare `RET` and
`UPDATE_SPURS_JOB_WAIT` reaches a bare `RET 4`. `UPDATE_MODEL_PHYSICS_WAIT`
`0x00A61930` makes virtual calls and one direct call to `0x00AC9300` and holds
no reference to `0x0132987C` in its own body. The bodies it calls were not
read.
`UPDATE_CLOTH_PHYSICS` also reaches a bare `RET 4`.

## Reproduction

Read the 94 pairs at `0x01093440` from the file and follow each name pointer.
Scan `.text` for the bytes of each priority cell and name cell address. For
each hit disassemble from the enclosing function start and read the stores to
record `+0x08..+0x20`. Resolve a thunk target through the vtable cell of the
owner table. Check adapter bodies `0x004EB9A0`, `0x00A68EF0`, `0x00A51D20`
and `0x0060D230`, the helper constructors `0x004EBF80`, `0x004EC000` and
`0x0060DA40`, the manager routines `0x00A00C70`, `0x00A00CB0` and `0x00A00F20`,
the dispatch shims `0x00A4B200` and `0x00A4B220`, the walker `0x00A00DD0` and
the eight calls to `0x00A4B470` in `0x00A49B10`.

## Open

- Ten `UPDATE_` rows have no `.text` reference to either cell:
  `UPDATE_LOOP_BEGIN`, `UPDATE_COMMUNICATOR_PLAYER`, `UPDATE_SYSTEM`,
  `UPDATE_STATEMACHINE`, `UPDATE_ACTOR_BEGIN`, `UPDATE_MODEL_MOTION_INIT`,
  `UPDATE_ACTOR_END`, `UPDATE_COMMUNICATOR_CAMERA`, `UPDATE_LOOP_END` and
  `UPDATE_COMPOSITE_MANAGER`. A record that takes its priority from a literal
  or from a computed pointer into the table would not appear in the scan.
- `UPDATE_AI`, `UPDATE_PHYSICS` and `UPDATE_SCENE` have no record at their own
  priority. Only the `_RAPTURE` records beside them were found.
- The enrollment and removal sites of most owners were located only through
  the `0x01364A90` reference list and were not read one by one. The conditions
  under which each record is linked at run time are not established.
- The classes of G1 to G5, of P and of the P receiver are unnamed.
- The class of J, reached through `0x0132987C`, and the bodies of its virtuals
  `+0xA4`, `+0xA8` and `+0xAC` were not read. Which branch the two worker
  capable phases take is UNPROVED.
- Does any other phase target hand work to J or to another thread without the
  three helper thunks? The other references to `0x0132987C` and the bodies of
  the phase targets were not read, except the
  [QixManager targets](../resource/vfx-qix-remainder-and-movie-player.md#qixmanager-phase-targets).
- Is there a shared registration or removal function for records? Only the
  sites cited above were read.
- What does `0x00C5894A` do with the `DRAW_MODEL` priority and the
  `DRAW_MODEL0..9` or `DRAW_MODEL00` name it selects?
- The values passed to `Actor::SetBaseTaskPriorityOffset` and the source named
  `PriorityDatabase` in its assertion text were not traced.
- No use of sublist 1 was found. Its purpose is unknown.
- The second dispatch pointer at M `+0x24` (`0x00A4B340` or `0x00A4B200`) and
  the three empty QixManager records were not traced.
- The bodies of the phase targets, including the Framework and SceneThreadImpl
  slots 19 to 35, are outside this page.
