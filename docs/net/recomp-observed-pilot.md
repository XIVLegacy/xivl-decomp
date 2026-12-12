# Recomp-observed pilot

Three client claims were checked by running a static ARM64 recompilation of
the retail `ffxivgame.exe` and observing it against a local game server. The
label for every result here is "runtime-confirmed, recomp build". It is not
retail-captured evidence. It shows what the recompiled build does, which
follows the retail instructions but is a different binary.

## Build identity

| Item | Value |
|---|---|
| Executable recompiled | `ffxivgame.exe`, 15996808 bytes |
| Executable SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Recomp build commit | `77f6df6` in the `ffxiv-123b-macOS` repository |
| Instruments | the build's lldb helper, and its probe tool with net, lua and input verbs |

Each observation used a throwaway database. The character needed nonzero
guardian, birth month and birth day values, or the client raised error 15000
at character select.

## Item use, outgoing 0x012D

Static claim: using an item sends EventStart with the command object as the
owner, event name `commandDefault`, and a nine-value Lua vector of item, nil,
ready variation integer, nil, target, then four nils.

Observed, two runs. The Use Item widget (key U, then Return on Potion x5) sent
0x012D twice. The probe decode was the same both times:

- trigger `00000001`, owner `A0F0520F`, event type 0, event `commandDefault`
- params: item reference (`itemref` 00000001, slot 0, pkg 0), nil, int 1, nil,
  actor reference 00000001, then four nils
- a trailing tag 09 entry of 16 bytes, M1 `0000000000000001` and M2 `0`,
  before the 0F terminator

Run 1 had no target. In run 2 the cursor target was a friendly NPC (0x00CD
SetTarget sent), and the fifth value still named the local player.

Verdict: REFINED.

- Confirmed: the value order, the target in fifth position as a tag 06
  reference, the item as a tag 07 single reference, and the owner as the
  ItemCommand static actor. Self-use names the local player even with another
  actor targeted.
- Refined: the typed tail reads `05 05 05 05 09 <16 bytes> 0F`. The tag 09
  block is serializer-generated item reference metadata, not a tenth Lua
  argument. Its M1 equalled the stored item instance id.
- Refined: the item reference carried pkg 0 and slot 0 for an item stored at
  package 0 slot 0. Static text speaks of package 1. The mapping between the
  Lua package argument and the wire pkg byte is unexplained.
- Not tested: the sub-target path, ethers or food, the counted tag 08 form,
  and raw wire bytes. The tag 06 value is the probe decode of a big-endian
  32-bit value.
- Side finding: placing command 21007 on a hotbar slot crashed the recomp
  during hotbar icon refresh (exception e06d7363, guest SEH unsupported). That
  is a recomp limit. Command 21007 is a ready command and is not hotbar-placed.

Recipe:

1. Start the server stack and seed one item instance with a package 0 slot 0
   inventory row.
2. Launch the recomp with `XIV_PROBE=<port>` and `XIV_PROBE_TRACE=default`.
3. `xivprobe.py act input line="+0 key U"` then `line="+0 key Return"`.
4. For run 2, `xivprobe.py act target actor=44D80022` before the keys.
5. `xivprobe.py events --since 0 --type net` and select op `012D`.

## Craft quest reply, outgoing 0x012E

Static claim: the reply to the `selectCraftQuest` function is an EventUpdate
whose pick is one actor value and whose cancel is a single nil.

Observed: a carpenter with a synthesis tool in main hand and scenario quest
110300. After the craft start widget and the Requested Items button, the
server sent RunEventFunction `selectCraftQuest` and the Journal list opened.

- Pick: c2s 0x012E with param block `06 A0 F1 AE DC 0F`. That is tag 06 with
  id 0xA0F1AEDC, which is 0xA0F00000 plus 110300, then the end tag. The server
  then ran its confirmation step with quest 110300, so its decoder accepted the
  actor value.
- Cancel: the list close button sent param block `05 0F`, one nil.
- Extra: the confirmation dialog Return button also sent `05 0F`. A single nil
  is therefore not unique to the `selectCraftQuest` cancel.

Verdict: REFINED. The wire shape is confirmed. The pairing of the pick with
`selectCraftQuest` is stronger than a neighborhood claim, but the Lua return
value is inferred from the wire bytes and was not read on the Lua side. The
local levequest branch was not run because that list was empty. The server
ends a craft EventStart silently unless a usable synthesis tool is equipped.

Recipe:

1. Seed the craft command, hotbar row, tool item and equipment row, and add
   quest 110300 with GM chat commands.
2. Launch the recomp with `XIV_PROBE=<port>` and `XIV_NETLOG=1`.
3. `xivprobe.py act input line="+0 key 1"`, then click Requested Items.
4. `xivprobe.py act input line="+0 nettrace 1"`, then click the quest row.
5. Click the list close button for the cancel case.
6. Read the raw 0x012E lines from the net trace and the decoded net events.

## Lua native _getGrandCompanyRank

Static claim: the native takes one integer argument, where 2 selects the
Gridania rank, and returns an integer.

Observed with distinct ranks (Limsa 11, Gridania 21, Uldah 31) for arg 2 only:

- The probe trace on `_getGrandCompanyRank` showed one argument, the int 2,
  from `PlayerBase` on the local player.
- Under lldb, the callback at `f_00706cf0` entered with the receiver in ecx.
  The first integer push after each entry carried 0x15, which is 21, the
  Gridania rank, with a return address inside that callback.
- The calls came from an `eventTalkWelcome` handler on one NPC in zone 234.
  Ten talk events in zone 155 made no calls. World entry does not call it.

Verdict: REFINED. Arg 2 returns the Gridania rank. Args 1 and 3, values
outside 1 to 3, the receiver bytes at offsets 0xEE to 0xF0 and the non-yield
claim were not observed. No 0x0194 message was seen in the net log, but the
probe has no decoder name for it, so the source of the rank bytes may include
the spawn path. That is not proven.

Recipe:

1. Seed the character with gc_current 2 and the three distinct ranks, then
   place it in zone 234.
2. Launch the recomp with `XIV_PROBE=<port>` and `XIV_NETLOG=1`.
3. `xivprobe.py trace +_getGrandCompanyRank --raw 0`
4. Attach lldb before the interact. Break on `f_00706cf0` entry and on the
   integer pusher `f_00584f70`, disabling the pusher after its first hit.
5. `xivprobe.py act interact actor=47500006`, repeated until the event is
   active, then `xivprobe.py lua` and `xivprobe.py events --type lua`.

The talk event never ends in this setup, so each launch yields one event.
