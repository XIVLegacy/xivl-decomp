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

## Slice 2

Same build identity and label as above ("runtime-confirmed, recomp build",
recomp commit `77f6df6`, executable SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes). Each observation used a throwaway local game server and database with
guardian, birth month and birth day set on the character.

### Item use, food and sub-target medicines

Seeded in package 0: instance 101 food (item 3010001, slot 0), 102 Eye Drops
(3020401, slot 1), 103 Ironhide Unguent (3020501, slot 2), 104 Potion (3020001,
slot 3).

Food self-use, three samples (empty cursor, cursor on NPC 44D80022, net trace
on). Opening the widget (key U) and pressing Return sent 0x012D at once, with
no sub-target phase and no `_setTargetCharacter` call. The decode matched all
three times:

- trigger `00000001`, owner `A0F0520F`, event type 0, event `commandDefault`
- params: item reference (`itemref` 00000001, slot 0, pkg 0), nil, int 1, nil,
  actor reference 00000001, then four nils
- tag 09 entry `[0000000000000065, 0000000000000000]`, where M1 is the item
  instance id in hex

The fifth value was the local player even with the cursor on the NPC. The
server answered EndEvent. The food status icon appeared and the stack went
5 to 3 after two uses.

Sub-target medicines (Eye Drops, a remove-status item, and Ironhide Unguent, a
good-status item) use two steps. With the cursor on NPC 44D80022, the first
Return on the widget row sent no 0x012D. The client called
`DesktopWidget._setTargetCharacter(2, 00000001)` and sent 0x00CD SetTarget
00000001, so the sub-target cursor defaulted to the local player. The second
Return sent 0x012D with item slot 1 (Eye Drops) or 2 (Ironhide), pkg 0,
params[4] actor 00000001, and tag 09 M1 `0x66` or `0x67`, then SetTarget
C0000000 and SetTarget 44D80022. The original cursor target was restored after
the decision. Eye Drops was repeated twice with identical results. The server
replied EndEvent, and for Eye Drops also a kind 32 message reading "That item
has no effect on the selected target."

Verdict: REFINED.

- Refined: sub-target items need a second confirm before 0x012D, while food and
  Potion do not. params[4] followed the chosen sub-target and not the cursor.
- Refined: in sub-target mode `act target actor=44D80021` (an NPC) failed with
  "target not found". The cycle candidates excluded NPCs, so the only candidate
  was the local player.
- Still open: a sub-target that differs from self needs a second player actor
  and so a second concurrent client. The package byte stayed 0 for items in
  package 0, so the static value 1 is unresolved. The netlog keeps only a
  24-byte prefix per packet, so the byte was read from the probe decode and
  not from raw bytes. Cleanse, Protect and Shell style medicines were not
  seeded.

Recipe:

1. Seed items 101 to 104 above with package 0 inventory rows.
2. Launch with `XIV_PROBE=<port>`, `XIV_PROBE_TRACE=default`, `XIV_NETLOG=1`.
3. Food: `act input line="+0 key U"` then `line="+0 key Return"`.
4. Medicine: `act target actor=44D80022`, then key U, Down (once for Eye Drops,
   twice for Ironhide), Return, Return.
5. `xivprobe.py events --since N` and select op `012D`.

### Local levequest pick

Seed: a level 1 carpenter with a synthesis tool in main hand slot 0, craft
command 22001 on hotbar slot 0, and local leve 120007 variant 1 (generation 1,
state 0, 4 attempts) in the character's local leve table.

The Requested Items Journal list showed the seeded leve under Local
Levequests (1/8). The outgoing events, in order after key 1:

1. 0x012D EventStart `commandJudgeMode`, params nil, 0, 1, nil, actor
   00000001, then four nils
2. 0x012E EventUpdate `[nil]`, the answer to `loadTextData`
3. 0x012E EventUpdate `[3, 0, 0, 0, 0, 0, 0, 0, 0, 0]`, the Requested Items
   button
4. 0x012E EventUpdate `[nil]`, the answer to `closeCraftStartWidget`
5. 0x012E EventUpdate `[actor A0F1D4C7]`, the pick

The pick bytes were `00 06 a0 f1 d4 c7 0f 00`, which is tag 06 with
0xA0F1D4C7, equal to 0xA0F00000 plus 120007, then the end tag. The shape is
the same actor value as the scenario craft quest pick above.

