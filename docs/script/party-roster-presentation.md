# Party roster order, visibility and HP source

The party list on the HUD is `PartyParameterWidget`. This page records the
order of its rows, which members it hides and where each row's HP, MP and TP
come from.

## Sources

| Resource under `client/script/` | Logical script | SHA-256 of the decoded Lua 5.1 chunk |
| --- | --- | --- |
| `n1635q/u9sqlu9s9x5q5sn1635q.le.lpb` | `widget/partyparameterwidget` | `d6b3dd310899ffdeb58c715d7ab9e51b7e581fd87ff55f557becdc236a084cdb` |
| `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | `widget/desktopwidget_connector` | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |

The chunks were decoded and decompiled with
`xivl-client-scripts:tools/retail_script.py` and its pinned unluac JAR.
OBSERVED means read from that rendering, which is not original source. STATIC
and INFERRED are as in the
[evidence policy](../ai_agents/evidence-and-claims.md).

## Row order

OBSERVED. `PartyParameterWidget.updateMemberList` walks index 1 to
`_countMember()` of the player party, or of a group passed to it, and row `i`
shows member `i`. No sort is applied. The local player's row is hidden in place,
and rows above the count are hidden up to 15.

STATIC. Member `i` is entry `i` of the group record, and entries are appended in
row arrival order across member packets
([rows](../net/content-group-member-rows.md#what-one-row-becomes)). The
[online status apply](../net/group-member-demotion.md#online-status-apply-0x006ca8b0)
rewrites entries in place. So the order of the list is the order of the rows the
server sent.

OBSERVED. `DesktopWidget.getPartyMemberWorkIndex(n)` returns the index of the
n-th member that is not the local player, scanning indices 1 to 8.
`partyMemberTargetShortcut` uses it, and the `<p1>` text substitutions number
members the same way. The leader mark follows `isPartyLeader(i)`.

## Which rows are visible

OBSERVED. `isJoinedPartyMember(i)` returns two booleans, whether the member
exists in the client and whether it exists in the world.

| Case, tested in order | Row |
| --- | --- |
| Member is the local player | Hidden |
| `_isExistInClientMember(i)` | Shown |
| Not `_isExistInWorldMember(i)` | Hidden |
| Otherwise | Shown, without a current actor |

An offline member therefore keeps its index but disappears from the list, and
the rows below keep their slots.

## HP, MP and TP

OBSERVED. `getPartyMemberActor(i)` returns `_getMember(i)` only when
`_isExistInClientMember(i)`. `getPartyMemberCurrentParameter` calls `getHP`,
`getMP` and `getTP` on that actor, and `getPartyMemberMaxParameter` calls
`getHPMax` and `getMPMax`. Without an actor, `setParameter` calls
`changeUnknownParameter`, which swaps the gauge labels for the unknown ones.
Nothing is read from the group record or group work.

So a row's gauges are the member actor's own `charaWork` values. A live change
reaches the row through the actor's `stateAtQuicklyForAll` update
([work update callbacks](work-update-callbacks.md)).

INFERRED. A server must send each nearby member's actor and its
`parameterSave` and `parameterTemp.tp` work to every party member. Sending group
data alone leaves the gauges unknown. A member whose entry was
[demoted](../net/group-member-demotion.md#what-a-demotion-does) stays unknown
until the entry is
[bound again](../net/group-member-demotion.md#binding-an-entry-to-an-actor-again).

## Not established

- The visual layout of the unknown gauge and of a hidden row.
- The order of `PartyManagerWidget` rows.
- No client was run.
