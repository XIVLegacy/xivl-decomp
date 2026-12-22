# Actor add and remove records 0x00CA and 0x00CB

`0x00CA` creates the element for an actor key and begins its rebuild
transaction.
`0x00CB` deletes that element. The application of each is 8 bytes. `0x00CA`
reads its first dword as the element type, and `0x00CB` reads nothing. A
`0x00CA` whose element cannot be created writes through a null pointer.

## Input and method

STATIC. Retail `ffxivgame.exe`, 15996808 bytes, image base VA `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Disassembly and decompiler output came from read-only
`ghidra` CLI queries. RTTI names of the factory results came from a Capstone
5.0.7 walk of each factory and its constructor over the section-mapped file.
No client was run.

MEASURED rows read the 54 captures of
`xivl-captures:sources/pcap-1.23b/manifest.yaml`, each matching its manifest
hash, with `walk_capture_payloads` of
`xivl-captures:tools/extractors/extract_payload_samples.py`.

Payload offsets below are application offsets, message offset minus `0x10`.
Both opcodes have their own cases in the dispatcher `0x004DC690`
([receive ranges](receive-dispatch-ranges.md)). The key is the sub-event
source actor, not a payload field.

## 0x00CA

| Offset | Width | Use |
|---:|---:|---|
| 0 | u32 | Element type, the factory index. Read only when no element holds the key |
| 4 | 4 bytes | Not read by the case |

The case at `0x004DCCBF`:

1. looks the key up with `0x004D9910`
2. when no element holds it, calls `0x004D90C0(type, key)`, with the type read
   at `0x004DCCD1`
3. stores 1 in element byte `+0x92` (`0x004DCCDD`)
4. calls `0x004CAF60(key)`, which acts only for the self actor

A held element is reused whatever type the record carries.
[The rebuild transaction](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/client-architecture.md#the-per-actor-rebuild-transaction-s2c-0x00ca-opens-only-0x00cc-closes-it)
owns the transaction that byte `+0x92` begins, the `0x00CC` that ends it and
the further conditions under which the byte closes the element's gate.

### Element types

`0x0053B230` builds a factory table of 28 entries. `0x00537620` calls the entry
at the type when the type is below the table size and the entry is not null,
and returns null otherwise.

| Type | Factory | Constructed class |
|---:|---|---|
| 0 | `0x00532FC0` | `DaemonElement` |
| 1 | `0x00533040` | `CommonResourceElement` |
| 2 | `0x005330C0` | `CameraElement` |
| 3 | `0x00533140` | `CutManagerElement` |
| 4 | `0x005331C0` | `GameManagerElement` |
| 5 | `0x005333C0` | `BootupElement` |
| 6 | `0x00533240` | `MainElement` |
| 7 | `0x005332C0` | `TargetElement` |
| 8 | `0x00533540` | `CharaElement` |
| 9 | `0x005335C0` | `MapLayoutElement` |
| 10 | `0x00533640` | `EffectElement` |
| 11 | `0x00533340` | `CustomControlElement` |
| 12 | `0x00533440` | `ScreenshotManagerElement` |
| 13 | `0x005334C0` | `ClientWorkElement` |
| 14 | `0x00533740` | `WidgetElement` |
| 15 | `0x005336C0` | `SqwtElement` |
| 16 | `0x005337C0` | `DebugWindow` |
| 17 | `0x00533840` | `LuaDebugLog` |
| 18 | `0x00533940` | `LuaDebugSelect` |
| 19 | `0x005338C0` | `LuaDebugOut` |
| 20 | `0x005339C0` | `LightElement` |
| 21 | `0x00533A40` | `DebugInfoElement` |
| 22 | `0x00533AC0` | `EffectDebugElement` |
| 25 | `0x00539940` | `XamlElement` |
| 26 | `0x0053B1B0` | `FormElement` |

Types 23, 24 and 27 have no factory. All class names are under
`Application::Main::Element`, some in a sub-namespace.

### Out of range

`0x004D90C0` returns null when the type has no factory, when the factory
returns null, or when `0x004D9030` refuses the key. The case does not test the
result: a null return reaches the byte store at `0x004DCCDD` with a zero base.
INFERRED: the client faults. It was not run.

`0x004D9030` refuses a key with `110` in its top three bits and a bits 24 to 27
value below 3 when `0x00D35AF0` finds the reservation bit of its low 24 bits
already set. A clear bit is set by that call. Other keys pass, as does
`0xC0000000` itself. See
[create validation](message-id-dispatch-and-create.md).

### Retail records

MEASURED. 831 records, all 8 application bytes with offset 4 equal to zero.
Each was joined to the next `0x00CC` of the same actor in the same capture for
its class name.

| Type | Records | Joined `0x00CC` classes |
|---:|---:|---|
| 8 | 767 | Characters, NPCs, monsters and map objects |
| 0 | 64 | `AfterQuestWarpDirector`, `Debug`, `WeatherDirector`, `WorldMaster`, `PrivateGLBattleOrbNormal`, `ZoneMaster*` |

## 0x00CB

The case at `0x004DCCF6` reads no payload byte. In order:

1. `0x00575750` on the key. An accepted key ends the case with no change. The
   [ID guard](id-acceptance-guard.md) owns the accepted keys, and
   [the area list](../actor/current-area-master-list.md#single-area-removal)
   records that listed area keys are accepted.
2. `0x004D9910`. An unknown key ends the case.
3. When the element equals the dword at container `+0x17838`, calls
   `0x004D9980(0xC0000000)`, which clears that override, and then `0x004B7340`
   on container `+0x928` (`0x004DCD1E..0x004DCD38`), the
   [music module reset](../resource/client-music-initiators.md#module-reset).
4. Calls element virtual slot 0 with 1, the deleting destructor
   (`0x004DCD3D..0x004DCD45`).

The case does not test element byte `+0x92`, so it deletes an element whose
gate is closed. The case itself has no comparison with the self actor's key.
What the ID guard returns for that key was not established.

MEASURED. 718 records, all 8 zero application bytes.

## Related 0x00CD

`0x00CD` releases the actor implementation and leaves the element. It reads no
payload byte (`0x004D890C..0x004D8921`). See
[single area removal](../actor/current-area-master-list.md#single-area-removal).
The 54 captures hold no `0x00CD`.

## Not established

- The meaning of the second dword of `0x00CA` and of the `0x00CB` payload to a
  server. The client does not read them in these cases.
- Whether retail sent a type other than 0 or 8.
- What a type other than 0 or 8 does when `0x00CA` creates it, beyond running
  its factory and the element virtual `+0x14`.