The server then sent RunEventFunction `delegateCommand` with params `"start"`,
the command actor, 0, true, then eight zeros, and the synthesis start widget
("Normal Synthesis", Main Hand Synthesis) opened. No `confirmLeve` function
was sent. No `askContinueLocalleve` appeared in about 25 seconds, and a search
of the 14 net events for both names found no match. Both are server-issued
calls, so the client never sends them.

Verdict: REFINED. The local leve pick uses the same wire shape as a scenario
craft pick, and the local leve branch skips `confirmLeve` and goes straight to
the start widget. Synthesis and the post-craft `askContinueLocalleve` were not
run because they need materials and a recipe.

Recipe:

1. Seed the craft command, hotbar row, tool and equipment rows, and the leve
   row above.
2. Launch with `XIV_PROBE=<port>`, `XIV_PROBE_TRACE=default`, `XIV_NETLOG=1`.
3. `act input line="+0 key 1"`, `line="+0 nettrace 1"`, click Requested Items,
   then click the leve row.
4. `xivprobe.py events --since 600 --type net`.

### Grand company rank source

Fixture: gc_current 2, ranks Limsa 11, Gridania 21, Uldah 31, zone 155.

- Mid-session 0x0194 reaches the getter state. A GM command sent 0x0194 with
  company 3 and Uldah rank 13. The client ran the player setter `f_006e2de0`
  through `f_0089cd60`, `f_0075a400`, `f_0058cca0`, `f_004dc690` and
  `f_004e20a0`, with arguments 3, 0x0b, 0x15, 0x0d. The four bytes at
  PlayerBase offsets 0xED to 0xF0 went from `02 0b 15 1f` to `03 0b 15 0d`.
  Payload bytes 0 to 3 therefore land in the allegiance byte at 0xED and the
  ranks for companies 1, 2 and 3 at 0xEE, 0xEF and 0xF0, matching the
  `xivl-client-scripts` doc `sanction-rank-state-composition.md`.
- World entry takes a different path. In three runs the 0x0194 handler
  `f_0075a400` and its payload constructor `f_0089cc90` never ran at zone-in.
  The setter ran once, from the actor-create chain `f_006e2de0`,
  `f_00758b10`, `f_006f0220`, `f_006f3420`, `f_006e0150`, `f_00781850`, with
  arguments 2, 0x0b, 0x15, 0x1f. `f_006f0220` passes the creation record's
  bytes at offsets 0xC2 to 0xC5 to the setter, so spawn-time grand company
  state lives in the creation record and not in a separate 0x0194 handler call.
- Args 1 and 3. Opening Main Menu, then Attributes, called
  `_getGrandCompanyRank` with args 1, 2 and 3 in that order, nine calls per
  open. The widget showed Limsa "Storm Private Third Class" (11), Gridania
  "Serpent Sergeant Third Class" (21) and Ul'dah "Flame Private Second Class"
  (13). The getter reads PlayerBase 0xEE, 0xEF, 0xF0 for args 1, 2, 3. The
  pairing is inferred from call order and from the integer pusher's register
  values 0x0b, 0x15, 0x0d, since the argument is not logged in the same record.

Verdict: REFINED. Args 1 and 3 are now observed and the offset mapping is
confirmed for the mid-session path. Values outside 1 to 3, raw 127 or negative
sign extension, and the non-yield claim were not observed.

Open: which wire packet fills the creation record bytes at 0xC2 to 0xC5 at
zone-in was not observed. The server sends the grand company bytes only in
0x0194 and the search result 0x01DF among its builders, so a spawn-time 0x0194
is the likely carrier, but that is an inference. A watchpoint on the record
stalls the client until the server ends the session, so use breakpoints only.
The record address changes per run. Next step is to locate the writer that
stages the record, or to add a 0x0194 decoder name to the probe.

Recipe:

1. Seed the fixture and a GM level on the character.
2. Launch with `XIV_PROBE=<port>` and `XIV_NETLOG=1`, and attach lldb with
   breakpoints on `f_006e2de0`, `f_00706cf0`, `f_00584f70`, `f_0075a400`,
   `f_0089cc90`, `f_006f0220` and `f_006f3420`.
3. Send a GM chat line `! setgc 3 13`. The text action drops the first space,
   so one extra space follows the bang. Valid ranks come from the rank seal
   cap list (0, 11, 13, 15, 17 and so on).
4. `xivprobe.py trace +_getGrandCompanyRank --raw 0`, then open Main Menu and
   Attributes and read the Grand Company tab.
