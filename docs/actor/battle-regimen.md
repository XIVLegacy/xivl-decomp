# Battle Regimen chain UI

This page identifies `LinkPopup` as the client component for a successful
Battle Regimen chain link and traces the skill-selection UI to Lua and Sqwt.

## The Battle Regimen "chain link" popup family

The full `App::Main::Element::Chara::*` per-character HUD popup
inventory. Each popup is an object embedded in the `CharaElement`, not a
subclass of it. RTTI gives each class no base class and one slot, the
destructor (`config/ffxivgame.rtti.json`).

| Popup | Vtable RVA | Slots | Element offset | Constructor call | Triggered by |
|---|---|---:|---:|---|---|
| `DamagePlate` | `0xbe1e34` | 1 | `+0xD3C` | `0x0058B768` | Incoming damage / heal event |
| `LevelupPlate` | `0xbe22c8` | 1 | `+0xE0C` | `0x0058B77F` | Class / job level-up |
| **`LinkPopup`** | `0xbe280c` | 1 | `+0xE24` | `0x0058B796` | **Battle Regimen chain link succeeds** |
| `ExpPopup` | `0xbe2c78` | 1 | `+0xE4C` | `0x0058B7AD` | XP gain |
| `CountdownPopup` | `0xbe3100` | 1 | `+0xE60` | `0x0058B7C4` | Countdown timer (e.g. cast time, leve start) |

**`LinkPopup`** is the Battle Regimen visual indicator. In FFXIV 1.x
combat, when a player executes a skill that completes a chain link
(extending an active Battle Regimen), this popup floats above the
character with a "Link!" notification. The popup classes inherit no
shared behaviour. Each loads its own installed forms, and the
[popup entry gate](../script/popup-entry-gate.md) records the admission
and attachment steps that their routines have in common.

`LinkPopup`'s scalar destructor (slot 0) is at `FUN_007973f0`
(file `0x3973f0`). Its first call goes to `FUN_00796ce0`, the
`LinkPopup` destructor body, which installs the class's own vtable
`0x00FE280C`.

## What's NOT a hardcoded C++ class

The Battle Regimen system has TWO visible UI components in 1.x
combat:

1. **The "Link!" popup** (above) - fires on each successful chain
   hit. Hardcoded as `LinkPopup`.
2. **The chain prompt / next-skill picker** - the small UI element
   showing which skill in your bar will extend the current chain.

The second component (the prompt) does NOT show up as a dedicated
RTTI class. Searches for `Regimen`, `Combo`, `Chain` across the
entire RTTI surface returned only `Window::Debug::DebugComboBoxControl`
(unrelated - that's a debug dropdown widget). This means the chain
prompt is rendered through:

- Sqwt UI primitives (`Sqwt::Controls::Image` / `TextBlock`)
- Lua scripts (the `App::Lua::Script::Client::Control::*` family)
- Possibly an existing per-action-bar widget that overlays a
  highlight on the relevant skill icon

This matches the status-effect strip finding (status-effect strip is also Lua +
Sqwt, not hardcoded). 1.x's combat HUD relies heavily on Lua for
data-driven decisions, with hardcoded C++ only where game-state
coupling is too tight.

## Architectural picture

```
Server: BattleRegimen state advances        (chain hit detected)
        |
        down
ApplyDamage / SetActorState packet         (with chain-flag in payload)
        |
        down
Client receives packet
        |
        +--> Damage display path
        |       -> RaptureActionDamageCallClip -> DamagePlate
        |
        +--> Chain link popup (THIS item)
        |       -> LinkPopup object embedded in the CharaElement
        |       -> fly-up + fade-out animation
        |
        +--> Lua-side chain prompt update
                -> updates the Sqwt-rendered "next skill" highlight
                -> no dedicated C++ class
```

## Client consequence

For the chain link popup to appear correctly, the damage / hit-result packet needs:

1. **A chain-hit flag** in the packet payload - tells the client
   "this hit extended a chain, fire LinkPopup."
2. **The chain-step number** (or equivalent) - for the popup's
   text content and for any sound-effect variation per chain
   depth.
3. The packet target actor ID - the popup attaches to this
   actor's transform.

The chain prompt highlighting is data-driven through Lua and falls outside the binary
surface.

## Related findings

Related client findings:

| Finding | Source |
|---|---|
| CharaActor field layout | `include/actor/chara_actor.h`, `docs/actor/architecture.md` |
| Status controllers | `docs/actor/status-controllers.md` |
| Action queue and motion | `docs/actor/action-queue.md` |
| Damage display | `docs/actor/damage-display.md` |
| Status-effect display negative result | `docs/actor/status-effects.md` |
| Battle Regimen UI | `docs/actor/battle-regimen.md` |

## Cross-references

- `docs/actor/architecture.md` - actor and battle architecture
- `docs/actor/damage-display.md` - DamagePlate / cutscene-clip family
  (LinkPopup is a separate popup class in the same element)
- `docs/actor/status-effects.md` - bounded status-related UI RTTI search
