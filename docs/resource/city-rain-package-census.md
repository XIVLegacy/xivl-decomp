# Three-city rain package census

The Limsa Lominsa, Gridania and Ul'dah weather 8007 payloads each carry one
`vfx_cam_rain` effect with the same shape. Its Vins, Leaf, Veff, model and
texture files match the Limsa files byte for byte except for 6-byte alias
strings and a region token inside path strings (a 3-byte run plus a separate 1-byte run). The three payloads place
the effect with the same zero Weather position and identity fallback. Only the
object offsets inside the payloads differ.

The [Limsa rain presentation](limsa-rain-presentation.md) traces the native
consumers of the Limsa files. This census compares the other two cities'
files with them. It makes no native observation of its own.

## Inputs and method

The selected payloads are `data/29/D9/00/13.DAT` (113,024 bytes), `data/29/B0/00/13.DAT`
(118,240 bytes) and `data/61/5A/00/14.DAT` (139,392 bytes) of the supplied stock install.
The [three-city selection finding](../net/city-weather-selection.md#selected-rows-and-conditional-queue-records)
owns their region and weather ID selection and the
[authored weather catalog](city-weather-catalog.md) owns their SHA-256 pins.
Python `struct` and `hashlib` read the typed `MapLayoutResourceData` object
list. A byte-by-byte comparison of equal-length files located every difference
between the three copies of each effect file.

## Object offsets

STATIC for the layout format, MEASURED for the values. Offsets are
payload-relative object offsets of the typed object list.

| Payload | `vfx_cam_rain` definition | `cbind_rain` instance | Instance property target | `wtr_rain` LaySettings |
| --- | --- | --- | --- | --- |
| `0x29D90013` (101) | `0x83A0` | `0x5D80` | `0x83F0` | `0x3A40` |
| `0x29B00013` (103) | `0x8300` | `0x5D30` | `0x8350` | `0x3B60` |
| `0x615A0014` (104) | `0x87C8` | `0x5FB0` | `0x8818` | `0x3AF0` |

In all three payloads the instance base is the definition, the dword at property
target `+4` is the group key `0x00460000`, and the definition's three aliases
resolve through its own empty-tag marker row to one Vins, one Leaf and one Veff.
Each payload has one LaySettings object, named `wtr_rain`, whose translation is
`(0, 0, 0)`. Each instance has translation `(0, 0, 0)`, rotation `(0, 0, 0, 0)`
and scale `(1, 1, 1, 0)`.

## Effect files

MEASURED. Each city's files have the same length as Limsa's.

| Role | Limsa | Gridania | Ul'dah | Length |
| --- | --- | --- | --- | ---: |
| Vins | `0x898C0011` | `0x5D200010` | `0x8985000F` | 1,632 |
| Leaf | `0x898B0002` | `0x5D1F0007` | `0x89860000` | 825 |
| Veff | `0x898D0054` | `0x5D210062` | `0x89840031` | 9,616 |
| Model | `0x898A0085` | `0x5D1E0082` | `0x89870033` | 11,324 |
| Texture | `0x89890052` | `0x61A9003E` | `0x89880037` | 87,652 |

The SHA-256 of each file differs between the cities, because of the strings
below.

| Limsa SHA-256 | Role |
| --- | --- |
| `580745b2418f669b91455a25042f8a57358b0c5d4bafafbbdc427c30bf3dab8b` | Vins |
| `0931f617fc22650f27848fe048e29cf2cc2ace9cc6fcba39d227a967fa600f3c` | Leaf |
| `d71826ba3098594b97ddca10724a46d47eaedae68164052643733fded2cacfbc` | Veff |
| `a9dd1cfbf65fa27de81f6fd03ad16f9b2531177c33ef39e6fdc8e22cc870621e` | Model |
| `9afe04c1d4d834fc1c7cf5988f5afcdceb8e9a2e09c21f94002b2b7dc6f5d582` | Texture |

| Gridania SHA-256 | Role |
| --- | --- |
| `db00ba93389ae8d9c51a635920bc73aadb18b833f1b30bb8a86cb1e8a8fe1819` | Vins |
| `bdbb05b951ca8eafb71d4b00136ec8f34a49fedba9a441def636e2fbd269f344` | Leaf |
| `abbbdac661f5d7f4361fa1e93a0b5eb349ac5110324fc005525593ca447dbbdc` | Veff |
| `b52bc48df9c0d465d6711f62e5165fb3b92799aa1a03d36b52ecf97b7d2cdbf0` | Model |
| `293339b90422efe5350803ecfe30da8f6a7caacb8a185dc319c85636bf902af7` | Texture |

| Ul'dah SHA-256 | Role |
| --- | --- |
| `f16e3f03658e24b58122a929426b46dd6bd10548cd4ab49d170252e69573e0ac` | Vins |
| `12c417329f82c3ce4883aa0cd2b0a35b0da36ab7f756836def05ba2fb1e006c3` | Leaf |
| `221d34c7104e269ee0e4aa6fbe28bc06d8ff71712eb9805e326441561bb516c3` | Veff |
| `86f023aad35e147baaa32c9020254f00f610d1299539f25b1496a15ce53ae38f` | Model |
| `23368de1feab681de4f2ffcf40796b3f571d25c9cdc0b19845fa9a26abf495f5` | Texture |

## Differing bytes

MEASURED. Every differing byte is a printable ASCII byte of one of two kinds
of run.

- A 6-byte alias such as `1ipGk6`, `46Mc9q` and `4dQUoZ` at the front of a
  resource name (`leafinst`, `cam_rain`, `rain_clou`, `rain0001s`). The Vins
  differs at file `0x2A8`, `0x344`, `0x394`, `0x3E4` and `0x434`, the Leaf at
  `0x210` and `0x2A4`, the Veff at `0xCE4`, `0xDEC`, `0xE04` and `0x23C0`, the
  model at `0xA0`, `0xFC` and `0x29C`, and the texture at `0x6C`.
- The region token `sea`, `fst` or `wil` of a `\public\sea_s0\wtr` path. A
  3-byte run differs at Leaf `0x1BE` and Veff `0x73C`, and a separate 1-byte
  run (the suffix) at Leaf `0x1C2` and Veff `0x740`.

The differing bytes of the Veff at `0x23C0` are the model alias inside the kind-1
record at file `0x23B8`. The record's header, the graph records, polynomial
coefficients, link, control and parameter tables, hint records and the RainFilter
control and parameter block at file `0x2510` the Limsa trace reads are identical
in all three cities, as are the model's packed positions and the texture's pixel
data.

## Boundary

The file comparison above is MEASURED. Applying the Limsa trace to the Gridania
and Ul'dah rain behavior needs these joins, none of them proved.

1. INFERRED. The native consumers of the Limsa files read the alias and path
   strings only as lookup keys of the layout's own resource table. The Limsa
   trace resolves the Limsa strings by matching a name to a row of the
   payload's own table. That no native consumer reads these strings for a
   behavior is assumed.
2. Unproved. The stored dword of the selected child rows, preserved by the
   [selection finding](../net/city-weather-selection.md#selected-rows-and-conditional-queue-records),
   is `0x2` for region 101 and `0x102` for regions 103 and 104. The selection
   helpers traced for that finding read the weather ID, type and resource key
   of a child. No reader of the dword is traced anywhere in the weather queue
   path, so that it has no consumer there is assumed.
3. Unproved. The [queue finding](../net/weather-transition-runtime.md) retires
   the oldest queue record after the weather fraction reaches 1 and does not
   establish an initial key source. Whether any of the three queues starts with
   a clear-weather resource ahead of the rain is untraced. The count of records
   ahead of the rain sets how many blend steps pass before a later weather
   retires it, so a lifetime observed for one region transfers to another only
   if the queues start alike.

This page does not establish that rain renders in either city, the weather
fraction, which weather an area can show, the Glare or DrawEnv inputs of the
two zones, the cloud effect `vfx_cloud` (a separate definition with its own
Leaf and Veff), or any model-based rain particle beyond the streaks.

## Reproduction

Read the three payloads, walk the typed object list from the scene offset in the
`MapLayoutResourceData` header, and collect the `LaySettings`, `Instance` and
`Vfx` objects by name. Resolve the definition's three aliases through the
payload's resource table as the
[layout dependency rule](limsa-rain-presentation.md#state-5-vfx-activation-and-qix-group-request)
describes, read the five files and compare each pair of equal-length files
byte by byte. Group the differing offsets into runs and read the bytes before
each run.
