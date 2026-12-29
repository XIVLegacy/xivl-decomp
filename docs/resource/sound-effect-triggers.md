# Sound effect triggers

The client plays sound effects from a small set of call sites that this page
traces. The UI path
turns a markup `SoundPlayerAction` into a file number, holds one pending
request per frame and plays it once through a 22 entry category table. Other
entry functions play resource IDs that come from literals, per-actor tables,
cutscene clips or footstep arithmetic. One of them is fed by a drained actor
result record, so a server packet can end in a sound effect. The one
packet-carried sound selector that reaches a play directly is the music song ID
of [the music page](music-song-table.md). No direct call path from the
receive dispatcher reaches an effect entry.

The numeric path form of a resource ID depends on the same formatter byte
that [the music page](music-song-table.md#formatter-mode) leaves INFERRED. The
paths below use the numeric form `data/BB/BB/BB/BB.DAT`.

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| `SoundPlayerAction` has `FileNumber`, `Index`, `Volume` and `Priority` with defaults 0, 0, 1.0 and 0 | STATIC | [SoundPlayerAction](#soundplayeraction) |
| Running the action calls interface slot 10 with five arguments including the vector (0, 0, 0, 1) | STATIC | [SoundPlayerAction](#soundplayeraction) |
| The interface global is read only by one getter | STATIC | [SoundPlayerAction](#soundplayeraction) |
| Slot 10 keeps a request when its priority is at least the held priority | STATIC | [Pending request](#pending-request) |
| The cell starts at file number -1 and priority 0 | STATIC | [Pending request](#pending-request) |
| The frame update plays a pending file number, then clears it to -1 and the priority to 0 | STATIC | [Pending request](#pending-request) |
| A pending -1 skips the play and both clears | STATIC | [Pending request](#pending-request) |
| The frame update runs once per Rapture update and reads only the file number and the volume | STATIC | [Pending request](#pending-request) |
| The file number splits as an unsigned divide by 10000 into category and index | STATIC | [Number split](#number-split-and-category-table) |
| The category table holds 22 bases and is indexed with no bound check | STATIC | [Number split](#number-split-and-category-table) |
| A volume at or below zero first calls module slot 8 | STATIC | [Number split](#number-split-and-category-table) |
| The play is module slot 4 on the shared request object | STATIC | [Number split](#number-split-and-category-table) |
| The module keeps three request objects. The entry functions address the third, and not every effect play uses it | STATIC | [Number split](#number-split-and-category-table) |
| The installation banks hold 83, 110, 425, 18 times 55 and 1 files | OBSERVED | [Installation banks](#installation-banks) |
| Decoded markup holds 1012 actions in 200 template files with file numbers 1 through 82 | OBSERVED | [Markup census](#markup-census) |
| The four ordinary localized standard Title Buttons select a template whose Button Click action requests file number 51 | OBSERVED | [Localized Title button sounds](#localized-title-button-sounds) |
| The desktop root template maps six commands to file numbers 9, 8, 7, 6, 41 and 2 | OBSERVED | [Desktop root sounds](#desktop-root-sounds) |
| The containers of file numbers 2, 6, 7, 8, 9, 41, 42 and 59 hold one stream each, no loop region and bus byte 4 | OBSERVED | [Desktop root sounds](#desktop-root-sounds) |
| Two driver texts differ only in the VOICE bus number and the mode value picks one | STATIC | [Driver configuration](#driver-configuration) |
| The number on a `BUS` line is the input limit of that bus, and bus N is the Nth line | STATIC | [Driver configuration](#driver-configuration) |
| The driver reads the byte at `+1` of a sound entry as its one-based bus | STATIC | [Bus of a container](#bus-of-a-container) |
| OLD installs curve mode 3. The track scalar uses its bounded identity branch, and selected layout voices request a separate interpolation | STATIC | [Driver volume curve](#driver-volume-curve) |
| Eight entry functions play sounds and their direct call and jump sites are enumerated by a rel32 scan | STATIC | [Entry points](#entry-points-and-callers) |
| The role of each caller | INFERRED | [Entry points](#entry-points-and-callers) |
| A drained result entry with message ID `0x846E` or `0x8475` plays category 0 index 55 or 56 when it passes the selector filter | STATIC | [Server-driven sound](#server-driven-sound) |
| The drained records come from Map clientbound packets | INFERRED | [Server-driven sound](#server-driven-sound) |
| No direct call path from the receive dispatcher reaches an entry function | NOT FOUND | [Reachability](#reachability) |
| Character creation previews play from two tables of voice banks | STATIC | [Creation voice samples](#creation-voice-samples) |
| The meaning of the creation keys | INFERRED | [Creation voice samples](#creation-voice-samples) |
| An in-world voice trigger and a voice ID to category rule | UNPROVED | [Creation voice samples](#creation-voice-samples) |
| A selection change on the Voice window plays the resource at group `6g + p`, with `g` the tribe table group of the row and `p` the position of the value in the cell 10 list | STATIC | [Voice sample row choice](#voice-sample-row-choice) |
| Command 7 with mode 5 and slot 0 stores slot 0 in the mode 5 slot cell (`0x006AAC2F`) and command 0x20 (`0x006AE910`) alternates it, and slot 14 queues command 0x20 for no window id 1 selection change while slot 15 queues it for id 1 on Click or cancel | STATIC | [Voice sample row choice](#voice-sample-row-choice) |
| The slot 0 actor exists when command 7 is read | INFERRED | [Voice sample row choice](#voice-sample-row-choice) |
| The byte at menu `+0x1B8` is 0 from the constructor chain and slot 6 and only Voice slot 15 sets it, so slot 14 passes that test before the first Click or cancel | STATIC | [Voice sample row choice](#voice-sample-row-choice) |
| Group 9 belongs to tribe record 2 only and its position 3 reads resource `0x000189E6` | STATIC | [Voice sample row choice](#voice-sample-row-choice) |
| The resource `0x000189E6` has no file in the retained installation | OBSERVED | [Voice sample row choice](#voice-sample-row-choice) |
| The row is the tribe key less one | INFERRED | [Voice sample row choice](#voice-sample-row-choice) |
| Module slot 7 with bus 3 stops the sounds of the voice bus | INFERRED | [Voice sample row choice](#voice-sample-row-choice) |
| No consumer of category 2 or category 21 | NOT FOUND | [Number split](#number-split-and-category-table) |
| The footstep entry composes two IDs from nine arguments | STATIC | [Footsteps](#footsteps) |
| The footstep entry plays only when an interlocked flag at `0x0132F3CC` reads 1 | STATIC | [Footsteps](#footsteps) |
| The writers of that flag after its initializer | UNPROVED | [Footsteps](#footsteps) |
| The first logo request is at volume 0.0. The second logo request and the location pick request are at 1.0 | STATIC | [Volumes](#volumes) |
| The Limsa Lominsa, Gridania and Ul'dah location rows request category 0 indexes 15, 14 and 16, and a negative row tag reaches no play | STATIC | [Location rows](#location-rows) |
| The `LocationPhase` destructor releases the phase request object with 500 | STATIC | [Location request release](#location-request-release) |
| A caller of the second release routine `0x00860050` | NOT FOUND | [Location request release](#location-request-release) |
| The route from a pick to the next screen releases nothing, and a play on a cached resource overwrites the held handle with no release | STATIC | [Location request release](#location-request-release) |
| Whether the phase is deleted elsewhere, and the unit of 500 | UNPROVED | [Location request release](#location-request-release) |
| A later cached play can end an earlier sound through a nonzero rule record of the new sound or past the input limit of its bus | STATIC | [Overlapping plays](#overlapping-plays) |
| Another route from a later cached play to the end of an earlier sound | NOT FOUND | [Overlapping plays](#overlapping-plays) |
| The three location containers are on bus 4 and their rule records are zero at `+2` | OBSERVED | [Overlapping plays](#overlapping-plays) |
| A bus past its input limit ends its oldest sound of the lowest priority | STATIC | [Voice limits](sound-playback-rules.md#voice-limits) |

STATIC means read from instructions or data in the pinned executable.
OBSERVED means measured on the retained installation. INFERRED means the
evidence is consistent with the claim and does not close it. UNPROVED means no
evidence addresses it. NOT FOUND means the named bodies or sources were read
and hold no such behavior.

## Binary and method

The executable is `ffxivgame.exe`, 15,996,808 bytes, image base `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All executable addresses are VAs. Disassembly listings from ghidra-cli 12.1.4
and Capstone 5.0.7 over the pinned bytes were treated as leads. The sequences,
tables and strings cited here are the `staticChecks` rows of
[`config/sound_effect_triggers.json`](../../config/sound_effect_triggers.json),
and `tools/verify_sound_effect_triggers.py --exe` compares each one with the
pinned bytes. The installation figures come from `--install`, which reads
existence and the first eight bytes of each bank file. The markup census comes
from `--install` with `--xivl`, which decodes every `client/sqwt` file that
begins with `SQEX` through `xivl extract-resource --as sqwt` (xivl-cli 0.1.0,
[SQEX format](https://github.com/XIVLegacy/xivl-tools/blob/fd4c97d89eab3bbbf657021297e3d78156c63319/docs/formats/sqex.md))
and counts elements in the decoded text. No decoded markup is stored. The
call site lists scan every `E8` and `E9` opcode in the code section for a rel32
target. The Ghidra export has no function bounds for some code, so a list from
its cross-references alone can miss callers.

## SoundPlayerAction

The Sqwt action type `Sqwt::Controls::SoundPlayerAction` has the vtable
`0x0107D8D0`. Its constructor `0x009B33F0` builds four properties, and the
property names are plain strings.

| Property | Name VA | Field | Type | Default |
| --- | --- | --- | --- | --- |
| `FileNumber` | `0x0107D838` | `+0x44` | dword | 0 |
| `Index` | `0x0107D844` | `+0x4C` | dword | 0 |
| `Volume` | `0x0107D84C` | `+0x54` | float | 1.0 |
| `Priority` | `0x0107D854` | `+0x5C` | byte | 0 |

Vtable slot 2 is the run method `0x009B3060`. It calls the getter `0x00974220`
and, for a non-null interface, builds the vector (0, 0, 0, 1) with
`0x009868B0` and calls interface vtable `+0x28` (slot 10). The five arguments
are `FileNumber`, `Index`, `Volume`, the vector and `Priority`. The interface is
the global `0x0135C2AC`. An executable-section scan finds four sites for that
address. The base constructor `0x009741F0` stores it, two destructors clear it
and the getter reads it. The getter is the only reader.

Slot 3 of the action, `0x009B30F0`, calls interface slot 11 with `FileNumber`.
The target `0x00548560` is a bare `ret 4` that pops one stack argument, so slot 3
reaches no sound call.

## Pending request

The interface class is `Application::Main::SqwtInterface::RaptureSqwtInterface`
with the 24 slot vtable `0x00FA2D8C`. Slot 10 is `0x0054B070` and keeps one
pending request in the object.

| Offset | Content | Initial value |
| --- | --- | --- |
| `+0x1C` | RaptureSoundModule pointer | set by the constructor argument |
| `+0x30C` | file number | -1 |
| `+0x310` | index | 0 |
| `+0x314` | volume | 0.0 |
| `+0x31C` | vector, four floats | (0, 0, 0, 1) |
| `+0x32C` | priority byte | 0 |

The initial values come from the constructor `0x0054E190`. Slot 10 compares the
new priority with the held byte as unsigned values and returns at once when
the new one is lower. Otherwise it stores all five arguments. A request
therefore replaces the held one when its priority is at least the held
priority, and an empty cell counts as priority 0.

The frame update `0x005527A0` reads the file number at `+0x30C`. When the value
is -1 it skips the rest. Otherwise it passes the file number and the volume at
`+0x314` to `0x004BBB00` on the module, stores -1 in the file number and 0 in
the priority. The update reads no other pending field. A request that carries
file number -1 stays in the cell and holds its priority across updates until
a request of at least that priority replaces it.

`Application::Rapture` slot 1, `0x004B3C50`, calls `0x004DAA10` at `0x004B3DD4`.
That method loads the interface from `+0x17D54` and calls the frame update at
`0x004DAB33`. The frame update therefore runs once per Rapture update. The
index and the vector are stored and nothing in the frame update reads them.

## Number split and category table

`0x004BBB00` divides the file number by 10000 as an unsigned value. The
multiplier is `0xD1B71759` with a shift of 13. It passes the quotient as the
category, the remainder as the index and the volume to `0x004B7470`.
`0x004B7470` reads the base from the table at `0x00F8D700` with no bound
check, adds the index and plays the sum.

| Category | Base | Files on the installation | Indexes | Traced consumers |
| --- | --- | ---: | --- | --- |
| 0 | `0x035B0000` | 83 | 0 through 82 | markup file numbers, literal IDs, file number 59 |
| 1 | `0x07FE0000` | 110 | 0 through 109 | music, see [the music page](music-song-table.md) |
| 2 | `0x07FD0000` | 425 | 0 through 463 with gaps | none |
| 3 through 20 | `0x5B2D0000` plus `0x10000` per category | 55 each | 0 through 54 | creation voice samples |
| 21 | `0x8A0A0000` | 1 | 0 | none |

The dword after the table is `0x4B189680` and is not a table entry. A file
number of 220000 or more reads past the table. A negative file number other
than -1 divides as a large unsigned value and does the same.

A scan of the code section for each of the 19 bases of categories 2 through 20
finds no immediate. Three byte matches for the bases of categories 18 and 19
straddle instruction boundaries. They are the zero displacement bytes of the
branches at `0x0049F00D`, `0x00431999` and `0x00CB637A` followed by a compare
opcode and the byte `0x5B`. Category 21 has a function, `0x004B7500`, that adds an index to
`0x8A0A0000`, and no code or data reference to that function exists in the
Ghidra export. No consumer of category 2 or category 21 was found.

When the volume is above zero `0x004B7470` skips its first module call. A
volume at or below zero calls module vtable `+0x20` (slot 8, `0x00442050`)
with the resource ID first. That method searches the module cache map at
module `+0x18` and allocates a `0x28` byte object when the ID is absent. The
remainder of the method was not read.

The play itself is module vtable `+0x10` (slot 4, `0x00441DC0`, the request
method of [the music page](music-song-table.md#request-path)). The seven
arguments are the shared request object `0x0132F3B4`, the resource ID, the
volume, 0, the vector (0, 0, 0, 1), 1.0 and 0. The module is the application
object plus `0x928`, returned by `0x004D7500`.

The module setup `0x004B7340` builds three request objects at `0x0132F384` with
a stride of `0x18`. The music request `0x004B7650` addresses the array at
`0x004B766B` as `0x0132F384` plus `0x18` times a selector read from
`0x0132F32C`. The [entry functions](#entry-points-and-callers) and the logo menu
method address index 2, which is `0x0132F3B4`, directly or through the category
play, so a play on it does not share a request object with the music slots. Not
every effect play uses that object. The clip play can select
[other request objects](cut-scheduler-clip-payloads-ranks-14-22.md#rapturesoundclip),
`LocationPhase` slot 20 plays through the object at its own `+0x380`
([volumes](#volumes)) and the creation list menu plays through three objects of
its own ([creation voice samples](#creation-voice-samples)).

## Installation banks

The retained installation holds 1609 files across the 22 categories. All files
of categories 0, 2 and 3 through 21 and 109 of the 110 files of category 1
begin with `SEDBSSCF`. The empty file is category 1 index 0. The directories
`data/03/5B`, `data/07/FD`, `data/07/FE`, `data/5B/2D` through `data/5B/3E`
and `data/8A/0A` hold 83, 425, 110, 990 and 1 files, which are exactly the
category files, so no other file shares those directories.

## Markup census

Decoding every `SQEX` file under `client/sqwt` gives 1155 files, of which 482
are templates. The `SoundPlayerAction` element occurs 1012 times in 200 of the
templates and in no other file.

| Measure | Value |
| --- | ---: |
| Distinct `FileNumber` values | 61 |
| Smallest and largest value | 1 and 82 |
| Elements with an `Index` attribute | 0 |
| Elements with a `Volume` attribute | 2 |
| Elements with a `Priority` attribute | 5 |
| Elements under an `EventTrigger` | 616 |
| Elements under a `CommandTrigger` | 395 |
| Elements under neither | 1 |
| Elements under a command that starts with `UILuaCommands.SoundPlay` | 24 |

The two `Volume` attributes carry the value 100 on file number 38 and the
client unit is not established. Every `Priority` attribute is 1. The most used
file numbers are 3 with 262 elements, 22 with 144, 1 with 119, 4 with 95, 18
with 90 and 17 with 70. Every file number lies in category 0, and the
installation holds category 0 index 1 through 82, so each markup action names
an existing file. The full count table is in the manifest.

The tracked
[PlayerParameter structure](https://github.com/XIVLegacy/xivl-client-data/blob/f9326afc4830e0ce9f744b47b8f966f99be0ed6e/docs/sqwt-player-parameter-structure.md)
records one template that uses file number 3 for `MouseEnter` and
`GotKeyboardFocus`, 4 for `Click` and `ApplicationCommands.Operate` and 1 for
`UILuaCommands.Cancel`. The census generalizes that shape. The ActionMenu page
commands below give a separate instance of a script-driven sound request.

### Localized Title button sounds

OBSERVED. The installed standard `system/bootup/TitlePhase.en.form` names
`system/bootup/TitlePhase.en.tpl` at decoded line 5. Its `Button_Start`,
`Button_Movie`, `Button_Credit` and `Button_Exit`, in that order at lines
19-22, each explicitly select `ControlTemplate_SE`, `SqwtStyle=BTN_title`
and `Anchor=None`. The template key at line 25 targets Button. Its sound-bearing triggers are:

| Kind | Event or command | SourceType | FileNumber |
| --- | --- | --- | ---: |
| EventTrigger | MouseEnter | Button | 3 |
| EventTrigger | GotAnchor | Button | 3 |
| EventTrigger | Click | Button | 51 |
| CommandTrigger | ApplicationCommands.Operate | Button | 51 |
| CommandTrigger | UILuaCommands.Cancel | Omitted | 1 |

The Click trigger at lines 82-84 contains only its SoundPlayerAction. Each
listed action declares only FileNumber, so the native
[defaults](#soundplayeraction) supply Index 0, Volume 1.0 and Priority 0.
The focus cue belongs to GotAnchor. Physical delivery of Click, Operate
and Cancel requires the corresponding runtime route.

The Japanese, German and French standard forms select their own matching
localized templates and the same four Button attributes. All four templates
have the exact sound rows above and a Click trigger containing only the
sound action. The English, German and French decoded template bodies have
the same SHA-256. The authenticated SQEX carriers are below, with paths
relative to `client/sqwt/system/bootup`.

| Carrier | Bytes | SHA-256 |
| --- | ---: | --- |
| TitlePhase.ja.form | 4888 | b60f24ae75f96eee2f1e4ad6de665d7ce048f203799760dd429a237a08247f87 |
| TitlePhase.en.form | 4888 | 952a6f918eacb11419e81417d73f0c3a019e001a2aae675201f77762c7f75f17 |
| TitlePhase.de.form | 4888 | eac4585e7f9a96aedb1bf9b7d08b05424e832750f6fc0ffff5c1051f8dcdc8b2 |
| TitlePhase.fr.form | 4888 | 322880082acbef0409751c85222b628abc6be3a3f154e3b8c5030eaf1ed9e5cf |
| TitlePhase.ja.tpl | 7195 | 3eb2d7a85f96517dbe42e3105d743b46205b9ac0ee3654dfa05e744f044fb390 |
| TitlePhase.en.tpl | 7241 | ddcd6447c9f4d801dbc32aae2d8fe6760a0de2f5613cb898f985c638ad6750dd |
| TitlePhase.de.tpl | 7241 | fa8754b0f3b4da8c9191bb4355ca6af5d23a68ae4119bc82b1e25409adce2f64 |
| TitlePhase.fr.tpl | 7241 | 81f32ea15deb54a52278ced54a89ccca217462f663bafff5827bfd8009d8bdd4 |

The English decoded form is 4880 bytes, SHA-256
`5f99103e6d82c365e2dde2fed2ae8d2f99cb1fcae6123128561dbb80817ed699`.
Its decoded template is 7233 bytes, SHA-256
`9d5edb63d710d30b70b57e0b31f0a362fa277bc4a975860a0841c36bab321993`.
File number 51 selects category 0 index 51 and resource `0x035B0033` by the
[number split](#number-split-and-category-table). The numeric-path install
file `data/03/5B/00/33.DAT` is 117600 bytes, SHA-256
`d9d0bb5678f7ddde58ec44518d34099046a3b5b89687155c26148d9ae7165205`,
and has the SEDBSSCF signature. The formatter-mode qualification above still
applies.

STATIC. The [Title owner](bootup-phase-owners.md#title-screen) independently
finds these four names and registers Click handlers. For Start, slot 4 at
`0x010533BC` selects `0x00886900`, the name push is `0x0088694A`, and
`0x0088727D` pushes Click descriptor `0x0135E624`. The initializer
`0x00F25EB0` uses the Click name at `0x01075FD4`. Ghidra CLI instruction
reads were compared with the pinned PE section mapping for this join.
A Click admitted to the selected template can therefore request 51 through
the nonnull interface and [pending request](#pending-request) path. Equal
priority replacement still applies. This establishes a conditional sound
request, with current attachment, physical delivery, callback order, update
timing and audible playback awaiting observation.

The unlocalized `TitlePhase.tpl` is a separate 1783-byte carrier, SHA-256
`4ab02bdc2bed7321b832291807fcac1028774d3a30fb56a98b72973d63804422`.
The localized sound template is declared in the four files above. The checked
`system/bootup/CharacterSelectionPhase.form` (2507 bytes, SHA-256
`94a4f819381de4b20ebb77b2e3fad4d7f2cf2370a9ab3c19940cdacc31996698`)
Buttons name BTN_basis with no local Template. Its
`system/common/default.style` entry supplies Frame skin properties.
Character-select effective Button templates, their sound triggers and the SD
Title variant require separate traces.

Reproduce by checking the carrier digests, then use the SQEX decode method
of `tools/census_sqwt_tab_scroll_text.py` with the published
[Blowfish decoder](https://github.com/XIVLegacy/xivl-tools/blob/7f87e51fd3603b254f986f01a2c6297df37d0ee3/tools/blowfish.py).
Parse the decoded documents in memory, resolve each explicit Template key
through the form dictionary Source, and compare trigger kind, SourceType,
event or command and the complete sound-action attributes. Check that the
Click trigger has no sibling action. Changing the selected key or using the
unlocalized template fails this exact profile.

### Desktop root sounds

MEASURED. The root of `client/sqwt/common/Desktop.form` (2444 bytes, SHA-256
`c1c55278e57ea5cd557bc14e26fb751ab2bd1d77d637f5e250bd46529186a24e`) is a
`DesktopWindow` named `Window_Desktop`, and its template is the resource
`SoundEffectData` of `client/sqwt/common/Desktop.tpl` (1125 bytes, SHA-256
`4fa48cf4a82e7804b34b7664aa28e8fb11884a4ae1b7be234027e95775dcc7ee`, decoded
1117 bytes, SHA-256
`9c3190eecf730374c758a62a29c94367b0e58bff7dbda2ee329cc469f6796987`). The
template holds six `CommandTrigger` elements with one `SoundPlayerAction` each,
none with `Volume` or `Priority`.

| Command | `FileNumber` |
| --- | ---: |
| `UILuaCommands.PlayTargetChanged` | 8 |
| `UILuaCommands.PlayTargetDecided` | 7 |
| `UILuaCommands.PlayTargetCancel` | 6 |
| `UILuaCommands.ExecuteCommandError` | 41 |
| `RaptureCommands.LockTarget` | 9 |
| `RaptureCommands.Chat` | 2 |

MEASURED. The same directory also holds `Desktop.sd.form` (992 bytes, SHA-256
`341bf18ad77197bf3dc632820f598bc8fa2d247197cf4d5199ea0626e65047b9`) and
`Desktop.sd.tpl` (985 bytes, SHA-256
`09cc0bdf8b2ef8cdd0ae412bd8310e4303cbdd4dc1b2dc70c1367a2fafc4fa28`). The
`.sd` template holds the same triggers without
`UILuaCommands.ExecuteCommandError`, five in all. The `.sd` form names
`common/Desktop.tpl` as its dictionary source. What selects the `.sd` files is
not established here.

The script methods that send the four `UILuaCommands` names are recorded in
`xivl-client-scripts:docs/desktop-target-command-sounds.md`. The
[ActionMenu template](action-menu-timer-icon-style.md#inputs-and-method) maps
`UILuaCommands.ExecuteCommand` to file number 42 and carries its own
`ExecuteCommandError` trigger for 41. The refused target cycle plays number 59
without an action, through the number play
([handler fallbacks](../net/target-cycle-and-pick.md#handler-fallbacks)).

MEASURED. Each container below is `data/03/5B/00/XX.DAT` with `XX` the number
in hexadecimal. All eight hold one stream of codec 12 with loop start and loop
end 0, and the byte at `+1` of the first sound entry is 4.

| Number | Bytes | Channels | SHA-256 |
| ---: | ---: | ---: | --- |
| 2 | 15890 | 1 | `b64ea6f14b753429f648e7ac59dac286f7d6e0d58ef9ef3262e767e809feff0a` |
| 6 | 16660 | 1 | `88036030d8cf9bb00af4c5550e9e0f97fbd0151174d0d4d9ee32328589c01355` |
| 7 | 67776 | 2 | `818eb9356a4f25b772d5c3d887a7a73cd4ee485618ffb25191520c1a4272a960` |
| 8 | 6370 | 1 | `87821de03e05cd9cdf919d5f655f176757d02e4b003e369176624d283213acf6` |
| 9 | 13930 | 1 | `c7d4ce7e7cc0a216e38b7a99ed0b12cf2bdb1d646ef778a18ed5877145954936` |
| 41 | 16450 | 1 | `123ed60fb2b498302ce3d2bb3a9ddc42e64365a5e6288b9287e7118b407e0b89` |
| 42 | 42000 | 2 | `ed8d533a23bdd9bab20376d3bc31e1f87f6cec300bdc76f6ac10acd2b6766014` |
| 59 | 17360 | 1 | `f13574d57bee4f435a35e82ec55e5641ac88cb54e94e41725409951ed993939c` |

### Desktop Chat trigger order

STATIC. The admitted route uses the pinned `ffxivgame.exe`, build
`2012.09.19.0001`, image base `0x00400000`. The addresses below are VAs
from LLVM objdump and original PE table reads. The installed root and
`SoundEffectData` identities are recorded above.

RaptureDesktopWindow input table `0x00F911BC` selects `0x004D71C0` at
`+0x34`. The base slot `0x0091AC80` selects `0x0091ACB0` for
Executed id `0x2A`, via the byte table `0x0091ADDC` entry `0x0D`.
This calls the [Window pass chain](sqwt-window-trigger-order.md#conditional-event-passes)
through `0x00922030`. Executed reaches `0x0091D320` through the
framework base. The event arm calls slot `+0x104`, which selects
`0x004D9D70` on the same RaptureDesktopWindow table. That path calls
`0x0091A170 -> 0x00926320 -> 0x0092D1F0 -> 0x0091D8F0`.
The admitted store call is at `0x0091D915`. The form handler can call
or defer Lua through the
[native bridge](sqwt-command-parameter-consumer.md#event-release-and-pending-replay).

The command event constructor `0x00929100` sets `A+0x10` to
`&A+0x19` and clears the route-stop byte `A+0x17` separately. A matched
`ConsumedCommand` writes `A+0x19` at `0x0091D926`. On normal
unwind, the Style pass precedes the Template pass. The latter checks
`A+0x17` at `0x00938BEB` and invokes the retained template entry at
`0x00938C5E`. The matched `CommandTrigger` at `0x009B11F0` checks
Executed id `0x2A`, command identity and a retained parameter filter
when present. The installed trigger declares no filter. The action walk
at `0x009B1820` can skip on the event flags at `A+0x14/+0x15`.
With admission it calls `0x009B3060` for file number 2. The action
flags and the sound request read no result from the Lua focus calls.

INFERRED. If the root retains the template and the event survives these
gates, a normal Lua refusal does not itself suppress the sound. The
native order is after the store dispatch returns. A deferred Lua handler
can run later. Earlier route handlers, changes to the stop byte from a
nested handler, and reentry or replacement of the template remain
conditions. This trace did not observe a physical chat gesture or sound
output.

### ActionMenu page turns

The [ActionMenu template input record](action-menu-timer-icon-style.md#inputs-and-method)
identifies the carrier and its SQWT extraction and source replay. Python Expat
locates two page CommandTriggers in `ControlTemplate_Label_MenuSlot`.

| Command | Trigger line | First action | Second action |
| --- | ---: | --- | --- |
| `UILuaCommands.ChangePageNext` | 314 | `BeginStoryboard`, 315 | `SoundPlayerAction`, 331 |
| `UILuaCommands.ChangePagePrev` | 333 | `BeginStoryboard`, 334 | `SoundPlayerAction`, 350 |

Each sound action declares `FileNumber` 3 and omits `Index`, `Volume` and
`Priority`. The ordinary command-bar script sends the selected page command
to the outgoing Label. See the
[page-control script record](https://github.com/XIVLegacy/xivl-client-scripts/blob/880a3e742f123b7e0e7c502c8ee1047eb8fed3dd/docs/action-menu-page-controls.md#L67-L97).

LLVM objdump 21.0.0 and PE dispatch cells identify the selected native
order. The markup parser calls the action append slot at `0x00949970`
for BeginStoryboard and at `0x00949B64` for SoundPlayerAction, after the
sound constructor call at `0x00949B47`. CommandTrigger
markup cell `0x0106DAF4` selects `0x0094EB10`, which appends at
`0x0094EB2C`. The sound attribute callback `0x00946BA0` passes action
`+0x18` through the attribute helper call at `0x00946BB5` to the
generic setter at `0x00946A8B`. The `FileNumber`
descriptor `0x01361E80` selects the integer write route for action `+0x44`
at `0x009B3275..0x009B3293`.

CommandTrigger handler `0x009B11F0` checks Executed id `0x2A`, command
identity, and any retained parameter filter before calling the action walk
at `0x009B1256`. The walk can bypass the collection if both event bytes
`+0x14` and `+0x15` are 1 at `0x009B1855..0x009B185F`. After admission,
it applies the per-action flags at `0x009B1957..0x009B1989`. Constructor
calls at `0x0094D76E` and `0x009B341F` supply BeginStoryboard `(1,0)` and
SoundPlayerAction `(0,1)` to action bytes `+0x3C` and `+0x3D`, stored at
`0x009ADD15..0x009ADD18`. The per-action skip at `0x009B1989` requires
both action flags to be 1, so these two pairs each reach virtual `+8`
at `0x009B1996`. With a normally returning Begin and an unchanged action
collection, the call to `0x009AF6F0` precedes the sound call to `0x009B3060`. The
[storyboard completion route](sqwt-keyframe-target-binding.md#observed-page-storyboard-completion-target)
runs through the separate terminal clock path.

With the declared file number admitted and the other
[action defaults](#soundplayeraction) retained, the action requests file
number 3, index 0, volume 1.0 and priority 0. The
[pending request](#pending-request) accepts priority 0 only when the held
priority is 0. Another admitted request can replace it before the update
drains the cell. The [category lookup](#number-split-and-category-table)
maps file number 3 to `0x035B0003`. The installed `data/03/5B/00/03.DAT`
is a 2240-byte SSCF carrier. Live event admission, retention until the drain,
and audible playback remain unresolved.

### Main menu window

MEASURED on the decoded `client/sqwt/widget/MainMenuWidget.tpl`, 13335
bytes, SHA-256
`82a503ee4f4faa7b6b329f4295a1158aa194a1dea530333935093e328902deb2`,
decoded with `xivl extract-resource --materialize-payloads`. The template
`ControlTemplate_Window_Mainmenu` holds seven `SoundPlayerAction` elements,
each the last action of its trigger.

| Trigger | Line | `FileNumber` | `Priority` |
| --- | ---: | ---: | --- |
| `EventTrigger RoutedEvent="Shown" Name="WindowOpen"` | 9 | 11 | 1 |
| `EventTrigger RoutedEvent="Closing" Name="WindowClose"` | 24 | 10 | absent |
| `EventTrigger RoutedEvent="Hiding" Name="WindowHide"` | 39 | 10 | absent |
| `EventTrigger RoutedEvent="MouseEnter" SourceType="Button"` | 78 | 3 | absent |
| `EventTrigger RoutedEvent="GotKeyboardFocus" SourceType="Button"` | 81 | 3 | absent |
| `EventTrigger RoutedEvent="Click" SourceType="Button"` | 84 | 4 | absent |
| `CommandTrigger Command="ApplicationCommands.Operate" SourceType="Button"` | 87 | 4 | absent |

No element declares `Index` or `Volume`. The `Shown` action is one of the
five markup actions with a `Priority` attribute. Under the
[pending request](#pending-request) rule its priority 1 replaces a held
priority 0 request of the same update, and a priority 0 request does not
replace it.

Which control raises `GotKeyboardFocus` when list navigation moves the
focused row was not traced. That a row move plays file number 3 is INFERRED
from the `SourceType="Button"` filter.

## Driver configuration

The sound driver parses a configuration text with the parser `0x00B67B60`. The
keywords start at `0x010AE7BC`. The image holds two texts of 798 bytes each at
`0x00F542A0` and `0x00F545C0`. They differ only in the number on the VOICE bus
line, which is 0 in the first and 5 in the second. The setup function
`0x00402B30` starts the value at the result of `0x004055D0` at `0x00402D3D`,
reads config group 0 key `0x19`, and replaces the value with the key value
minus one when the key value is nonzero. A zero key value keeps the result of
`0x004055D0`, which was not traced. The compares at `0x00403478` and
`0x00403484` store the first text when the value is 4 or 5 and the second
otherwise. What the key holds was not traced.

| Line | Value |
| --- | --- |
| `MAX_SOUND` | 128 |
| `MAX_BUS` | 11 |
| `MAX_REVERB` | 1 |
| `VOLUME_CURVE` | `OLD` |
| `ENABLE_SCD_PRIORITY` | present |
| `STRINGENDO_SETTING` | 8 4 |
| `STRINGENDO_VOLUMES` | 1.0 1.23 1.56 2.0 |
| `STRINGENDO_FADE_TIMES` | 4500 4500 4500 4500 |

| Bus | Number | Mode | Rate | Flag |
| --- | --- | --- | --- | --- |
| `MUSIC` | 3 | 2D | 44100 | OFF |
| `SE` | 20 | 3D | 44100 | ON |
| `VOICE` | 0 or 5 | 3D | 44100 | OFF |
| `System` | 8 | 2D | 44100 | OFF |
| `BG` | 12 | 3D | 44100 | ON |
| `Foot` | 15 | 3D | 44100 | ON |
| `PlacedNPC` | 8 | 3D | 44100 | OFF |
| `StringendoMUSIC` | 2 | 2D | 44100 | OFF |
| `NULL9` | 1 | 2D | 44100 | OFF |
| `NULL10` | 1 | 2D | 44100 | OFF |
| `HQ` | 4 | 2D | 44100 | OFF |

STATIC. The `BUS` branch of the parser keeps the number as the low byte of one
record per line (`0x00B67EC3..0x00B67F49`). The bus setup builds bus N from
record N counted from 1 (`0x00B58033..0x00B58106`), and the bus constructor
`0x00B62CC0` stores the record at bus `+0x08`. The start routine reads that byte
next to the assert text `0 < busCtrl.GetMaxInputs()`
(`0x00B706BE..0x00B706ED`), so the number is the input limit of the bus.
[ENABLE_SCD_PRIORITY](sound-playback-rules.md#enable_scd_priority) records the
effect of the SCD priority switch.

### Bus of a container

No argument of the module request names a bus. The category play and both
footstep plays pass the same seven arguments, and they differ only in the
resource ID, the volume, the position vector and the sixth float
(`0x004B74A0..0x004B74ED`, `0x004B77A9..0x004B77F2`,
`0x004B77F8..0x004B7826`). A bus choice therefore comes from the resource
or from state the request does not carry.

The installed containers carry a byte that takes exactly the nine bus
numbers of the [configured bus gains](#configured-bus-gains) and whose
majority value per bank matches the bank's role: 4 for category 0, 1 for
songs, 3 for the voice banks and 6 for the footstep banks. The census is
recorded in
[Sound container bus byte](https://github.com/XIVLegacy/xivl-client-data/blob/ed860d7658e72c259ac3e3238cfcf29a16623926/docs/sound-container-bus-byte.md).
STATIC. The byte is `+1` of the first sound entry: the bank loader `0x00B77EE0`
takes the entry offset table of a revision 2 or 3 container from file offset
`0x50`. The create path reads that byte as a one-based bus index (`0x00B572A0`)
and the layout sound reads it as its bus list (`0x00B78800`). A container
therefore plays on the bus line its byte names.

## Driver volume curve

STATIC. `llvm-objdump -d` and little-endian PE section reads identify the
following paths in the executable pinned above. The configuration parser
at `0x00B67D95` matches VOLUME_CURVE. The OLD branch
`0x00B67E56..0x00B67E6E` stores 3 at configuration `+0x34`.
`0x00B91967..0x00B9196B` reads it and calls `0x00B90CB0`. The
nonnull SoundDriver at global `0x01367D74` receives the value through
virtual `+0x108`, cell `0x0113D95C -> 0x00B8C710`. The setter
writes driver `+0x08` at `0x00B8C714`. The adjacent getter at
`0x0113D960 -> 0x007143E0` reads it. Diagnostic code at `0x00E38770`
uses the same field for the `volumeCurveType` label.

The scalar helper `0x00B91F00` takes a float, a flag and a selector.
For finite inputs its early branches return 0 at or below 0 and 1 at
or above 1. The constants are at `0x00FB7A64` and `0x00FB7A60`.
Selector zero reads the current mode through `0x00B90D20`, which
returns 1 when the singleton is absent. The jump table at
`0x00B92070` maps mode 3 to `0x00B92067`, returning an interior
input unchanged. This branch does not test the flag.

The track scalar `0x00B6BB70` multiplies two virtual results from
embedded members at `+0xE4` and `+0x54` with the float at
`+0x1CC`. It rounds the product to float32 and passes it to the helper
at `0x00B6BBB8` with selector zero and the flag returned by
`0x00B6B570`. It then multiplies by the float at `+0x1C0` before
returning. One caller at `0x00B6E36B..0x00B6E37A` forwards the
result through a different object's virtual `+0x50`.

The SurfaceSound setup entry `0x00B40840`, primary table
`0x010AB7EC` slot `+0x38`, takes a distinct branch for current
mode 3 or 5 at `0x00B40A64..0x00B40A8A`. It passes voice
`+0x80` to the same helper with explicit selector 2 and flag zero,
then submits the result at `0x00B40A97 -> 0x00B53920`. This
selector interpolates over eleven float32 knots at tenths of the
normalized input. The `0x00B91FCB..0x00B9202C` loads give
ascending values `0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.16, 0.25,
0.40, 0.64, 1`. The path at `0x00B92030..0x00B92066` scales
by double 10 from `0x00F67848`, truncates with `0x009D6600`,
interpolates and stores a float32 result. The mode 3 global default
and this explicit voice gain use different branches. The
[sound configuration container](sound-configuration-container.md) page records
how a bus reaches its output voice.

## Configured bus gains

The game-store change receiver is container interface slot 1,
`0x00F91180 -> 0x004DB800`. The gate at `0x004DB80C..0x004DB834`
checks the game store at receiver+0x16F8C and admits group 3 or the
all-group value -1 to the audio branch. This uses native group/key
indices. The Lua indices and registered limits are listed in
`xivl-client-structs:docs/user-config-store-contract.md`,
"Group 3, Lua group 4".

The audio branch at `0x004DB836..0x004DB98D` reads each volume via
`0x00443E40` with a fallback of 0 and divides it by the double 100.0
at `0x00F55AD0`. The calls to `0x00442430` use these numeric buses.

| Native key | Value | Bus indices |
| ---: | --- | --- |
| 0 | music_volume | 1, 8 |
| 1 | sys_volume | 4 |
| 2 | se_volume | 2, 6, 7, 11 |
| 4 | voice_volume | 3 |
| 5 | env_sound_volume | 5 |

The same branch reads key 3 at `0x004DB91C` and passes its equality
to 1 to receiver+0x484's callback at offset +4. It issues no gain
write for key 3 or 6. This proves the numeric bus writes independently
of the driver text's bus order or any particular effect's bus choice.

`0x00442430` stores the supplied gain in the second float of an
8-byte record indexed by the bus. The publication calls
`0x00B8FF10` for the bus and submits the product of the record's two
floats to `0x00B52600` with a zero-duration argument. The latter
calls `0x00B51B50`, which forwards under the driver lock to
`0x00B57540`. That function resolves a bus through the table at
`0x0136621C` or the master at `0x01366220` and calls its
virtual `+0x0C` with the gain and converted duration. A join from
that virtual target to a particular mixed output remains open.

### Temporary gain and restore

`0x004D6820` skips the operation when argument 2 is zero and its
state byte at +0x4FC is nonzero. An admitted negative gain takes the
branch at `0x004D6845`, clears that byte when argument 2 is nonzero,
and restores all five configured volume groups using the same division
and bus map. A nonnegative gain sets that byte when argument 2 is
nonzero at `0x004D699A`. It writes the supplied gain to buses 2, 6,
7, 11, 3 and 4. It adds buses 5, 1 and 8 only when argument 4 is
exactly 1 at `0x004D6A0D`. Argument 3 is unread in this body.

The loading wrappers call it with (0.0, 0, 0, 0) at
`0x004D7025` and `0x004D7088`. The paired wrappers use
(-1.0, 0, 0, 1) at `0x004D704C` and `0x004D70CC`. The
negative constant is the float at `0x00F62F80`. These callers
leave the state byte unchanged, so a separate nonzero argument 2
operation can block them. Further callers require their own event
and lifecycle evidence.

The no-character transition's `0x004D6A50` first invokes the music
reset, writes 100 to group 3 keys 0, 1, 2, 5 and 4, and then writes
1.0 to the nine corresponding buses. It does not reset the two
other group 3 keys in this function.

## Entry points and callers

Eight functions play sounds through the module. Together with the logo menu
method `0x0056AD40`, which pushes the shared request object itself, they are
the only code that holds the shared request object `0x0132F3B4` apart from the
module setup `0x004B7340` and static initialization. Two further users hold
their own request objects and are described after the tables.

| Entry | VA | Call sites | Owners |
| --- | --- | --- | --- |
| number play | `0x004BBB00` | `0x005527EC`, `0x0085E9FC`, `0x00566073` | the frame update, `AppearancePhase` slot 22, `TargetElement` slot 65 |
| category play | `0x004B7470` | `0x004BBB23` | the number play |
| category 21 play | `0x004B7500` | none | none |
| footstep pair | `0x004B7790` | `0x007D0EA3` | `CharaActor` slot 142, `RaptureFootstepTriggerClip` slot 1 |
| resource wrapper | `0x00567070` | `0x00561A0E`, `0x0056AE94` | `ScreenshotManagerElement` slot 6, `SqexLogoMenu` slot 1 |
| action table play | `0x0084FF50` | `0x0065B271` | actor and clip classes below |
| clip play | `0x007CF100` | eleven sites | sound clips below |
| message sound | `0x005859F0` | `0x0058C395` | the result record drain |

The number play is the only entry that goes through the category table. The
other entries pass a resource ID.

The action table play reads its ID from a per-actor table slot, selected
through a group table at `0x0103F900` plus an index argument. Its callers
reach `RaptureCharaActionSoundClip` slot 1, `CharaActionQue` slot 9 and the
footstep clips through direct calls. The clip play reads the ID from a sound
object and its direct callers are `RaptureSoundClip` slot 2 (sites
`0x0081B378` and `0x0081B3D9`), `RaptureSoundLoadClip` slots 1 and 2, the
helper `0x0081AF60` that slot 2 calls, `RaptureActorSoundClip` slot 1 through
`0x0065C9D0`, `RaptureCharaActionSoundClip` slot 1 through `0x008D5AE0`, the
function `0x0065E100` and the wrapper `0x0060EC70`.

The function `0x0065E100` reads its ID from a table row selected by a field of
its object and has one direct caller, the call at `0x007BE6BB`. That call lies
in code for which the Ghidra export has no function. A rel32 scan walks it up
through `0x007BE450`, `0x007C0E10` and `0x007C2B90` to the call at `0x00667F33`
inside `0x006679C0`, which is also a footstep path. The wrapper `0x0060EC70`
takes five stack arguments, tests the first, calls the clip play at
`0x0060EC97` and returns with `ret 0x14`. It has no rel32 caller and no dword
reference in the image.

A direct-call reverse
closure puts these classes above the clip play: `CharaActionPreLoadQue`,
`CharaActionQue`, `CharaActor`, `CharaVisual`, `CharaActionMotionController`,
`RaptureActorSoundClip`, `RaptureAutoWaveEndClip`, `RaptureCharaActionSoundClip`,
`RaptureFootstepLoopTriggerClip`, `RaptureFootstepTriggerClip`,
`RaptureMotionClip`, `RaptureSoundClip` and `RaptureSoundLoadClip`. The cutscene
scheduler hosts these clips, and
[the embedded scheduler census](bgobj-embedded-schedulers.md#scheduler-graph)
counts 62 `RaptureSoundClip` instances in model-owned schedulers. Where the
clip classes get their ID from clip data was not traced.

Literal category 0 IDs occur at these sites.

| Resource | Index | Site | Owner |
| --- | ---: | --- | --- |
| `0x035B000C` | 12 | `0x0056AD94`, `0x0056AE82` | `SqexLogoMenu` slot 1 |
| `0x035B0031` | 49 | `0x005619FC` | `ScreenshotManagerElement` slot 6 |
| `0x035B0037` | 55 | `0x00585ACE` | message sound |
| `0x035B0038` | 56 | `0x00585A65` | message sound |
| `0x035B000F` | 15 | `0x00865CC2` | `LocationPhase` slot 20, selection 0 |
| `0x035B000E` | 14 | `0x00865CCA` | `LocationPhase` slot 20, selection 1 |
| `0x035B0010` | 16 | `0x00865CD2` | `LocationPhase` slot 20, selection 2 |

File number 59 is a number play and not a literal ID. `TargetElement` slot 65
passes it on one branch of an event handler. A scan of the executable sections
for `0x035B0000` plus a 16-bit value below 10000 finds 25 byte matches, and the
seven IDs above are the push and add immediates. The other matches are parts
of other instructions.

`LocationPhase` slot 20 plays through the request object at its own `+0x380`.
The list menu in [Creation voice samples](#creation-voice-samples) plays
through three request objects of its own. The module getter has 31 call
sites. Eleven functions among them were not traced to a sound play, and they are
listed in the manifest. The bootup phases
`CISLoginPhase`, `PatchPhase`, `TitlePhase` and `CharacterSelectionPhase` call
the music request `0x004B7650`.

## Bootup literal plays

The facts in this section are read from disassembly of the same executable.
They are not `staticChecks` rows.

### Volumes

STATIC. All three sites call module slot 4 with the argument order of the
[number split](#number-split-and-category-table) play, directly or through
`0x00567070`. The third argument is the volume.

| Site | Request object | Volume |
| --- | --- | ---: |
| `0x0056ADA0`, `SqexLogoMenu` slot 1, first update | `0x0132F3B4` | 0.0 |
| `0x0056AE94`, `SqexLogoMenu` slot 1, through `0x00567070` | `0x0132F3B4` | 1.0 |
| `0x00865D2E`, `LocationPhase` slot 20 | phase `+0x380` | 1.0 |

The first logo request is therefore at volume 0.0. The second one runs on the
update that passes the [logo screen](bootup-phase-owners.md#logo-screen)
texture and go test.

### Location rows

STATIC. The shared creation initializer `0x008D6610` looks up the large
Buttons by the format `Button_MenuBig_%d` (`0x010628FC`) with a number that
starts at 1, stores them from phase `+0x260` and writes the number less 1 to
Button `+0x29C` (`0x008D697E..0x008D6986`). It registers the thunk
`0x008D5D90` for `Click`. The thunk passes that tag to slot 20 while phase
byte `+0x218` is zero. `LocationPhase` captions the Button with index `i` from
town record `i`, in Limsa Lominsa, Gridania and Ul'dah order
([row captions](../input/sqwt-creation-menu-pointer.md#standard-locationphase-row-captions-and-installed-icon-cells)).
Slot 20 uses the same tag to pick the index. The three rows therefore request:

| Row | Resource |
| --- | --- |
| Limsa Lominsa | `0x035B000F` |
| Gridania | `0x035B000E` |
| Ul'dah | `0x035B0010` |

A negative tag, which the Previous and Exit Buttons carry, reaches no play
(`0x00865C78..0x00865C7A`).

### Location request release

STATIC. The constructor `0x0085FED0`, slot 20 and the destructor `0x0085FFB0`
address the request object at `+0x380`. The destructor passes it to module
slot 6, the release of the
[music request path](music-song-table.md#request-path), with 500
(`0x0085FFF3..0x0086000E`).

STATIC. The routine `0x00860050` also passes that object to module slot 6 with
500. The image holds no rel32 call or jump to it and no dword equal to its
address, so no caller of it is traced.

STATIC. The route from a pick to the next screen releases nothing. The close
completion `0x00865340` queues the forward selector. The arm `0x006AFF7B` of
the manager switch builds `DecisionPhase` at manager `+0x1C88` and leaves
`LocationPhase` at `+0x1C84`, which the arm for selector `0x16` fills only
while it is null (`0x006AFF0D`). The handler `0x006B11F0` of command `0x18`
calls slot `+0x28` of the phase that the command carries. The
`BootupManager` destructor `0x006B2AC0` deletes the 27 phase slots from
`+0x1C2C` (`0x006B2DAD..0x006B2DCE`).

STATIC. A play on a cached resource, `0x004429D0`, builds a temporary sound
controller and copies its two handle dwords over the request object through
`0x00B527D0`, which calls nothing else. It destroys the temporary through
`0x00B527C0`, which writes the vtable cell and returns, and then starts the
sound through the request object (`0x00443A10`). The path issues no release for
the handle the object held before.

UNPROVED: whether code outside the manager's own routines deletes the phase and
the unit of the release argument 500.

### Overlapping plays

STATIC. A cached module play uses a bank held in memory: the load completion
`0x00443390` of `Component::Sound::SoundCacheSound` registers the file through
`SoundDriver` slot `+0x10` (`0x00E37C70`). On a 2D bus the play makes a layout
`PointSound` (`0x00E39460`, `0x00B31600`), whose update `0x00B4A4A0` asks the
driver for the sound, and `0x00E38E50` creates it. A 3D bus takes the layout call
`0x00B31470` instead, see
[module plays on a 3D bus](sound-playback-rules.md#module-plays-on-a-3d-bus).
The handle that the next play overwrites is two dwords, and the driver gets no
call for it. These routes let a later play end an earlier sound:

- Rule record. `0x00E38E50` takes the record that bits 16 to 31 of the entry
  attribute word select (`0x00B87D70`). It calls the rule routine `0x00B59AB0`,
  which can stop or change other sounds, only when the record byte `+0` and
  the record u16 `+2` are both nonzero (`0x00E38F3A..0x00E38F6D`).
- Input limit at the start. The start routine `0x00B705A0` counts the sounds
  of the bus with the new one. When the count is above the input limit it
  takes a sound of the lowest priority (`0x00B62A40`) and stops it
  (`0x00B706ED..0x00B7074C`).
- Input limit of the layout lists. The layout manager sizes one list per bus to
  the same limit (`0x00B32AA0`) and stops a sound that a full list pushes out
  (`0x00B34030`, `0x00B34C00`).

STATIC. `0x00B5DDC0` refuses the new sound when no sound slot or voice is free
and stops none. Its refusal of a second sound of one bank is on the branch of
bank flag 8, which the stream bank constructor `0x00B78D40` sets. The updates
`0x00B5B1E0` and `0x00B5B130` advance each track from its own state and release
sounds that report their end. An external attribute table can replace the
limits and add rules. The one write of 1 to its enable byte `0x01366228` that
was found is at `0x00B920DB`, and the image holds no rel32 call or jump to that
routine `0x00B92090` and no dword equal to its address.

NOT FOUND: the routines named in this section hold no other route by which a
later cached play ends an earlier sound.

OBSERVED. The containers `0x035B000E`, `0x035B000F` and `0x035B0010` of the
retained installation each hold one sound entry at file offset `0xA0` with one
track, bus 4, priority 220, type 1 and attribute word 0. The rule record of
each, at file offset `0x160`, has 1 at `+0` and 0 at `+2`.

A location sound therefore ends no earlier sound while the `System` bus, bus 4
with an input limit of 8, holds at most eight sounds with the new one.

UNPROVED: which other sounds the `System` bus holds during a location pick.

## Server-driven sound

The drain of staged actor results plays a sound. `0x0058C220` processes one
queued record. The record holds an entry count as the u16 at `+0x30`, and
entry k starts at `+0x38` plus `0x14` times k. For each non-empty entry it
tests a filter and then passes the first dword (a target actor ID) and the u16
message ID at `+0x44` plus `0x14` times k to `0x005859F0` at `0x0058C395`. The
filter at `0x0058C32F` skips the entry when the flag at stack `+0x158` is
clear, the running selector at stack `+0x14` is not -1 and the entry byte at
`+0x47` differs from the selector. Where the flag and the selector come from
was not traced.

`0x005859F0` compares the message ID with 30 u16 values at `0x01270BA4`. A hit
whose target is not the local actor returns false. A message ID of `0x8475`
(33909) plays `0x035B0038` and a message ID of `0x846E` (33902) plays
`0x035B0037`. The play passes the position of the actor that `0x004D9970`
returns for the target ID, with volume 1.0, on the shared request object. A
null actor skips the play and the function still returns true. Before each play
it calls `0x007969D0` on the actor at `+0xE0C`, with 0 for `0x8475` and 1 for
`0x846E`. That call raises the [level-up popup](#level-up-popup). Other
message IDs play nothing there.

The drain chain is `CharaElement` slot 6 `0x0058DF90`, which calls `0x0058DA10`
at `0x0058DFC8`. A type switch inside the `0x0058DA10` code calls `0x0058CA80`
at `0x0058DB21`. That method calls `0x0058C220` at `0x0058CAAD`. The
[action queue page](../actor/action-queue.md#boundary-with-wire-and-vfx-systems)
traces the same per-frame route for opcode `0x00DA` and the
[battle part-name page](../actor/battle-npc-body-parts.md) traces opcode
`0x013A` staging a record that `0x0058DA10` drains through `0x0058CA80` and
`0x0058C220`. The staging path starts at `CharaElement` slot 9, `0x0058CCA0`,
which the
[receive dispatcher](../net/actorimpl-receiver-dispatch.md) reaches. A server
packet therefore ends in a sound effect when a staged record reaches the drain
with one of the two message IDs (INFERRED, because the staging of message IDs
`0x846E` and `0x8475` was not observed). The record kinds that reach
`0x0058CA80`, their opcodes and the capture frequency of the two IDs were not
enumerated.

### Level-up popup

STATIC. `0x007969D0(kind)`, thiscall with ECX the object at actor `+0xE0C`:

- returns at once unless `0x0091A1B0` answers nonzero and `0x00919D30`
  answers zero (`0x00796A0D..0x00796A21`). See the
  [popup entry gate](../script/popup-entry-gate.md#the-gate).
- keeps one widget per kind in the dword at `this+0x10+4*kind`. A null slot
  allocates `0x48` bytes through `0x009D1B35`, constructs them through
  `0x0096E4D0`, stores the result and registers it through `0x0096B3C0`
  with the dword at `[0x0134C910]+4` (`0x00796A38..0x00796A7C`).
- on that first creation only, takes the element name `EID_NAME` (`0x00FE211C`),
  replaces it with a nonempty `StringData.Value0` of the root Window
  (`0x00796B43..0x00796B61`), and passes the name and the vector
  `(0, y, 0, 1.0)` to `0x0054AF00`, with `y` the float -0.15 at `0x00FE22D0` for kind 0 and
  0.15 at `0x00FE22CC` for any other kind, and 1.0 the float at `0x00F54F70`
  (`0x00796AFF..0x00796BB3`).
- then raises a command on the widget by its UTF-16 name:
  `RankUpAnime.Popup` (`0x00FE2128`) for kind 0, `LevelUpAnime.Popup`
  (`0x00FE214C`) for kind 1 and `RankUpAnime.Popup` (`0x00FE2174`) for any
  other kind (`0x00796C05..0x00796C26`).

STATIC. `0x00796880` references the UTF-16 path
`\system\ingame\LevelUpWidget.form` (`0x00FE20D8`, at `0x00796937`). Its
one caller is `0x0058B4E0` at `0x0058B77F`. The RTTI name
`.?AVLevelupPlate@Chara@Element@Main@Application@@` is at `0x012C4338`.

MEASURED. `client/sqwt/system/ingame/LevelUpWidget.form` (decoded SHA-256
`b03ca11c0ab2489bcac3657e8d42a291e063152d55e50e07b93b094d5e5ec138`) and
`LevelUpWidget.tpl` (decoded SHA-256
`1dca9b950b62bbdf5da55bf918ad8982f6d8b52348aecedd04711cd12df3a06a`),
decoded with `xivl extract-resource`:

- The root `Window_LevelUpWidget` takes the template
  `TemplateControl_LevelUpPlate`, whose Setters give the root
  `RenderTransform.ScaleX` and `ScaleY` 2.0. The root declares
  `StringData.Value0="EID_BODY_DYN"`.
- `Label_LevelUp` holds `TextBlock_LevelUp` (`@10501`, style `TBL_LevelUp`)
  and `Label_RankUp` holds `TextBlock_RankUp` (`@10502`, style
  `TBL_RankUp`). Both Labels declare `VisualOpacity="0"`. Each Label is
  followed by a SparkleControl on `system/ingame/levelup.le.spk`.
  `SparkleControl_Effect_2`, the one after `Label_RankUp`, declares the
  tint `VisualOpacityRed="0.1"`, `VisualOpacityGreen="0.3"` and
  `VisualOpacityBlue="0.8"`.
- The template's CommandTriggers `LevelUpAnime.Popup` and
  `RankUpAnime.Popup` drive `Label_LevelUp` with `SparkleControl_Effect_1`
  and `Label_RankUp` with `SparkleControl_Effect_2`. Each storyboard takes
  the Label's `VisualOpacity` from 0 to 1 over 0.3 s, its `ScaleX` and
  `ScaleY` from 2 to 1 over 0.15 s with `SlowDown` at both ends, its
  `Canvas.Top` from 0 to -30 over 2 s with `SlowDown`, and its
  `VisualOpacity` from 1 to 0 over 0.2 s from 2.5 s. It sets the sparkle
  `Sequence` to `stop` at 0, `start` at 0.06 s and `stop` at 2.5 s.

INFERRED. Message `0x8475` raises kind 0 and so plays the `@10502` Label
with the tinted sparkle, and message `0x846E` raises kind 1, the `@10501`
Label. The widget is attached once, by `0x0054AF00`, at the element
`EID_BODY_DYN` that the form declares, with a vertical offset of -0.15 or 0.15.
The [attach helper](../script/popup-entry-gate.md#attach-helper-0x0054af00)
section gives the other arguments. The text of `@10501` and `@10502` is not
established here.

## Reachability

A walk over direct call and jump targets, built from the Ghidra function
bounds and Capstone, starts at the 92 non-local targets of the receive
dispatcher body from `0x004DC690` to `0x004DD3CF`. It reaches 3014 functions
and none of the eight entry functions. The walk does reach the music control
`0x004BBB30`, which is the positive control. The dispatcher reaches
`CharaElement` slot 9 through a virtual call, which the walk does not follow, so
the message sound above is not contradicted. No packet-carried value was found
to reach the number play, which is the only entry that accepts a file number.

## Creation voice samples

Two character creation paths play sounds from category 3 through 20.

`AppearancePhase` slot 22, `0x0085E970`, searches ten 8-byte entries at
`0x012D1858` for a key. The key is the u32 at `+0x29C` of its argument.
The store at `0x00862CB9` writes an array index to `+0x29C` of an object taken
from an array at `+0x1C8` of its owner, and whether that object is the slot 22
argument was not traced. A key that is not in the
table selects the first entry. The play number is the table value plus a
random remainder modulo 12, passed to `0x004BBB00`.

| Key | Table value | Category | Index range |
| ---: | ---: | ---: | --- |
| 1 | 30021 | 3 | 21 through 32 |
| 2 | 40021 | 4 | 21 through 32 |
| 5 | 70021 | 7 | 21 through 32 |
| 6 | 80021 | 8 | 21 through 32 |
| 7 | 90021 | 9 | 21 through 32 |
| 8 | 100021 | 10 | 21 through 32 |
| 11 | 130021 | 13 | 21 through 32 |
| 12 | 140021 | 14 | 21 through 32 |
| 17 | 190021 | 19 | 21 through 32 |
| 18 | 200021 | 20 | 21 through 32 |

Every category is the key plus 2. The random value comes from a generator
object built by `0x00459DC0` from the result of the import called at
`0x0085E99C` and read through `0x00459E00`.

`AppearanceCommonListMenu` slot 14, `0x00863A50`, calls `0x006AC310` when the
selection changes. That function stops the earlier samples through module
slots 7 and 6, then reads a group number from the first dword of a 0x2C-byte
row at `0x012BEAF8`. It compares the selected ID with up to three entries of a
row list to get a position, reads the resource ID at `0x012BF004` index
6 times the group plus the position, and plays it through slot 4 on one of three
request objects at `+0x3F1C` with a stride of `0x18`. The first 15 rows hold
the groups 1, 2, 9, 3, 4, 3, 4, 5, 6, 5, 6, 8, 8, 7 and 7. Groups 1 through 9
cover every category from 3 through 20.

| Group | Categories at positions 0, 1, 2 |
| ---: | --- |
| 1 | 3, 4, 15 |
| 2 | 5, 6, 13 |
| 3 | 11, 12, 3 |
| 4 | 13, 14, 5 |
| 5 | 7, 8, 11 |
| 6 | 9, 10, 17 |
| 7 | 19, 20, 15 |
| 8 | 17, 18, 9 |
| 9 | 15, 16, 19 |

Positions 0 through 2 use index 27 of the category. Positions 3 through 5 hold
index 23 of other categories, and only position 3 can result, when no entry of
the row list matches. The row table and the list are traced in
[Voice sample row choice](#voice-sample-row-choice).

Both paths are creation previews. The keys and groups select voice banks
(INFERRED from the use and the bank size of 55). No in-world voice trigger,
and no rule from a server voice ID to a category, was traced. The
`CharaSoundController` and `WeaponSoundController` classes exist in the RTTI
catalog and neither is an ancestor of an entry function in the direct-call
closures.

### Voice sample row choice

STATIC, read from the disassembly of `ffxivgame.exe` (ghidra-cli, project
`ffxiv-1.23b`). B is the BootupManager, the receiver of `0x006AC310`.

Caller. `AppearanceCommonListMenu` slot 4, `0x0086D1A0`, a thunk to
`0x0086A510`, binds each
`Button_CharaMake_<n>` of its form to six events through virtual `+0x28` of the
Button input interface. GotAnchor `0x01356F5C`, GotFocus `0x0135952C` and
MouseMove `0x013594CC` take the handler `0x0085EE70`. It loads the dword at
`+0x29C` of the sender Button and calls slot 14 of the menu with it. Click
`0x0135E624` takes `0x0085EE90`, which calls slot 15 the same way.
MouseLeave `0x01359704` and AnchorVisibleChanged `0x01356F50` take
`0x0085EEB0`, which calls slot 16, `0x0085E760`. For window id 1 that slot
stores -1 at `+0x3F0`, and it stores nothing for another id. The event
descriptors are named on [the creation pointer page](../input/sqwt-creation-menu-pointer.md)
and [the trigger order page](sqwt-window-trigger-order.md).

Slot 14 body, `0x00863A50`. It returns when the byte at `+0x1B8` is nonzero or
the byte at `+0x3E1` is zero. An argument of -1 stores -1 at `+0x3F0` and
returns. For another argument it first previews the value for a window id other
than 1 (`0x0085EA30`, `0x0085EA60` for id 3) when `+0x1C8` differs. Then, when
`+0x3F0` differs from the argument and the window id at `+0x1C0` is 1, it calls
`0x006AC310(argument)` on B, which it reads as `[[menu+0x24C]+0x224]`
(`0x00863AE7..0x00863AF4`). It stores the argument at `+0x1C8` and `+0x3F0`.
The window id is the second argument of the constructor `0x00863970`, stored at
`+0x1C0` by the base constructor `0x0085ECD0` at `0x0085ED23`. The Voice form
push passes id 1 (`0x0086935D`, `0x00869362`) to the constructor `0x00863970`,
which stores the vtable `0x0104C514` (`0x008639B9`). Slot 6 of that table,
`0x00867900`, is the reset. It stores 0 at `+0x1B8` (`0x00867912`), the result
of `0x006AC770(window id)` on B at `+0x1C4`, `+0x1C8` and `+0x3F0`
(`0x00867925..0x00867931`), then -1 at `+0x3F0` for window id 1
(`0x00867942`), and stores the byte 1 at `+0x3E1` as its last write
(`0x008679B9`). The constructor chain leaves `+0x3E1` zero (`0x0085ED35`).
The routine `0x0085E640` is slot 6 of the other table `0x0104C4C4`, whose
constructor `0x00863750` pushes window id 2, so it is not a Voice slot. Which
code calls slot 6 of the Voice window was not traced.

Writers of `+0x1B8`. A sweep of the code section from `0x00401000` to
`0x00F3C000` (Capstone 5.0.7 in skip-data mode over the pinned bytes) lists
every instruction that stores to a `[reg + 0x1B8]` operand. The base
constructor `0x0085ECD0` calls `0x008D7740` at `0x0085ED01`, and that
constructor stores 0 at `+0x1B8` (`0x008D777E`). For the Voice class the later
stores are slot 6 (0 at `0x00867912`) and slot 15 `0x00869080` (1 at
`0x008690C6`), which runs before slot 15 tests its argument, so the first
Click or cancel on the window sets the byte and slot 14 returns from then on
until slot 6 clears it. The other 24 byte stores (`mov byte ptr [reg + 0x1B8]`
with a register other than `esp`) are outside those three functions. The direct
call scan of the entries of those functions finds a caller only for `0x0062D520`
(`0x0079FC34`) and for `0x008D7800` (`0x00863370`, the cell `0x0104C418`, and
`0x0086C50A`), and none of the entries is a cell of the tables `0x0104BFAC` or
`0x0104C514`. The functions in `0x0085C000..0x00872000` are the `0x0104C4C4`
class (`0x0085E640`, `0x00867830`) and handlers of other classes whose
pointers `0x0086C0F0`, `0x0086C200`, `0x0086C530`, `0x00869000` and
`0x00879FB0` push. `0x008D7800` is slot 6 of the tables at `0x01062DE4`,
`0x010519A0`, `0x01051E44`, `0x0105245C` and `0x01052634` and of no Voice
table. No `lea` of `+0x1B8` from a register occurs between `0x0085C000` and
`0x00872000`. STATIC, with the targets of indirect calls not enumerated. So
`+0x1B8` is zero for a Voice selection change that comes before the window's
first Click or cancel, and slot 14 passes that test.

Row. `0x006AC310(v)` returns when `v` is -1. It reads the mode at `B+0x178` and
continues only for 2 through 7 or 9, then the slot `s` at `B+0x1E8+4*mode`, then
`r` at `B+0x210+4*s`, and returns when `s` or `r` is negative
(`0x006AC346..0x006AC381`). The group is the dword at `+0x08` of record `r` of
the tribe table at `0x012BEAF0` (stride `0x2C`, `0x006AC44C..0x006AC44F`, the
"Model" row of the [tribe table](character-select-status-block.md#static-tables)).
The table holds 15 records and the dword at `+0x00` of each equals its index.
The group values of the 15 records are 1 through 9. The resource
ID is the dword at `0x012BF004 + 4 * (6 * group + p)` for the position `p`
(`0x006AC455..0x006AC45B`). Row 0 of that array holds zero at positions 0
through 2, which no record selects. A group 9 position 3 reads past the nine
rows into the next table. The resource IDs of all nine groups at positions 0
through 2 and of groups 1 through 8 at position 3 are present as files in the
retained installation (OBSERVED).

Group 9 is the dword at `+0x08` of one record only, record 2 of the tribe
table (tribe key 3, race index 0, within-race index 2). Position 3 of group 9
reads `0x012BF0E8`, the first dword after the 57 dwords of the id table, which holds
`0x000189E6` (100838). The dwords from that address alternate 100838 to 100849
with 101401 to 101412, and the numbers 100838 to 100849 are the Guardian rows
that `0x006A9A20` builds ([Guardian rows](character-select-status-block.md#static-tables)).
The numeric formatter turns the value into the path `data/00/01/89/E6.DAT`
(the numeric form is INFERRED, see [the music page](music-song-table.md#formatter-mode)).
The retained installation has no `data/00/01` directory, and `data/00` holds
`0B`, `0C`, `10` and `1B` only (OBSERVED). Positions 4 and 5 of group 9 are
unreachable because the position never exceeds 3. So the one tribe whose
position 3 reads past the table is key 3, and its position 3 names a resource
with no file.

Mode 5 and the row. The AppearancePhase factory `0x006AFB73` queues command
0x27 with the pair (5, edi) through `0x006B51E0` at `0x006AFB81` and then calls
`0x006AF0D0(5, 0)` at `0x006AFBCD`, which queues command 7 with mode 5 and
slot 0. Both queue through `0x006AE530`. Command 0x27 reaches the builder
`0x006AD530` (jump table `0x006B25EC`, arm `0x006B18A9`), which builds each of
the `0x006AA3C0(5)` = 2 slots in turn. Command 7 reaches `0x006AA990` at
`0x006B0BC0`. That routine returns at `0x006AA9B2` when the mode 5 actor cell
at `B+0xEC+4*slot` is zero (`0x006A8EA0(5)` is `B+0xEC`) and the mode is not 1.
Otherwise it stores the mode at `B+0x178` (`0x006AA9BB`), skips the first slot
store at `0x006AA9FB` for mode 5, and takes the byte `0x006AAC4C+5` (1) into
the jump table `0x006AAC40`, whose second cell `0x006AAB7C` stores the mode
again and falls to `0x006AAB8B`. That path ends at the store of the slot at
`B+0x1E8+4*mode` (`0x006AAC2F`), reached directly when the slot is unchanged,
is -1 or has no actor and after the store at `B+0x1C0+4*mode` (`0x006AAC28`)
otherwise. So command 7 with mode 5 and slot 0 leaves `B+0x1FC` at 0, which is
STATIC for the routine. That the slot 0 actor exists when command 7 is read is
INFERRED from the one queue (command 0x27 is queued first). The constructor
`0x006B3210` stores -1 in every `B+0x1E8+4*m` and 0 in every `B+0x210+4*s`
(`0x006B36A7..0x006B3781`). The writers of `B+0x1FC` are `0x006AAC2F` (command
7) and `0x006AE910` (`0x006AEAD8`, with `B+0x1D4` at `0x006AEAD2`), the arm of
command 0x20 (jump table `0x006B25EC`, arm `0x006B14A6`, call at `0x006B14BF`).
The store at `0x006B06DF` is an offset from the dispatcher base `B+0x34` and
writes `B+0x230`. The command 0x20 arm stores the slot `(B+0x1FC + 1)` modulo
2 only when the actor of that new slot exists (`0x006AE9AA`), so after command
7 its first run stores 1 and the runs alternate.

The direct call scan of `0x006AF160`, which queues command 0x20, finds eight
sites. `0x0085EA4F` and `0x0085EA8F` are in the preview helpers `0x0085EA30` and
`0x0085EA60`, which slot 14 calls for a window id other than 1 (and `0x0085EA60`
for id 3 on a cancel in slot 15). `0x0085F2D7` is in `0x0085F1C0` (cell
`0x0104C618`, thunks `0x00864380` and `0x008647A0`, call `0x008644AF`).
`0x0086457B` is in `0x008644D0`, called from `0x00868469` and `0x008684A9`.
`0x0086787A` is in slot 15 `0x00867830` of the `0x0104C4C4` class.
`0x00867BBE` is in `0x00867AA0` (cell `0x0104C564`), a method of the parent
menu's secondary table `0x0104C560` that queues 18 pairs when the state dword
at `+0x120` of the sub-object is -2. `0x0086910E` and `0x008691D2` are in slot
15 `0x00869080`, the data-table entry `0x0104C550` of the Voice class. Slot 15
is the Click handler target. For window id 1 and an argument other than -1 it
stores the byte 1 at `+0x3F00` of B and calls `0x006AF160` with the pair (1,
argument). For the argument -1 (cancel) it calls `0x006AF160` with the pair
(id, `+0x1C4`) for any id other than 3, and calls the preview helper
`0x0085EA60` for id 3. Slot 14 queues no preview helper for window id 1 on a
selection change. So the Voice window itself queues command 0x20 only on a
Click or cancel, and `B+0x1FC` is already 0 or 1 for a selection change, so
`0x006AC310` does not return at the slot test. The order of the parent's
`-2` state and of the other windows' previews against a Voice pick decides only
which of the two slots the cell names, and the slot rows are
`B+0x210+4*s`.

The mode 5 arm of the actor builder `0x006AD530` stores, for the slot it
builds, the dword at `+0x00` of the tribe record that `0x006A9940` returns for
the key byte `0x008623F0` reads from the draft holder at `B+0x3D3C` into
`B+0x210+4*slot` (`0x006ADC57..0x006ADC66`). `0x008623F0` returns the byte at
`+0x2C` of the draft, or 1 when there is none. The
[Tribe step](../input/sqwt-creation-menu-pointer.md) writes record byte `+4`,
the tribe key, to that field. So for a built slot the row `r` is the tribe key
less one when the key is in the table, and 0 otherwise. A slot never built
keeps 0, the row of group 1.

INFERRED. The draft byte at `+0x2C` holds the tribe key of the last Tribe pick
when the builder runs for the slot that `B+0x1FC` names, and the slot 0 build
completes before command 7 is read. A static reading of the writers does not
establish their order against the Voice window.

Position. The index `i` is the dword at `+0x00` of the record that
`0x006A99C0(B+0x1C8, B+0x1CC)` returns, the race and within-race indices of
the Race and Tribe steps (same table, search by `+0x10` and `+0x18`). The list
is the vector at `B+0x1DA0+0x180*i`, which is `B+16*(10+24*i+0x1D0)` and so the
answer of `0x006AA030(10)`, the `boot_charaParts` cell 10 of the tribe. The
Voice window table entry names cell 10 as its list
([Appearance window table](character-select-status-block.md#appearance-window-table)).
The loop at `0x006AC3C8..0x006AC3EE` compares the first three entries with `v`.
It leaves `p` as the index of the first match, or 3 when none matches, and calls
the container failure routine `0x009D22B4` when the vector holds fewer than the
index it reads. The Voice window stores the list entry at the Button
([window fill](character-select-status-block.md#appearance-window-table)),
so `v` is that entry and `p` is the Button's zero-based number for a list of
three distinct entries. The tribe table row `r` and the list index `i` come from
two different stores, and both stand for the same tribe only when the Race and
Tribe steps and the draft key agree (INFERRED).

Play. After the position the routine seeds a generator with `GetTickCount`
through `0x00459DC0`, calls `_rand`, and reads none of the results. It gets the
module `M` with `0x004D7500` on `[B+4]` and calls module slot 7, `0x00441B00`,
with bus 3 and 0 (`0x006AC3F3..0x006AC403`). It then calls module slot 6,
`0x00441C60`, on each of the three request objects at `B+0x3F1C+0x18*k` with 0
(`0x006AC405..0x006AC42A`). It plays through module slot 4 with the arguments
of the [number split](#number-split-and-category-table) play: the object
`B+0x3F1C+0x18*p`, the resource ID, volume 1.0, 0, the vector (0, 0, 0, 1.0),
1.0 and 0 (`0x006AC42F..0x006AC495`). Position 3 addresses a fourth object
at `B+0x3F64`. Slot 7 resolves its bus argument through `0x00B8FF10`, the bus
lookup of [Configured bus gains](#configured-bus-gains), and forwards the
duration through a BusController call (`0x00B51BD0`). That the call stops the
sounds of the bus is INFERRED from the pairing with the three slot 6 releases.

Not proved. Which of GotAnchor, GotFocus and MouseMove a key move raises on the
Buttons of a window and in what order, whether one arrives for the first Button
when the window opens, whether the slot 0 actor exists when command 7 is read,
which slot the cell names at a Voice selection change, the caller of slot 6 of
the Voice window, the agreement of the tribe row with the list index, and the
effect of module slots 7 and 6 on a sound still playing.

## Footsteps

`0x004B7790` takes nine stack arguments A1 through A9. A1 is a position
pointer and A9 a float. At `0x004B779A` it calls `InterlockedExchangeAdd`
through the import cell `0x00F3E1A4` on the flag `0x0132F3CC` with addend 0 and
continues only when the result is 1. Any other result returns false at
`0x004B783D`. The static initializer `0x00F07770`, listed in the pointer cell
`0x00F3EFC0`, calls `0x00452A40` on the flag with argument 1, and that function
stores its argument at the object. The module setup `0x004B7340` stores
into the request objects directly only up to `0x0132F3C8` and the code section
holds no other direct reference to the flag address. Writers that reach it
through the object pointer or through calls on the request objects were not
traced.

When the gate passes, the entry plays `0x08070002 + A6 + 8*A5 + 16*A4 + 32*A3 +
64*A2` and, when that play succeeds, `0x1A460000 + 9*A7 + A8`, both with volume
1.0. A9 is the sixth argument of the first slot 4 play, where the other entries
pass 1.0, and the second play passes 1.0 there. The pure composers `0x004B5800`
and `0x004B5830` compute the same two sums and have no rel32 caller. The
installation holds 770 files below `data/08/07` and 45 below `data/1A/46`. The class names
`RaptureFootstepTriggerClip` and `RaptureFootstepLoopTriggerClip` and the
`Foot` bus name make a footstep role likely (INFERRED). The caller, the foot
contact detector and the source of each argument are on the
[footstep detector and ground material](footstep-detector-and-ground-material.md)
page.

## Consumer implications

A reimplementation of the UI sound path may rely on the following.

- Hold one pending request. Replace it when the new priority is at least the
  held priority, with an empty cell at priority 0. Play once per frame update
  and then reset the file number to -1 and the priority to 0.
- Leave a pending file number of -1 and its priority untouched. Such a request
  blocks lower priorities until a request of at least its priority arrives.
- Split the file number by 10000 as unsigned. Add the index to the category
  base. Category 0 serves all markup file numbers.
- Treat a volume at or below zero as a request that also touches the module
  cache and still plays.
- Do not model a sound stop on the action. The only other action method
  reaches no sound call.
- Play the message sounds for result entries with message IDs `0x846E` and
  `0x8475` at the target actor position, category 0 indexes 55 and 56.
- Play category 0 index 12 for the logo menu, 49 for a screenshot and 15, 14
  and 16 for the Limsa Lominsa, Gridania and Ul'dah location rows. See
  [Bootup literal plays](#bootup-literal-plays) for the volumes and the
  location request release.
- Let a later location sound play over an earlier one while the `System` bus
  holds at most eight sounds ([overlapping plays](#overlapping-plays)).
- Resolve creation voice samples from the two tables above. The numeric path
  form follows [the music page](music-song-table.md#formatter-mode).

## Open boundaries

- Markup event-to-action joins beyond the selected declarations above.
- The client unit of `Volume` 100 on two markup actions.
- Resource ID sources of the action table play and the clip play.
- The footstep argument roles and the writers of the gate flag.
- The meaning of the creation keys of slot 22 and any in-world voice rule.
- The order of the first command 0x20 against the Voice window, and the stop
  effect of module slots 7 and 6.
- The record kinds, opcodes and capture frequency behind the message sounds, and the sources of the drain filter flag and selector.
- The default value from `0x004055D0`.
- Module slot 4 callers that hold their own request object, beyond the module
  getter census and an immediate scan.
