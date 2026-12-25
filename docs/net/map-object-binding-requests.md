# Map object binding and scheduler records 0x00D8 and 0x00D9

`0x00D8` binds a `CharaElement` to one instance of a map layout. `0x00D9` asks
that bound object to run a scheduler by a name of at most four bytes. A binding
is made once per element, including one that fails to find its layout.

## Input and method

STATIC. Retail `ffxivgame.exe`, 15996808 bytes, image base VA `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs, read with read-only `ghidra` CLI and zword queries. No
client was run.

Payload offsets are application offsets, message offset minus `0x10`. Both
opcodes reach `CharaElement` slot 9, `0x0058CCA0`. Its closed-gate filter drops
them
([closed gate](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/client-architecture.md#what-a-closed-gate-admits-on-a-charaelement)).
The base element routine `0x004D8860` has no case for either.

The bound object, the instance name lookup and the ready-state tests are owned
by
[native binding and request path](../resource/limsa-fireworks-scheduler-bindings.md#native-binding-and-request-path)
and the
[stock component bindings](../resource/stock-seasonal-component-bindings.md#native-binding-and-manual-dispatch).

## 0x00D8

| Offset | Width | Field | Read at |
|---:|---:|---|---|
| 0 | u32 | Layout instance number | `0x0058D2F6` |
| 4 | u16 | Layout selector | `0x0058D2F2` |
| 6 | 2 bytes | Not read by the case | |

`0x0058BF60(instance, selector)` returns without any effect when element
`+0xB2C` is nonnull. Otherwise it:

1. allocates `0x48` bytes and constructs `MapObjectForChara` with
   `0x00590230`, which calls `0x0059F2A0(selector, instance)`
2. stores the pointer, or null on allocation failure, at `+0xB2C`
3. calls `0x005868A0(instance, selector)`

`0x0059F2A0` resolves the selector to a layout name through `0x0059DF90`. An
unresolved selector returns before `0x0059F190`, so the object's binding handle
at `+0x08` stays 0. The constructor ignores that result and the element keeps
the object.

A search for stores at displacement `0xB2C` finds the constructor's zero and
the store above for `CharaElement`. INFERRED from this and from the one caller
each of `0x0059F2A0` and `0x0059F190`: a later `0x00D8` cannot replace a failed
binding, no route found here retries it, and `0x00D9` does nothing on it.

`0x0059F190` also leaves the handle at 0 for a layout name of 32 bytes or more.
`0x0059D310` reuses the handle of an existing binding with the same instance and
name, and then publishes no scene record `0x23`.

### Appearance side effect

`0x005868A0` runs on each `0x00D8` that finds `+0xB2C` null. With selector `0xCA` and instance
`0x4164..0x4167` it stores a pending graphic row. Every other pair writes 10999
to the first appearance field, 1 to the second, and sets the appearance dirty
byte. The
[bank initialization section](../resource/attribute-resource-and-scene-binding.md#bank-initialization-and-pending-rows)
owns both outcomes.

`0x0058BF60` has a second direct caller, `0x0075C7D0` (`0x0075C7EA`), and
`0x00585320` of the next section has a second one, `0x0075C8E0`
(`0x0075C902`). Both are reached from routines outside the receive dispatcher
that were not read. A binding can therefore exist before a `0x00D8` arrives.

## 0x00D9

| Offset | Width | Field |
|---:|---:|---|
| 0 | 4 bytes | Name, raw bytes in order. The fourth byte selects what it names |
| 4 | 4 bytes | Not read by the case |

`0x00585320` returns when `+0xB2C` is null. Otherwise it copies the four bytes,
appends a zero and calls `0x00794690`. That routine tests the fourth byte with
`_isalnum` on the signed byte. Both branches return when the binding handle is
0.

| Fourth byte | Branch | Scene record | Name carried |
|---|---|---|---|
| Alphanumeric | `0x0059D590` | `0x28`, action `0x7F`, operands 0 and -1 | The C string of the four bytes |
| Any other, including zero | `0x0059DD60` | `0x29` | The first three bytes, and a flag that is 1 when the fourth byte is not zero |

Scene record `0x28` matches the name byte for byte against the child aliases of the
bound object, on the path the linked pages own.

Scene record `0x29` reaches `0x008064A0` and, for a resolved map object,
`0x00806320`. Its arm builds a `BlockRebuildCommand` (`0x00805A20`). It acts
only when the instance number at map object `+0x68` is 0
(`0x00806343..0x00806349`). It then calls `0x00623CF0` with the flag, two
strings of the object and the name. That routine reaches `0x0064C000`, where the
name is a unit tree group name of the object's block and the flag overrides the
creation default of that group. It looks up no scheduler. See
[layout request](../resource/layout-scheduler-clips.md#layout-request-0x0064c000). With a nonzero instance the command has no effect.

`0x008064A0` posts the whole `0x34`-byte record again when the handle does not
yet resolve to an object.

## Retail records

MEASURED. The 54 captures of
`xivl-captures:sources/pcap-1.23b/manifest.yaml`, walked with
`walk_capture_payloads` of
`xivl-captures:tools/extractors/extract_payload_samples.py`. Every record is 8
application bytes with the unread tail zero. Actor classes come from the next
`0x00CC` of the same actor in the capture, which closes the actor's
[rebuild transaction](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/client-architecture.md#the-per-actor-rebuild-transaction-s2c-0x00ca-opens-only-0x00cc-closes-it).

| `0x00D8` selector | Instance numbers | Actor classes |
|---:|---|---|
| 321 | 2941 to 2948 | `DoorStandard` |
| 321 | 3294 | `MapObjShipPort` |
| 391 | 2 | `MapObjShipPort` |
| 303 | 10405 | `MapObjStandard` |

There are 15 `0x00D8` records, none with selector 202, so each takes the 10999
appearance write. The 9 `0x00D9` records carry the names `show`, `end0`, `stt0`,
`spin` and `spot`. All end in an alphanumeric byte, so none takes the scene record `0x29`
branch.

## Not established

- The selector values that resolve in a given region beyond those above.
- Whether an installed unit tree group has a three-byte name that this branch
  could switch.
- Whether retail sent a name with a non-alphanumeric fourth byte.
- The visual result of the appearance write on a bound actor.
