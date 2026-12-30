# Documentation

Research on the Final Fantasy XIV 1.23b Windows client, grouped by subject.
Each finding records its evidence and the limits of what it establishes.

## Start here

- [Repository style](style-guide.md)
- [ARR debug and retail comparison](arr-debug-comparison.md)

## Actors and gameplay presentation

- [Actor action queue](actor/action-queue.md)
- [Chara scheduler release and wait completion](actor/chara-scheduler-release.md) -
  Record release, queue limits and tick order, load callbacks and refusal gates,
  scheduler end, gesture banks and layering, thread removal and KO runs.
- [Cast selectors and cast schedulers](actor/cast-selector-schedulers.md)
- [Integer-to-float setter candidate](actor/integer-float-setter.md)
- [Character and effect animation bank routing](actor/animation-bank-routing.md) -
  category dispatch and the automatic bow-shot binding boundary.
- [Emote and server animation IDs](actor/emote-animation-ids.md)
- [Actor architecture](actor/architecture.md)
- [Actor reveal and hide](actor/actor-visibility.md) - The hide reason bits, the
  hidden state at spawn, fade ramps, camera distance and occlusion limits and
  what a hidden actor still does.
- [Character shade test](actor/character-shade-test.md) - The line query toward
  the sun, the directional light it dims, who is tested, and the service order
  and fade.
- [Action motion movement hold, approach and return](actor/action-motion-movement.md) -
  The movement step an action motion skips, the two root motion legs and what
  a server may send meanwhile.
- [Elusive Jump](actor/elusive-jump.md) - The client moves the jumper with a
  root motion track, and what a server sends and accepts.
- [Monster movement speeds](actor/monster-movement-speeds.md) - Retail walk and
  run speeds per monster actor class id, with move states and cadence.
- [Mount rider attachment, reveal and release](actor/mount-rider-attachment.md)
- [Mounted movement and camera](actor/mounted-movement-and-camera.md) - What
  main state 15 changes for reports, movement, collision, speeds and camera.
- [Battle result visibility](actor/battle-result-visibility.md) - What delays
  damage numbers, what ends queued results and casts and knockout suppression.
- [Name plate mode selection](actor/nameplate-mode-selection.md) - Which name
  plate elements show, and the HP, level and enmity sources.
- [Appearance size preset](actor/appearance-size-preset.md) - Appearance record
  dword 1 as a skeleton size preset applied as uniform scale.
- [Forced displacement](actor/forced-displacement.md) - Knockback, side step and
  draw-in from combat result effect ids and other forced moves.
- [Retail movement attribution](actor/retail-movement-attribution.md) - Retail
  0x00D0 speed lists and 0x00CF records by actor kind.
- [Actor instantiation and the self player](actor/actor-instantiation-and-self-player.md)
- [Actor packets before the bind](actor/actor-pre-bind-state.md) - Which server
  packets for an actor are collected, queued or dropped before its 0x00CC binds a
  Lua instance.
- [Self record control A on the recomp build](actor/recomp-self-control-a.md)
- [Character movement displacement branch](actor/character-movement-displacement.md)
- [Local actor wall collision and falling](actor/local-actor-collision-and-fall.md) -
  The character proxy sweep, capsule, segment budget, shape admission, contact
  response, ground settle and what lowers the local actor.
- [Capsule contact generators](actor/capsule-contact-generators.md) - Mesh, box
  and sphere contacts for the local capsule and what the resolver receives.
- [Convex collision primitives and ray results](actor/convex-collision-primitives.md)
- [CharaActor ground placement acceptance](actor/ground-placement-acceptance.md)
- [Chara look-at records and their consumers](actor/chara-look-at-consumers.md)
- [LookAtIKObject record, goal and step](actor/look-at-ik-record-and-solver.md)
- [Foot fixation, foot placement and hip IK](actor/foot-placement-and-hip-ik.md)
- [Face default motions and the blink](actor/face-default-and-blink.md)
- [Face word lane accessors](actor/face-word-lane-accessors.md)
- [Equipment part hiding and shape selection](actor/equipment-part-hiding.md)
- [Face expression stack, blink hold and lip object](actor/expression-stack-and-lip-object.md)
- [Chara turn, visibility, floating offset and marker consumers](actor/chara-turn-and-field-consumers.md)
- [Server heading records 0x00D4 and 0x00D5](actor/heading-records-d4-d5.md)
- [Chara turn chase, delta unit and heading apply](actor/chara-turn-chase.md) -
  The linear angle chase after a turn start, the frame order of slot 142, the
  frame delta divisor and the routine that turns the model.
- [Mesh matrix input and shared renderer state](actor/mesh-matrix-input.md)
- [Selected body shader constant join](actor/body-shader-constant-join.md)
- [Scene body mesh and pass admission](actor/body-mesh-pass-admission.md)
- [Scene body resource inputs to ModelObject](actor/body-resource-inputs.md)
- [Scene actor and body resource identity](actor/body-resource-identity.md)
- [Background visibility ranges](actor/background-visibility.md)
- [Indexed float storage and clamp](actor/indexed-float-clamp.md)
- [Facing and posture triggers](actor/facing-and-posture-triggers.md) - Which
  input turns, seats, draws or hides an actor and whether a packet is needed.
- [Inn login pose](actor/inn-login-pose.md) - The lying pose a dream code starts,
  the chant release that begins the get-up and what loses the pose.
- [Camera context registration and selection](actor/camera-context-selection.md)
- [CameraActor transform input path](actor/camera-transform-inputs.md)
- [Key-2 camera endpoint calculation](actor/camera-endpoint-calculation.md)
- [Camera collision query filter and shape admission](actor/camera-collision-query-filter.md)
- [Scripted camera control and restore](actor/camera-scripted-control.md) -
  Conversation lock, script natives, cutscene takeover and restore.
- [Camera input chain](actor/camera-input-chain.md)
- [Gameplay camera follow and lock placement](actor/gameplay-camera-follow-and-lock.md) -
  What keys 0 and 4 do while walking, the middle drag steer, the focus points,
  the key 4 eye and focus placement and what a target lock leaves usable.
- [Held camera keys, the key 0 update and the lock record](actor/camera-held-keys-and-lock-aim.md)
- [CharaActor camera object inputs](actor/camera-object-inputs.md)
- [RaptureModelObject camera input getters](actor/rapture-camera-inputs.md)
- [Appearance-dirty model apply path](actor/appearance-dirty-apply.md)
- [Appearance resource literals](actor/appearance-resource-literals.md)
- [Actor appearance path decoder](actor/appearance-path-decoder.md)
- [Gear sound kind bytes](actor/gear-sound-kind-bytes.md)
- [Actor appearance resource slots](actor/appearance-resource-slots.md)
- [Appearance colour rows and material parameter apply](actor/appearance-color-rows.md)
- [Idle animation bank selection](actor/idle-bank-selection.md)
- [Idle fidgets and the motion pack bank number](actor/idle-fidgets.md)
- [Locomotion animation selection](actor/locomotion-selection.md)
- [Locomotion timing, turn rate and Cibm rows](actor/locomotion-timing-and-turn-rate.md) -
  Walk debounce, auto-run turn rate, locked-on facing, the level change ramp,
  the stop window and clip fallback.
- [Battle motion states, stance speed factor and stop foot](actor/battle-motion-states.md)
- [Battle posture state setter and end-of-clip callback](actor/battle-state-machine.md)
- [Auto-run flag and latch](actor/auto-run-latch.md)
- [Locomotion motion bank census](actor/locomotion-bank-census.md)
- [Locomotion wire move states](actor/locomotion-wire-move-states.md)
- [Remote actor auto-move](actor/remote-actor-auto-move.md)
- [Remote actor chase gate](actor/remote-actor-chase-gate.md) -
  Which actors reach the chase step, the path mover state and other gate tests,
  turning while chasing, the stop profile and the timestep split.
- [Client-local actor ID pools and release](actor/client-actor-pools-and-release.md) -
  The 2048-entry pool for client-chosen scene actor IDs, the weapon actors that
  draw from it, the release routes and what a full pool yields.
- [Position report 0x00CA cadence and gates](actor/position-report-cadence.md) -
  The periodic report's frame accumulator, the actor and element states that
  suppress it, its position and heading sources, the two single reports and
  the send queue that thins them.
- [Zone arrival types and loading screen release](actor/zone-arrival-and-loading-release.md) -
  The 0x00CE spawn type effects of the local actor and of other actors, the POP
  color clips, how position and heading reach the local actor, the paths that
  end or strand Now Loading and the CutScene reload.
- [Non-player appearance census](actor/non-pc-appearance-census.md)
- [Atomos and Deepvoid presentation](actor/atomos-deepvoid-presentation.md)
- [Actor battle regimen](actor/battle-regimen.md)
- [Battle NPC body-part state](actor/battle-npc-body-parts.md)
- [State ring serials and the kick clip drain](actor/part-break-state-drain.md) -
  Which ring entry type carries the breakage byte, the shared serial counter,
  the three record drains, the delay drain and the kick clip frames of monster
  banks.
- [Battle Regimen combination and target modes](actor/battle-regimen-combination.md)
- [Cast timing clock and force override](actor/cast-timing-clock.md)
- [Crafting presentation routing](actor/crafting-presentation.md)
- [Garuda tornado presentation](actor/garuda-tornado-presentation.md)
- [Garuda flight-motion assets](actor/garuda-flight-motions.md)
- [Garuda plume color-root boundary](actor/garuda-plume-color-root.md)
- [Ifrit and Infernal Nail action banks](actor/ifrit-nail-action-banks.md)
- [Ifrit ground-effect bank resources](actor/ifrit-ground-effect-banks.md)
- [Selected Castrum presentation resources](actor/castrum-presentation.md)
- [Goobbue mount appearance resolver](actor/goobbue-mount-resolver.md)
- [Actor damage display](actor/damage-display.md)
- [Actor kick-gate writer](actor/kick-gate-writer.md)
- [Grow-data lookup boundary](actor/grow-data-boundary.md)
- [Guildleve transformation presentation](actor/guildleve-transformation.md)
- [Hamlet PushEvent presentation](actor/hamlet-push-event.md)
- [Native item-appearance boundary](actor/item-appearance-boundary.md)
- [Actor and coordinate map-marker lanes](actor/map-marker-lanes.md)
- [Monster model-state and color transitions](actor/model-state-color-transitions.md)
- [Cibb pointer installation and record flag](actor/cibb-pointer-and-record-flag.md)
- [Ciba constructor and source pointer](actor/ciba-pointer-source.md)
- [Cibw receiver and source pointer](actor/cibw-pointer-source.md)
- [WeaponVisual row attributes and ShapeWeight values](actor/weapon-visual-row-attributes.md)
- [Weapon slots, class tags, attach lookup and the sheathe flag](actor/weapon-slot-attach-and-sheathe.md)
- [Weapon set directories and battle bank paths](actor/weapon-set-directories-and-battle-banks.md)
- [Attack scheduler selection](actor/attack-scheduler-selection.md)
- [Effect caster clips and damage side](actor/effect-caster-and-damage-side.md)
- [Hit damage schedulers](actor/hit-damage-schedulers.md)
- [Thornmarch Moogle action contract](actor/moogle-action-contract.md)
- [MyPlayer vtable slot 3 callers](actor/myplayer-slot3-callers.md)
- [MyPlayer control bootstrap boundary](actor/myplayer-control-bootstrap.md)
- [PlayerBaseClass](actor/player-base-class.md)
- [Contextual touch attributes](actor/contextual-touch-attributes.md) - The
  ground probes that set the touch byte and the edges that call `_onTouch`.
- [Active job and soul-stone state](actor/job-soulstone-state.md)
- [Peer PlayerBase job initialization from s2c 0x01A4](actor/peer-player-job-initialization.md)
- [Job-change presentation and effect banks](actor/job-change-effect.md)
- [Player nameplate icons](actor/player-nameplate-icons.md)
- [Retainer presentation contract](actor/retainer-presentation.md)
- [Retainer market ward and district selection](actor/retainer-ward-districts.md)
- [Current area master and the area list](actor/current-area-master-list.md)
- [Rivenroad command and presentation contract](actor/rivenroad-presentation.md)
- [Rivenroad MotionClip names and resource entries](actor/rivenroad-motion-records.md)
- [RunEventFunction gate writer candidates](actor/run-event-gate-candidates.md)
- [Scenario and monster hierarchy](actor/scenario-monster-hierarchy.md)
- [Paired float getters](actor/paired-float-getters.md)
- [Actor status controllers](actor/status-controllers.md)
- [Status-id movement flags](actor/status-movement-flags.md) - The bind, stun,
  sleep, petrification, flee and stealth flags on the actor, how a status
  message reaches them, their effect on the local player and the movement lock
  timers.
- [Status pose and face](actor/status-pose-and-face.md) - The status ids that
  replace the standing idle and the face, the idle replacement maps and their
  priority, the callers and state gate, and the poison effect.
- [Lay scheduler member dispatch](actor/lay-scheduler-member-dispatch.md)
- [Lay scheduler member actor construction](actor/lay-scheduler-member-construction.md)
- [Lay scheduler member key and publication](actor/lay-scheduler-member-publication.md)
- [Status-related UI RTTI search](actor/status-effects.md)
- [Status wire translation](actor/status-wire-translation.md)
- [WindowActor nameplate anchor producer](actor/window-actor-anchor-producer.md)
- [Name plate layout and attachment](actor/nameplate-layout-and-attachment.md)
- [WorldMaster](actor/world-master.md)
- [Main state native reads](actor/main-state-native-reads.md)
- [Status record slot and system flag reads](actor/status-record-slot-reads.md)
- [Accessible-in-server and ready bytes](actor/accessible-in-server-and-ready-bytes.md)
- [Status timer values](actor/status-timer-values.md)
- [Name plate range, overlap and draw order](actor/nameplate-range-and-overlap.md) -
  Draw range and fade, draw gates, depth order, size on screen, the user
  offset and state value 91.

## Events and quests

- [Cutscene replay completion state](event/cutscene-replay-state.md)
- [Cutscene prompts and the returned register](event/cutscene-prompt-and-return-register.md)
- [Counted Lua item references](event/counted-lua-item-references.md)
- [ChangeActorSubStatStatus receiver](event/actor-substat-receiver.md)
- [City airship scene sequence](event/airship-scene-sequence.md)
- [City lift menu and scene contract](event/city-lift-contract.md)
- [Company-warp after-warp loading boundary](event/company-warp-loading-boundary.md)
- [Context-root priming](event/context-root-priming.md)
- [NPC emote conditions and callback selection](event/npc-emote-event-dispatch.md)
- [NPC emote condition wire, matching and replies](event/npc-emote-condition-wire.md)
- [NpcBase break natives](event/npc-break-natives.md)
- [DirectorBase hooks](event/director-base-hooks.md)
- [Director and quest framework](event/director-quest-framework.md)
- [Director and quest hierarchy](event/director-quest-hierarchy.md)
- [EndClientOrderEvent receiver](event/end-order-event-receiver.md)
- [Event base callback arguments and admission](event/event-base-callback-arguments.md)
- [Event cancel routes and the warp gate](event/event-cancel-routes.md)
- [EventUpdate producers, kind word and event type](event/event-update-producers.md)
- [Group and SharedWork system](event/group-shared-work-system.md)
- [Group information callback fire sites](event/group-information-callbacks.md)
- [_onUpdateMember fire sites](event/on-update-member-fire-sites.md)
- [Group shared work table names and client-only tables](event/group-client-save-and-temp-tables.md)
- [Cutscene cancel callbacks and event admission teardown](event/cutscene-cancel-fire-and-admission-teardown.md)
- [Order receiver retry timing and order type 4](event/order-retry-timing-and-order-type-4.md)
- [Event type to executor class selection](event/event-type-executor-classes.md)
- [Event condition binding state](event/event-condition-binding-state.md)
- [Cutscene UI and widget clip callbacks](event/cutscene-ui-clip-callbacks.md)
- [Group member name getter relationship](event/group-member-name-getters.md)
- [Grand Company promotion presentation](event/grand-company-promotion.md)
- [Grand Company approval and state delivery](event/gc-approval-wire-contract.md)
- [Grand Company mission bytecode branches](event/grand-company-mission-bytecode.md)
- [Grand Company and exchange catalogs](event/grand-company-exchanges.md)
- [Instance-raid widget lifecycle](event/instance-raid-widget-lifecycle.md)
- [Inn position record continuation](event/inn-position-record.md)
- [JobQuestComplete receiver and staged presentation](event/job-quest-triple-receiver.md)
- [KickClientOrderEvent receiver](event/kick-order-event-receiver.md)
- [Login event gate](event/login-event-gate.md)
- [Notice target staging and widget lifetime](event/notice-widget-lifetime.md)
- [Order receiver submission and retry queue](event/order-receiver-retry-queue.md)
- [NpcSay window chain](event/npcsay-window-chain.md)
- [Push-event condition receivers](event/push-condition-receivers.md)
- [Push condition containment and enter and leave edges](event/push-condition-containment.md)
- [Trigger-box reactions and `_onReaction`](event/trigger-box-reactions.md)
- [Trigger box volume, contact producer and condition tag](event/trigger-box-volume-and-producer.md)
- [Quest dispatch](event/quest-dispatch.md)
- [Seasonal event work control plane](event/seasonal-control-plane.md)
- [Player profile work accessors](event/player-profile-work-accessors.md)
- [Server-order talk admission](event/server-order-talk-admission.md)
- [Server-order event type values](event/server-order-type-values.md)
- [Talk condition receiver](event/talk-condition-receiver.md)
- [Little Ladies' Day and Foundation actor scripts](event/spring-foundation-actor-scripts.md)
- [Winter and Valentione actor protocol](event/winter-valentione-actor-protocol.md)
- [StartServerOrderEventFunction receiver](event/start-event-fn-receiver.md)
- [Event status-condition receivers](event/status-condition-receivers.md)
- [UserData receiver](event/user-data-receiver.md)

## Networking

- [Package-5 item presentation boundary](net/loot-item-presentation.md)
- [Recomp-observed pilot](net/recomp-observed-pilot.md) -
  Item use 0x012D, craft quest reply 0x012E, local levequest pick, sub-target
  medicines, Lua native grand company rank and the local levequest confirm
  dialog slots, runtime-confirmed on the recomp build.
- [Typed countdown request and text on the recomp build](net/recomp-countdown-text.md) -
  `/countdown` request and `0x00E5` text shown, runtime-confirmed on the
  recomp build.
- [Ferry kick crash on the recomp build](net/recomp-ferry-kick-crash.md) -
  `0x012F` kick of `ferryTravel` crash with four bind variants, runtime-confirmed
  on the recomp build.
- [Player trade item publication](net/player-trade-item-publication.md)
- [Confirmation work publication boundary](net/confirm-work-publication.md)
- [Raise and warp offer timeout evidence](net/confirm-offer-timeout-evidence.md)
- [Group header request c2s 0x0133](net/group-header-request.md) -
  64-bit request references joined to `0x017C` headers, request repeats and
  delays, and the builder route.
- [Group occupancy pair apply](net/group-occupancy-apply.md) -
  s2c `0x0187` and header writes of the group record pair, its callback gate and
  the registry the group natives walk.
- [Group layout id apply](net/group-layout-apply.md) -
  s2c `0x018B` route, the member entry it rewrites and the member information
  callback.
- [Group member demotion and presence](net/group-member-demotion.md) - the
  routines that rewrite held member entries, their triggers, how an entry is
  bound to an actor again, the online status apply and the `_group` type bytes.
- [Party roster order, visibility and HP source](script/party-roster-presentation.md)
- [Content group member rows](net/content-group-member-rows.md) -
  s2c `0x0183` to `0x0186` row fields, drop conditions, member entry kinds,
  group readiness and the readers of the entries.
- [Client group store transaction](net/group-store-transaction.md) - header
  `0x017C` and player member rows `0x017F` to `0x0182`, request ordering and
  failures, removal by `0x0143` and `0x0007`, and when c2s `0x0133` is sent.

- [Armoire stored-item state](net/armoire-storage-state.md)
- [Network u32 tree and RTTI census](net/channel-dispatch-tree.md)
- [MyPlayer PlayerManager replacement](net/dispatcher-subscriber-swap.md)
- [Kick dispatcher clearer](net/kick-dispatcher-clearer.md)
- [Kick receiver offset map](net/kick-receiver-offset-map.md)
- [Ferry scene notice constructors](net/ferry-scene-notice-producer.md)
- [SetEventStatus and event condition status](net/set-event-status.md)
- [Item search request and reply layouts](net/item-search-exchange.md)
- [Item search districts, kinds and purchase checks](net/item-search-market-districts.md)
- [Item search price and history request kind code](net/item-search-selected-item-kind.md) -
  The source of `P+0x04` in c2s `0x01D9` and `0x01DA`.
- [Player search request lifetime and comment admission](net/player-search-request-lifetime.md)
- [Recruitment requests and replies](net/recruitment-request-reply-contract.md)
- [Client update requests c2s 0x0130 to 0x0133](net/client-update-requests.md) -
  group, item package, item work and group work request fields, their senders
  and what the client waits for.
- [Item transaction failure and ordering](net/item-transaction-failure-and-ordering.md)
- [Session control opcodes](net/session-control-opcodes.md): s2c 0x0002,
  0x0004, 0x000E and 0x0011 (no application byte read), the client language
  dword in c2s 0x0006, and the c2s 0x0002 resend after a 0x0004 pair.
- [Logout teardown and return to the title](net/logout-and-title-return.md)
- [Reload handshake on the zone link](net/session-reload-handshake.md) -
  NetworkModule states, what leaves state 5 and what a rebuild needs.
- [Actor add and remove records 0x00CA and 0x00CB](net/actor-add-and-remove.md)
  - The element type dword, the factory table, the null fault on a failed
  create and the remove arm.
- [Map object binding and scheduler records 0x00D8 and
  0x00D9](net/map-object-binding-requests.md) - The one-time layout binding,
  its appearance side effect and the two scheduler name branches.
- [Action effect request records 0x00DA, 0x00E0 and
  0x00E1](net/action-effect-requests.md) - Selector, target and control layout
  of the one-target action records.
- [Event messages and the actor binding
  window](net/event-message-binding-window.md) - which actor-addressed event
  messages are kept or ignored before and after the Lua implementation is
  bound, and the 0x016B payload.
- [Actor work property stream (Map 0x0137)](net/work-property-stream.md) -
  Record grammar, unknown property skip, unchecked bounds and writer width
  handling
- [s2c 0x018A current snapshot](net/s2c-018a-current-snapshot.md) - Payload
  layout, whole-snapshot replacement and entry count limits
- [Mount, chocobo name and player dream messages](net/mount-and-dream-state.md)
  - s2c 0x0197, 0x0198, 0x0199, 0x01A0, 0x01A1 and 0x01A7 payloads, mount grade
  records and pending actor bytes.
- [Support desk requests and replies](net/support-desk-exchange.md) - Map
  0x01D0 to 0x01D6 payloads in both directions, senders, gates and window
  effects
- [Tagged parameter stream](net/tagged-parameter-stream.md)
- [Tagged parameter stream tags 0x07 to 0x0C](net/tagged-parameter-tags-07-0c.md)
- [Lua parameter and item list packers](net/lua-parameter-packers.md)
- [Tag 0x0D record and the event request check word](net/tag-0d-record-and-request-crc.md)
- [Item registry and command list residual callers](net/item-registry-residual-callers.md)
- [Recruitment and search text transforms and key provenance](net/recruitment-and-search-key-transforms.md)
- [Target state inputs and decide-time senders](net/target-state-inputs.md)
- [Hamlet result receivers: opcode binding and row labels](net/hamlet-result-opcode-binding.md)
- [Actor receiver overrides with their own opcode switches](net/actor-receiver-override-switches.md)
- [s2c 0x0176 and 0x0190 lookup entry](net/s2c-0176-0190-lookup-entry.md)
- [NetworkModule accessor and request sender gate 0x004D7460](net/request-sender-gate.md)
- [Mount and dream state value consumers](net/mount-and-dream-value-consumers.md)
- [Item transaction internals](net/item-transaction-internals.md)
- [Item command queue from wire to Lua](net/item-command-queue.md)
- [Group store internals](net/group-store-internals.md)
- [GAM Player, PlayerPlayer and ZoneInitData data sets](net/gam-player-data-sets.md)
- [Text fields on the wire](net/wire-text-encoding.md) - encoding, byte limits
  and malformed input handling for chat, name, group, recruitment, support desk
  and setup strings.
- [s2c 0x0138, 0x018E and 0x0192 element consumers](net/s2c-0138-018e-0192-element-consumers.md)
- [Launch argument contract](net/lobby-launch-argument.md) -
  The `sqex` command line, its key and tick gate, failure results and the path
  of `SESSION_ID` to lobby `0x0005`.
- [Lobby secure acknowledgement consumer](net/lobby-acknowledgement-consumer.md)
- [Lobby assigned connection u32 lifecycle](net/lobby-assigned-connection-u32.md)
- [Lobby crypt engine](net/lobby-crypt-engine.md)
- [Lobby clear types 0x0007 and 0x0008](net/lobby-clear-0007-0008-consumers.md)
- [Network dispatch paths](net/network-dispatch-paths.md)
- [Receive dispatcher ranges](net/receive-dispatch-ranges.md)
- [Client opcode handling bounds](net/opcode-handling-bounds.md)
- [Unchecked limits on clientbound messages](net/client-message-limits.md) -
  text that must be terminated, group work stream, group type and record count
  limits that a sender must respect.
- [Lobby login 0x01F5 fields and the 0x0190 work block](net/resolved-payload-fields.md)
- [Chat clientbound opcodes](net/chat-clientbound-opcodes.md)
- [Chat clientbound records](net/chat-clientbound-records.md)
- [Chat connection lifecycle and control records](net/chat-connection-lifecycle.md)
- [Combat result element path](net/combat-result-element.md)
- [Part breakage drain gates](net/part-break-drain-gates.md) - The three record
  routes that drain a queued `0x0144`, their gates and action bits, the result-row
  part reaction, and what a server sends for a part to break.
- [Repeated SetMap and the layout loading byte](net/seam-layout-staging.md)
- [Map low-opcode pair staging](net/low-opcode-pair-staging.md)
- [Map serverbound 0x0001 application producer](net/periodic-map-0001.md)
- [Zone tick receive cases 1, 2, 0x0E and 0x11](net/zone-tick-cases.md)
- [Zone value-2 record construction](net/zone-value-two-record.md)
- [Zone outbound opcode header binding](net/zone-outbound-header.md)
- [Map serverbound 0x0003 emitter](net/map-0003-emitter.md)
- [Sent chat lines in the local log](net/chat-sent-line-local-log.md) -
  Display type and sender cell of the line stored for a sent say, shout, emote, tell and group line.
- [Battle target select, decide and lock senders](net/target-lock-decide-senders.md)
- [Target command handler](net/target-command-handler.md) -
  Key bindings, gates and sender branches of the TargetElement command handler.
- [Target cycle and click pick](net/target-cycle-and-pick.md) -
  Candidate walk, cycle and nearest scoring, predicate layers and the click pick.
- [Move actor wire census](net/move-actor-wire-census.md)
- [Source of another actor's target](net/target-of-target-source.md) -
  The `/assist` read of `_getLookAtCharacter`, fed by s2c `0x00D3` and, for
  battle NPCs, s2c `0x0195`.
- [s2c 0x00E4, 0x0135 and 0x0176](net/s2c-00e4-0135-0176.md) -
  Weapon hide flag and selector, named `scb` effect start and one-packet item
  work update.
- [Chat outbound header and fixed value](net/chat-outbound-header.md)
- [Map 0x01C8 caller inputs](net/recruitment-1c8-caller-inputs.md)
- [PartyRootWidget edit-state entry](net/party-root-edit-state-entry.md)
- [Friend list and blacklist requests and replies](net/friend-and-blacklist-replies.md)
- [Friend list and ignore list window rows](net/friend-and-ignore-list-rows.md)
- [Friend list and blacklist add and remove](net/friend-and-blacklist-edits.md)
- [Friend list and blacklist text rows](net/friend-and-blacklist-text-rows.md)
- [Rapture container walk gates](net/rapture-walk-gate-state.md)
- [Map 0x00E2 selector and state writes](net/e2-selector-state.md)
- [Map 0x00E3 state index](net/e3-state-index.md)
- [Map 0x00E5 field staging](net/e5-field-staging.md)
- [Map 0x00E5 countdown consumer](net/e5-countdown-consumer.md)
- [Countdown popup per-frame update](net/countdown-popup-update.md)
- [Group work request source and current-group consumer](net/group-work-request-and-current-consumer.md)
- [Map 0x017B shadow flag state](net/shadow-flag-state.md)
- [Map 0x0179 snapshot input](net/status-snapshot-input.md)
- [Chocobo rental state and widget callback](net/chocobo-rental-state.md)
- [Aetheryte achievement index boundary](net/aetheryte-achievement-index.md)
- [Opcode translation table](net/opcode-translation-table.md)
- [Packet dispatch router](net/packet-dispatch-router.md)
- [Network consumer vtables and packet flow](net/packet-header-candidates.md)
- [Message-ID selector and create path](net/message-id-dispatch-and-create.md)
- [0x017C block and object path](net/high-017c-object-builder.md)
- [Native record construction sites](net/record-construction-sites.md)
- [Native record consumer sites](net/record-consumer-sites.md)
- [Four-case payload consumer](net/payload-c8-cb-consumer.md)
- [Word-match helper family](net/word-match-helper-family.md)
- [State-ID transition helper](net/state-id-transition-helper.md)
- [ID acceptance guard](net/id-acceptance-guard.md)
- [Wrapper output attachment](net/wrapper-output-attach.md)
- [Setup record builders](net/setup-record-builders.md)
- [Record detail and buffer constructor](net/record-detail-and-buffer-constructor.md)
- [Stream buffer and node helpers](net/stream-buffer-and-node-helpers.md)
- [Stream record dispatch and builders](net/stream-record-dispatch-builders.md)
- [Stream record helper split](net/stream-record-helper-split.md)
- [Stream record parser pair](net/stream-record-parser-pair.md)
- [Stream pump and state path](net/stream-pump-and-state.md)
- [Zone link loss error rows](net/zone-link-loss-error.md)
- [Zone link keepalive and failure](net/zone-link-keepalive.md)
- [Zone Down callback implementers and slot-only opcodes](net/zone-down-callback-implementers.md)
- [Lobby and chat slot-only opcodes](net/lobby-chat-slot-only-opcodes.md)
- [Zone Up send gate](net/zone-up-send-gate.md)
- [Socket kind selection](net/socket-kind-selection.md)
- [Socket thread and poller](net/socket-thread-and-poller.md)
- [Lobby request callback slots](net/lobby-request-callback-slots.md)
- [Boot version check and patch list](net/boot-version-check-and-patch-list.md)
- [Boot, updater, login and game process hand-off](net/boot-login-game-handoff.md)
- [Login window host contract](net/login-host-contract.md)
- [Sqex::Http client in the game executable](net/sqex-http-client.md)
- [Lobby dial refusal, error 15001 details and error text suffix](net/lobby-dial-refusal-and-error-text-suffix.md)
- [Lobby reply errors and the name confirmation screen](net/lobby-reply-error-classification.md)
- [Lobby character operation request and reply](net/lobby-character-operation.md)
- [Lobby refusal of character make or delete](net/lobby-make-delete-refusal.md) -
  The pending boot command after an error reply, stuck codes and dropped
  commands.
- [Character list after a delete or rename](net/lobby-delete-list-refresh.md) -
  The new list request, roster replacement and rename follow-up.
- [In-game patch phase and version check](net/ingame-patch-version-check.md) -
  The `gamemode` entry condition, the ver01 request, the accepted answers and
  the failure dialogs.
- [Return to the lobby after logout](net/lobby-logout-return.md) - The stored
  lobby address, dial arguments, session resubmission and the screen reached.
- [Lobby service account list](net/lobby-service-account-list.md) - `0x000C`
  fields, the region byte, account choice and the `0x0005` and `0x0003` fields.
- [Lobby login queue](net/lobby-login-queue.md)
- [Lobby connection loss](net/lobby-connection-loss.md)
- [Lobby character appearance string](net/lobby-character-appearance-string.md)
- [Lobby world list and import list records](net/lobby-world-list-records.md) -
  `0x0015` and `0x0016` layout, accumulation, row order and the world selection
  skip.
- [Lobby game login reply and the world connections](net/lobby-game-login-handoff.md)
- [Lobby client timeouts and keepalive](net/lobby-client-timing.md)
- [Character make request blob](net/lobby-chara-make-blob.md)
- [Named group record routes](net/named-group-record-routes.md)
- [Named group apply and group chat display type](net/named-group-apply-and-chat-type.md)
- [Stream receive entry path](net/stream-receive-entry.md)
- [Signed delta helper](net/dispatch-delta-helper.md)
- [Local pair constructor variants](net/local-pair-constructors.md)
- [Stream selection helpers](net/stream-selection-helpers.md)
- [Staged-object size branches](net/staged-result-ownership.md)
- [Receiver class inventory](net/receiver-class-inventory.md)
- [Hamlet result payload parsers](net/hamlet-result-payloads.md)
- [Receiver dispatch through ActorImpl](net/actorimpl-receiver-dispatch.md)
- [Receiver gates](net/receiver-gates.md)
- [SEQ-005 receiver gates](net/seq005-receiver-gates.md)
- [s2c 0x018D client consumer](net/s2c-018d-client-consumer.md)
- [s2c 0x0190 persistent consumer](net/s2c-0190-persistent-consumer.md)
- [s2c 0x0193 native state](net/s2c-0193-native-state.md)
- [SyncWriter wire format](net/sync-writer.md)
- [SyncWriter class remainder and stream writer slots](net/sync-writer-classes.md)
- [Work ErrorMessage class and work-update fault handling](net/work-error-message.md)
- [Actor work completion targets](net/actor-work-completion-targets.md)
- [Actor work request queue and early update caching](net/work-request-queue.md)
- [Actor work apply order and readiness](net/actor-work-apply-order.md) - Writer
  staging, work state, early-stream replay, the deferred updater queue and paged
  arrays
- [Actor work apply gate: manager map and predicate](net/actor-work-apply-gate.md)
- [Weather transition runtime](net/weather-transition-runtime.md)
- [Three-city weather resource selection](net/city-weather-selection.md)
- [Music packet control](net/music-control-runtime.md)
- [FFXIV 1.x wire evidence](net/wire-protocol.md)
- [Work-field evidence index](net/work-field-evidence-index.md)
- [Work-field inventory](net/work-field-inventory.md)

## Resources and file formats

- [TimeLine weather-condition evaluator](resource/timeline-weather-condition.md)
- [Three-city clear/rain resource inputs](resource/city-weather-direct-inputs.md)
- [Three-city authored weather catalog](resource/city-weather-catalog.md)
- [Three-city rain package census](resource/city-rain-package-census.md)
- [Gridania's original Halloween weather](resource/gridania-halloween-weather-restoration.md)
- [Historical Starlight weather inputs](resource/historical-starlight-weather-inputs.md)
- [Seasonal atmosphere reconstruction in native memory](resource/seasonal-memory-reconstruction.md)
- [Seasonal model and material bindings](resource/seasonal-model-material-bindings.md)
- [Ordinary format-6 STMS payload lanes](resource/stms-ubyte4-payload.md)
- [PRAM packed render-state consumers](resource/pram-packed-render-state.md)
- [Character material pixel shaders and colour flow](resource/chara-material-shader-colour-flow.md)
- [Shader container fields and program selection](resource/shader-container-program-selection.md)
- [Chara engine samplers and light inputs](resource/chara-engine-samplers-and-light-inputs.md)
- [Character lighting model](resource/chara-lighting-model.md)
- [Present blit gamma and dither](resource/present-gamma-blit.md)
- [Chara global texture names](resource/chara-global-texture-names.md)
- [Ambient Garlean fleet visibility boundary](resource/ambient-garlean-fleet.md)
- [Bitmap font container](resource/bitmap-font-container.md)
- [Bitmap font glyph consumers](resource/bitmap-font-glyph-consumers.md)
- [Bitmap font text bytes and glyph keys](resource/bitmap-font-text-key-consumers.md)
- [Bitmap font multibyte numeric key handoff](resource/bitmap-font-multibyte-key-consumers.md)
- [Bitmap font metric consumers](resource/bitmap-font-metric-consumers.md)
- [Bitmap font scalar advance consumers](resource/bitmap-font-scalar-advance-consumers.md)
- [Bitmap font tab advance](resource/bitmap-font-tab-advance.md)
- [Bitmap font runtime bridge consumers](resource/bitmap-font-runtime-bridge-consumers.md)
- [Bitmap font source request](resource/bitmap-font-source-request.md)
- [Sqwt FontSize property bridge](resource/sqwt-font-size-property-bridge.md)
- [Sqwt FontType property bridge](resource/sqwt-font-type-property-bridge.md)
- [Sqwt FontEdge property bridge](resource/sqwt-font-edge-property-bridge.md)
- [Sqwt markup numeric font properties](resource/sqwt-markup-font-numeric-properties.md)
- [Sqwt qualified property lookup](resource/sqwt-qualified-property-lookup.md)
- [Sqwt conditional numeric font preprocessing](resource/sqwt-numeric-font-preprocessing.md)
- [Sqwt plain text reference lookup](resource/sqwt-plain-text-reference-lookup.md)
- [Text word filter and ASCII no-match output](resource/text-word-filter.md)
- [Rich-string entry count controls](resource/rich-string-entry-counts.md)
- [Rich-text sheet and case handlers](resource/rich-text-sheet-and-case-handlers.md)
- [Rich-text colour tokens](resource/rich-text-colour-tokens.md)
- [Rich-text global parameter vector](resource/rich-text-global-parameters.md)
- [Rich-text soft hyphen](resource/rich-text-soft-hyphen.md)
- [Battle log line path](resource/battle-log-line-path.md)
- [Noun processors](resource/noun-processors.md) - Japanese, German, French
  and Chinese counted nouns, their metadata columns and token 0x34.
- [Sheet cache load modes and eviction](resource/sheet-cache-load-modes.md) -
  Cache and type attributes, eviction, offset counts and repeated sheet names.
- [Text processor tokens and line breaks](resource/text-processor-tokens.md) -
  Icon tokens, page break, non-breaking substitutes and line-break delimiters.
- [LogWidget window placement](resource/log-widget-window-placement.md) -
  Native numbering and stacking of the second log window.
- [Window position persistence](resource/window-position-persistence.md) - The
  writer, save triggers, gate byte and off-screen reset of saved positions.
- [Sqwt form and template path resolution](resource/sqwt-form-locale-resolution.md)
- [Sqwt markup element factors](resource/sqwt-markup-factors.md) - Element name to factory
  tables, build and apply order, and what an unknown name does.
- [Sqwt trigger conditions and actions](resource/sqwt-trigger-conditions.md) - Match
  and value comparison rules, action order, and why no Setter is restored.
- [Sqwt input binding markup and gesture matching](resource/sqwt-input-bindings.md) - Attribute
  grammar, name tables, match rule per gesture class and binding walk order.
- [Sqwt binding core](resource/sqwt-binding-core.md) - Binding modes, source resolution,
  first and change transfer, and the text coercion table.
- [Sqwt animation timeline runtime](resource/sqwt-animation-timeline.md) - Spans, automatic
  Duration, repeat, auto-reverse, completion, and Begin, Stop, Pause and Resume.
- [Sqwt virtualizing items and container generators](resource/sqwt-virtualizing-items.md) - Row
  extents, realisation pass, container pool, and add, remove and select rules.
- [Sqwt scroll extent and offset rules](resource/sqwt-scroll-extent.md) - Units, offset clamp,
  step sizes, scroll bar join, offset animation and the reveal rule.
- [Sqwt script property bridge](resource/sqwt-script-property-bridge.md) - How widget
  scripts set and get properties and send storyboard commands.
- [World draw lists and scene commands](resource/world-draw-lists-and-scene-commands.md)
- [Sqwt draw command list](resource/sqwt-draw-commands.md) - Record layouts, hand-off to the
  scene thread, clip, colour and matrix rules, paint order and batching.
- [Sqwt binding converter parameter](resource/sqwt-binding-converter-parameter.md)
- [Sqwt binding source arms](resource/sqwt-binding-source-arms.md)
- [Sqwt style animation reverse binding](resource/sqwt-style-reverse-binding.md)
- [Sqwt Window style and template event order](resource/sqwt-window-trigger-order.md)
- [Standard MainMenu Warp CommonAsk initial focus](resource/sqwt-commonask-initial-focus.md)
- [Sqwt bound targets for discrete property keyframes](resource/sqwt-keyframe-target-binding.md)
- [Sqwt desktop relative source](resource/sqwt-desktop-relative-source.md)
- [Sqwt render transform](resource/sqwt-render-transform.md)
- [Sub-target guide initialization](resource/sub-target-guide-initialization.md)
- [Target cursor visual source](resource/target-cursor-visual-source.md)
- [Target-bar enmity](resource/target-bar-enmity.md)
- [Sqwt CommandParameter text grammar](resource/sqwt-command-parameter-grammar.md)
- [Sqwt CommandParameter consumer](resource/sqwt-command-parameter-consumer.md)
- [Sqwt IsEnabled literal Setter contract](resource/sqwt-is-enabled-literal-setter.md)
- [Sqwt template initial IsEnabled receiver](resource/sqwt-template-initial-enabled-receiver.md)
- [Sqwt RangeBase float ValueChanged production](resource/sqwt-range-value-changed.md)
- [Sqwt NumberInputBox integer range](resource/sqwt-number-input-box.md)
- [Sqwt NumberInputBox digit grid and assets](resource/sqwt-number-input-digit-grid.md)
- [Sqwt NumberInputBox button frames](resource/sqwt-number-input-button-frames.md)
- [Sqwt ToggleButton layout minimum](resource/sqwt-toggle-button-minimum.md)
- [Sqwt NumberInputBox row measurement](resource/sqwt-number-input-row-measure.md)
- [Sqwt Grid column span measurement](resource/sqwt-grid-column-span-measure.md)
- [Sqwt arrange size and Grid star rows](resource/sqwt-arrange-slot-clamp.md)
- [Sqwt NumberInputBox pointer edit](resource/sqwt-number-input-pointer-edit.md)
- [Sqwt layout scale for the character creation windows](resource/sqwt-layout-scale.md) -
  Global and Window factor writers, and the two links behind scale 1.
- [Sqwt DoubleAnimation clock and capture](resource/sqwt-double-animation-clock.md) -
  Bounded nonrepeat timer input, current-property capture and ordering limits.
- [Sqwt DoubleAnimation Velocity](resource/sqwt-double-animation-velocity.md) -
  The span and per-sample value a set Velocity gives in place of Duration.
- [Sqwt ProgressBar template style and indicator sizing](resource/sqwt-progress-template-style.md)
- [Sqwt AnimationSkin frame clock and minimum size](resource/sqwt-animation-skin-clock.md)
- [NowLoading indicator animation](resource/nowloading-indicator-animation.md) -
  Selected six-cell loop, installed atlas and the separate native opacity timer.
- [Sqwt CellSkins texture filename selection](resource/sqwt-skin-texture-filename.md)
- [Sqwt IconControl textures](resource/sqwt-icon-control-textures.md)
- [Sqwt TimerIcon Percent](resource/sqwt-timer-icon-percent.md)
- [Sqwt TimerIcon recast inputs and elapsed text](resource/sqwt-timer-icon-recast-inputs.md)
- [Sqwt TimerLabel](resource/sqwt-timer-label.md) -
  Factory, attached property route, restart, timer dispatch, text and warning arm.
- [SystemTray ClockLabel and DateLabel](resource/system-tray-clock-and-date.md) -
  Native clock formats, timer ownership and the standard calendar layout.
- [SystemTray moon indicator](resource/system-tray-moon-indicator.md) -
  Clock-driven icon selection, installed resources and the standard control slot.
- [SystemTray weather indicator](resource/system-tray-weather-indicator.md) -
  Retained weather input, fixed and contextual icons, and current-state limits.
- [SystemTray connection labels](resource/system-tray-connection-label.md) -
  Selected Zone counters, cached decimal display, sample gate and retention.
- [SystemTray connection light](resource/system-tray-connection-light.md) -
  Tick-probe classification, qualified echo witnesses and installed sequences.
- [SystemTray support icon](resource/system-tray-support-icon.md) -
  Retained support input, packet consumers and Visible/Hidden timer cadence.
- [Sqwt font property inheritance](resource/sqwt-font-property-inheritance.md) -
  Inherited font copies and the deferred style application scope.
- [Sqwt text colour lanes](resource/sqwt-text-colour-lanes.md) -
  Control colour lane order from the drawing peer to the bitmap font shaders.
- [ActionMenu TimerIcon style and texture lookup](resource/action-menu-timer-icon-style.md)
- [DamagePlate numeric presentation](resource/damage-plate-numeric-presentation.md)
- [DamagePlate form rules](resource/damage-plate-form-rules.md) -
  Form path, row branches, slot ring, colour inputs, Canvas measure and Foreground.
- [Sqwt TextBlock Margin inputs](resource/sqwt-textblock-margin-inputs.md)
- [Sqwt TextBlock padding in EquipWidget](resource/sqwt-textblock-padding.md)
- [Sqwt Anime property](resource/sqwt-anime-property.md)
- [Sqwt Window command effects](resource/sqwt-window-command-effects.md) -
  Close, MoveWindow, ResizeWindow, ShowWindow and the Rapture position and size names.
- [UIElement IsVisible cell at +0x135](resource/uielement-isvisible-cell.md)
- [Sqwt property change delivery to style Triggers](resource/sqwt-property-change-delivery.md)
- [Sqwt name lookup cache](resource/sqwt-name-lookup-cache.md) -
  Per-form name cache of the script property lookup and the second log window.
- [Sqwt TabControl, ScrollViewer and TextBox parts](resource/sqwt-tab-scroll-text-parts.md)
- [Sqwt ComboBox drop-down commands](resource/sqwt-combobox-dropdown.md)
- [Sqwt ListBox constructed parts](resource/sqwt-listbox-constructed-parts.md)
- [Selector AnchoredIndex default](resource/sqwt-selector-anchored-index-default.md)
- [Sqwt `_addItem` container dispatch](resource/sqwt-add-item-container-dispatch.md) -
  ContentControl, ItemsControl and Panel arms, and the Journal detail StackPanel rows.
- [Leve detail description cells and formatter buffers](resource/sqwt-leve-detail-text-cells.md) -
  Row 4192, the stored sizes of its `xtx/guildleveText` cells, and the growth of the formatter buffers.
- [Sqwt Track and ScrollBar rectangle requests](resource/sqwt-track-rectangle-requests.md)
- [Config Slider declarations of the widget_c forms](resource/sqwt-config-slider-chs-forms.md) -
  The Operate command, the `Style_Slider_SE` key and the `common_c` Disabled toggle skin.
- [LogControl and pool feed static contract](resource/logcontrol-pool-feed.md)
- [LogControl message-wait checker and handler](resource/logcontrol-message-wait.md)
- [LogControl ordinary text lookup](resource/logcontrol-text-lookup.md)
- [Excel row cells and native f16 conversion](resource/excel-row-field-decoder.md)
- [Model LightSet construction and draw lists](resource/model-lightset-source.md)
- [ModelResourceNode LTCD light sources](resource/model-resource-light-source.md)
- [LogControl line format and category filter](resource/logcontrol-line-format.md)
- [Chat display types and the spam categories](resource/chat-display-types.md) -
  Log filter category names of the chat display types.
- [LogControl key wait, Wait0 and page advance](resource/logcontrol-key-wait.md)
- [LogControl Talker and the speaker display name](resource/logcontrol-talker-name.md)
- [NpcSay backdrop draw](resource/npcsay-backdrop-draw.md)
- [SetActorName display-name id 0 and the speaker name](resource/display-name-id-zero.md)
- [SparkleControl Source and Sequence](resource/sparklecontrol-source-sequence.md)
- [Sqwt XPath data sources](resource/sqwt-xpath-data-sources.md)
- [Sqwt UI file loading](resource/sqwt-form-file-loader.md) -
  Raw reader, SQEX decode, fallback order, sharing and missing-file results
  per file kind.
- [Sqwt pad help, language and PSN custom controls](resource/sqwt-custom-icon-controls.md) -
  How IntData.Value0 becomes an icon ID, how values accumulate, and why the
  PSN labels stay hidden.
- [User data files: macros, creation saves and their encoding](resource/user-data-files.md) -
  The `mcr0` macro stream, the `.cmb` name rules and field map, SimpleString
  and ShuffleString rules, bad file behaviour and what reaches the server.
- [User and system config store files](resource/user-config-store-files.md) -
  Directories, startup and login order, encoding, parser and serializer rules,
  missing and damaged file handling, save triggers and write method of
  config.sys, game, ui and the .cmb slots.
- [Log module page store, log files and the UI string table](resource/log-module-page-store.md) -
  LogModule ring of 20 pages of 60 lines, read and eviction rules, the
  `log/%08x.log` file format and its loss cases, and the RaptureStringTable
  pending text queues.
- [Text macro encoder and placeholder replacement](resource/text-macro-encoder.md) -
  Tag registry, grammar, operand and integer encoding, errors and callers of
  the tag notation compiler, and the replacement rules of
  `_replaceMacroCodeString`.
- [Font backend selection](resource/font-backend-selection.md) -
  BitmapFont or OsFont choice, FontSize scaling, `@N` sizes and missing
  glyphs.
- [Async work module and its task queues](resource/async-work-module.md) -
  Unreferenced one-thread job runner, its queues, task lifecycle and the
  unused XAML parse tasks.
- [Component::Xml DOM parser dialect](resource/component-xml-parser.md) -
  Scan states, text, tag, attribute, entity and error rules, node layout and
  callers of the client XML parser.
- [MiniMap base tiles](resource/minimap-base-tiles.md)
- [Map navigation load centre and scale](resource/map-navigation-load-centre-and-scale.md)
- [MiniMap direction properties and view cone](resource/minimap-direction-and-view-cone.md)
- [MiniMap marker entries](resource/minimap-marker-entries.md)
- [Bitmap font texture consumers](resource/bitmap-font-texture-consumers.md)
- [Bitmap font shader consumers](resource/bitmap-font-shader-consumers.md)
- [Bitmap font flag-bit-0x02 shader consumers](resource/bitmap-font-edge-shader-consumers.md)
- [Bitmap font text dispatch and edge parameters](resource/bitmap-font-edge-text-dispatch.md)
- [Bitmap font census and text sources](resource/bitmap-font-census-and-text-sources.md)
- [Model Pixel shadow parameters](model-pixel-shadow.md)
- [Projection shadow map operands and defaults](resource/projection-shadow-map.md)
- [Model vertex Bool submission](model-vertex-bool.md)
- [Vertex declaration descriptor lanes](vertex-declarations.md)
- [Large coffer action families](resource/coffer-action-families.md)
- [Bowl of Embers fire-ring layout](resource/ifrit-bowl-ring.md)
- [Thornmarch ring layout controls](resource/thornmarch-ring-layout.md)
- [Raid cutscene numeric actor records](resource/raid-cutscene-actor-records.md)
- [Khimaira action-bank boundary](resource/khimaira-action-bank-boundary.md)
- [m055 and m012 action-bank boundary](resource/aurum-action-bank-boundary.md)
- [Garuda battlefield atmosphere](resource/garuda-battlefield-atmosphere.md)
- [Application scheduling observations](resource/application-hierarchy.md)
- [BG-object embedded schedulers](resource/bgobj-embedded-schedulers.md)
- [BGChip model resource binding](resource/bgchip-model-binding.md)
- [BGChip resource setup and Attribute physics](resource/bgchip-instance-resource-setup.md)
- [Selected floor import and native rendering contract](resource/floor-import-contract.md)
- [Selected floor material alpha and clipping](resource/floor-material-alpha.md)
- [Background water material inputs](resource/bg-water-material-inputs.md)
- [Wind sway of plants and other waving models](resource/wind-sway.md)
- [Attribute resource and native physics registration](resource/attribute-resource-and-scene-binding.md)
- [Layout physics shapes: creators, groups, flags and shape words](resource/layout-shape-groups-and-flags.md)
- [PHB branching tree consumers](resource/phb-branching-tree.md)
- [PHB surface filter and query fields](resource/phb-surface-and-query-fields.md)
- [SceneThreadImpl world lifetime](resource/scene-thread-world-lifetime.md)
- [Scene frame-rate setting consumer](resource/scene-frame-rate-setting.md)
- [DivideMap block activation](resource/layout-block-activation.md)
- [Layout manager block selection](resource/layout-block-streaming.md)
- [Layout residency modes, name pairs, radius and release](resource/layout-block-residency.md)
- [Layout block release, manager readiness and the seam join](resource/layout-residency-and-seam-join.md)
- [Class metadata](resource/class-metadata.md)
- [City seasonal weather selectors](resource/city-seasonal-weather-selectors.md)
- [Gridania and Ul'dah Halloween owners](resource/city-halloween-owner-joins.md)
- [City Halloween member keys and context qualification](resource/city-halloween-member-context-joins.md)
- [TimeLine SCB resource source and result](resource/timeline-scb-resource-binding.md)
- [ACB and MCB container layouts](resource/acb-mcb-container-layouts.md)
- [City TimeLine record delivery and SCB relocation](resource/city-timeline-record-delivery.md)
- [TimeLine activation caller and inherited context](resource/timeline-activation-context.md)
- [Three-city interior Halloween owners](resource/city-interior-halloween-owner-joins.md)
- [ShowHideClip registration and value dispatch](resource/showhide-clip-dispatch.md)
- [BGParts instance flags and display updates](resource/bgparts-display-flag.md)
- [Three-city interior winter-family owners](resource/city-winter-owner-joins.md)
- [Ul'dah Halloween material dispatch](resource/uldah-halloween-material.md)
- [Limsa seasonal weather extension boundary](resource/limsa-seasonal-weather-extension.md)
- [Region weather resource rows](resource/region-weather-resource-rows.md)
- [Region 103 layout census](resource/region-103-layout-census.md)
- [Region 103 layout children census](resource/region-103-field-children-census.md)
- [Private-area region layouts](resource/private-area-region-layouts.md) -
  room translations and collision extents of regions 202, 204, 205 and 209.
- [Weather layout resource shape](resource/weather-drawenv-resource-shape.md)
- [Weather layout effects and roof fade](resource/weather-layout-effects.md) -
  VFX placed by each weather layout, lightning timing and placement, model
  texture and shader inputs, and the indoor and weather change fades.
- [Weather, sky and fog environment path](resource/weather-sky-fog-environment-path.md)
- [Weather fog parameters and fog mix](resource/weather-fog-parameters.md)
- [Vertical fog enable, curves and blend](resource/vertical-fog-clip-and-enable.md)
- [ScreenEnv Glare clip and the pixel tail tone constants](resource/screen-env-glare-latitude.md)
- [Post effect chain, filter enables and target effects](resource/post-effect-chain.md)
- [Fade record and the PlaneFade filter](resource/plane-fade-scene-record.md) -
  Record route, fade object fields, linear ramp, blend factors and the draw
  position between actor windows and the desktop tree.
- [Sky layout census and celestial sphere constants](resource/sky-celestial-layout-census.md)
- [Sun and moon node orientation](resource/sun-moon-orientation.md)
- [Lesser moon orbit and meteor group visibility](resource/sky-lesser-moon-and-meteors.md)
- [Rotation basis, Euler order and camera clips](resource/rotation-basis-and-camera-quake.md) -
  The Rx Ry Rz helper order, the look-at basis and its vertical cases, moon node
  composition, cut camera roll and the quake, near/far and offset clips.
- [Weather light curve container shape](resource/weather-light-curve-container-shape.md)
- [Zone lighting source and time of day](resource/zone-lighting-source-and-time-of-day.md)
- [Layout named points and instance lookup](resource/layout-named-points-and-instance-lookup.md) -
  PositionMarker and EnemyPath creators and why map object numbers reach only
  UnitTree instances.
- [Map object state after zone-in](resource/map-object-state-after-zone-in.md) -
  What a late client can recover of door and lift scheduler state.
- [Map object init natives and the background scheduler
  wait](resource/map-object-scheduler-wait.md) - `_initAsMapObj`, `_isMapObj`
  and what completes `_waitForBgSchedulerFinished`.
- [Map world coordinates and markers](resource/map-world-coordinates-and-markers.md) -
  The world to map transform and the input of each map marker list.
- [Resource load queue](resource/resource-load-queue.md) - Resource load queue,
  states and failed loads.
- [SetMap layout and actor inputs](resource/setmap-layout-and-actor-inputs.md) -
  Region rebuild results, zones that force a rebuild and the visible character cap.
- [MTB layer playback](resource/mtb-layer-playback.md) - MTB layer time, looping,
  mixing order and the budget pass.
- [Layout time and weather switches](resource/layout-time-and-weather-switches.md) -
  Layout objects the client switches by time of day and weather.
- [Eorzea clock source](resource/eorzea-clock-source.md)
- [Music levels and weather ambience](resource/music-modes-and-weather-ambience.md) -
  SetMusic level and stringendo modes, the mounted level driver and how layout
  ambient sounds and weather layouts are selected.
- [Weather runtime operands and defaults](resource/weather-runtime-defaults.md)
- [City seasonal root effects](resource/city-seasonal-root-effects.md)
- [Limsa fireworks scheduler bindings](resource/limsa-fireworks-scheduler-bindings.md)
- [SCB parsing and clip construction](resource/scb-clip-factory-composition.md)
- [Global MotionClip factory and RIDTBL names](resource/combat-motion-name-provider.md)
- [Motion name lookup and native request](resource/motion-resource-request.md)
- [Actor reference-resource construction and lookup](resource/actor-motion-resource-provider.md)
- [Cut motion tree loader](resource/cut-motion-tree-loader.md)
- [Action queue SCB and Scheduler handoff](resource/action-queue-scheduler-handoff.md)
- [Action queue FindVins input profile](resource/action-queue-findvins-input.md)
- [Scheduler parser directory input](resource/scheduler-parser-directory-input.md)
- [Court in the Sands cutscene actor records](resource/court-sands-cutscene-actor-records.md)
- [Cut scheduler clip layout](resource/cut-scheduler-clip-layout.md)
- [Cutscene caption and actor-class inputs](resource/cut-caption-actor-bindings.md)
- [Cut actor-class appearance requests](resource/cut-actor-class-update.md)
- [Cut ProxyActor constructed names](resource/cut-proxy-actor-names.md)
- [Cut collision clip corpus](resource/cut-collision-clip-corpus.md)
- [Grand Company cut preview owners](resource/grand-company-cut-preview-owners.md)
- [Cut scheduler preview setup consumer](resource/cut-preview-setup-clip.md)
- [Background setup registration and construction](resource/cut-background-setup-construction.md)
- [Background setup leading inputs](resource/cut-background-setup-inputs.md)
- [Preview event and callback arguments](resource/cut-preview-event-consumer.md)
- [Cut scheduler clip class census](resource/cut-scheduler-clip-class-census.md)
- [Rapture loop, effect, sound and sky clips with their layout twins](resource/rapture-loop-effect-sound-sky-clips.md)
- [Rapture facial, physics and character attribute clips](resource/rapture-facial-physics-chara-clips.md)
- [Rapture background and environment clips](resource/rapture-bg-environment-clips.md)
- [Cut::Plugins motion, label, constraint and position clips](resource/cut-plugins-motion-constraint-clips.md)
- [Cut::Plugins schedule actor classes and model lifetime clips](resource/cut-plugins-actor-classes.md)
- [Cut scheduler core classes](resource/cut-scheduler-core-classes.md)
- [Rapture battle and look-at clips](resource/rapture-battle-and-look-at-clips.md)
- [Cutscene runtime owners and listeners](resource/cutscene-runtime-owners.md)
- [Cut Plugins render clips](resource/cut-plugins-render-clips.md)
- [Cut Plugins physics, wind, sound and culling clips](resource/cut-plugins-physics-sound-clips.md)
- [Cut Plugins script-facing clips](resource/cut-plugins-script-clips.md)
- [Cut scheduler status and parameter clips](resource/cut-status-and-parameter-clips.md)
- [Cut scheduler track gate, RandomClip and register clips](resource/cut-track-gate-random-and-register-clips.md)
- [Cut scheduler ActionCall clip](resource/cut-action-call-clip.md)
- [Cut scheduler clip payloads](resource/cut-scheduler-clip-payloads.md)
- [Cut scheduler clip payloads, ranks 7 to 13](resource/cut-scheduler-clip-payloads-ranks-7-13.md)
- [Cut scheduler clip payloads, ranks 14 to 22](resource/cut-scheduler-clip-payloads-ranks-14-22.md)
- [Cut scheduler clip timing](resource/cut-scheduler-clip-timing.md)
- [Cut scheduler actor and utility clips](resource/cut-actor-utility-clips.md)
- [Cut scheduler light and shadow clips](resource/cut-scheduler-light-shadow-clips.md) -
  LightAddClip, the three shadow clips and RaptureLightActorClip.
- [Cut light sets and their motion](resource/cut-light-set-and-motion.md)
- [Cut weather light override](resource/cut-weather-light-override.md) - how a
  cut turns weather light off for scenery, how it returns, and which cuts do so.
- [Near and far view range pairs](resource/view-range-pairs.md)
- [Cut scheduler equipment and weapon clips](resource/cut-scheduler-equip-and-weapon-clips.md)
- [Cut begin viewport flag and time-of-day switch](resource/cut-begin-viewport-and-clock.md)
- [Cut clip alternate clock writes](resource/cut-clip-clock-writes.md)
- [Cut camera CCB container and rig evaluation](resource/cut-camera-ccb.md)
- [DrawEnv texture-binding boundary](resource/draw-env-texture-binding-boundary.md)
- [Limsa rain DrawEnv and VFX inputs](resource/limsa-rain-presentation.md)
- [Dynamic-cast class hierarchies](resource/dynamic-cast-hierarchies.md)
- [Dungeon layout timeline corpus](resource/dungeon-layout-timeline-corpus.md)
- [Ferry door schedulers](resource/ferry-door-schedulers.md)
- [Ferry scene inventory](resource/ferry-scene-inventory.md)
- [GTEX and PWIB loader fields](resource/gtex-pwib-loader.md)
- [SEDBRES directory semantics](resource/res-directory-semantics.md)
- [Scene resource nodes, deferred steps and memory budgets](resource/scene-resource-nodes-and-budgets.md)
- [WRB vertex declaration boundary](resource/wrb-vertex-declaration.md)
- [WRB version predicate and component flag](resource/wrb-version-component-flag.md)
- [Bounded SKL record and hierarchy framing](resource/skeleton-bone-framing.md)
- [Bounded SKL constructor-pose transforms](resource/skeleton-constructor-pose.md)
- [Skeleton record fields and Cib block readers](resource/skeleton-record-and-cib-blocks.md)
- [Skeleton hierarchy composition paths](resource/skeleton-hierarchy-composition.md)
- [Bounded SKL constructor quaternion recovery](resource/skeleton-quaternion-recovery.md)
- [Bounded skeleton Joint association and name lookup](resource/skeleton-joint-access.md)
- [Skeleton container parent indices](resource/skeleton-embedded-container-parents.md)
- [Bounded skeleton constructor affine inverse](resource/skeleton-constructor-affine-inverse.md)
- [Bounded skeleton Joint and output access](resource/skeleton-joint-output-access.md)
- [Selected mesh ENVD producer](resource/mesh-envelope-producer.md)
- [WRB model chunk readers and GTEX formats](resource/wrb-model-chunk-readers.md)
- [Bounded skeleton output-pointer initialization](resource/skeleton-output-pointer-initialization.md)
- [Bounded skeleton output Float4 submission](resource/skeleton-output-float4-submission.md)
- [Model draw-context matrix registers](resource/model-draw-context-matrix-registers.md)
- [InstallUnpacker](resource/install-unpacker.md)
- [Launcher startup patch addresses](resource/launcher-startup-patch-addresses.md)
- [Magitek circle geometry](resource/magitek-circle-geometry.md)
- [Man300 cutscene actor records](resource/man300-scene-actor-records.md)
- [Man304 cutscene actor records](resource/man304-scene-actor-records.md)
- [Man308 cutscene actor records](resource/man308-scene-actor-records.md)
- [Man402 cutscene actor records](resource/man402-scene-actor-records.md)
- [Man406 cutscene actor records](resource/man406-scene-actor-records.md)
- [Mandragora m521 asset boundary](resource/mandragora-asset-boundary.md)
- [MurmurHash2](resource/murmur2.md)
- [Monster action scheduler corpus](resource/monster-action-scheduler-corpus.md)
- [Bounded MTB native memory selection](resource/mtb-native-memory-selection.md)
- [Bounded MTB FixedCurve scalar sampling](resource/mtb-fixed-curve.md)
- [MTB container framing](resource/mtb-container-framing.md)
- [MTB Header scalar consumer](resource/mtb-header-scalar-consumer.md)
- [MTB SpuBinary motion blob and FixedMotionCalculator](resource/mtb-fixed-motion-calculator.md)
- [MTB curve codecs](resource/mtb-compressed-curve-codecs.md)
- [Cloth and chain dynamics](resource/cloth-chain-dynamics.md)
- [MTB scalar curve application to Joint translation](resource/mtb-joint-translation-write.md)
- [PE layout](resource/pe-layout.md)
- [PE resource and data directory census](resource/pe-resource-and-directory-census.md)
- [Process startup, main loop and shutdown order](resource/process-startup-order.md)
- [Main phase manager and phase transitions](resource/main-phase-manager.md)
- [BootupActor, BootupElement and the BootupManager form loaders](resource/bootup-actor-loaders.md)
- [Direct3D 9 device shell](resource/d3d9-device-shell.md)
- [Thread inventory and render worker pool](resource/thread-inventory.md)
- [Sqex::File file and directory helper layer](resource/sqex-file-layer.md)
- [Debug output and assert sinks](resource/debug-output-and-assert-sinks.md)
- [Updater argument envelope and patch apply steps](resource/updater-apply-steps.md)
- [Resource path producer](resource/resource-path-producer.md)
- [Native seasonal resource selection](resource/native-seasonal-resource-selection.md)
- [Stock seasonal component bindings](resource/stock-seasonal-component-bindings.md)
- [Seasonal decoration update and reset](resource/seasonal-decoration-update-order.md)
- [Native seasonal switch using existing DATs](resource/native-stock-seasonal-switch.md)
- [Qix effect resource container](resource/vfx-qix-resource-container.md)
- [VFX effect family](resource/vfx-effect-family.md)
- [Client-initiated music](resource/client-music-initiators.md)
- [Bootup logo, rating and title phases](resource/bootup-phase-owners.md) -
  Phase factory, logo and rating end conditions, and the title version text.
- [Character creation field values](resource/character-creation-field-values.md)
- [Character select status block](resource/character-select-status-block.md)
- [Character creation Appearance menu](resource/character-creation-appearance-menu.md) -
  Window picks, draft commits, sub menu Accept and Cancel and the description
  panel.
- [Character select restrictions](resource/character-select-restrictions.md) -
  Slot flags, status and world pick messages, rename and delete gates.
- [Title version labels](resource/title-version-labels.md)
- [Character creation camera elements, swatches and world marks](resource/character-creation-camera-elements.md)
- [Character creation camera input](resource/character-creation-camera-input.md) -
  What selects camera key 9, the keys that turn and zoom it, the update clock
  and why the pointer, wheel and forms do not drive it.
- [World select help phase](resource/world-select-help-phase.md)
- [Qix control module registry](resource/vfx-control-module-registry.md)
- [VFX LeafMatrixCib leaf scale](resource/vfx-leaf-matrix-scale.md)
- [VFX LeafLife and ColorRGBALeafEx](resource/vfx-leaf-life-and-color.md)
- [VFX leaf colour distance ramps, cull bounds and occlusion alpha](resource/vfx-leaf-distance-ramps-and-cull.md)
- [Qix veff data body](resource/vfx-effect-data-body.md)
- [Qix effect runtime](resource/vfx-effect-runtime.md)
- [Qix DrawResource, model shaders and render state](resource/vfx-drawresource-and-shaders.md)
- [Movie player, VFX manager phases and remaining Qix classes](resource/vfx-qix-remainder-and-movie-player.md)
- [VFX MatrixRoot mode-zero calculation](resource/vfx-root-matrix-mode-zero.md)
- [VFX matrix modes 1 and 3](resource/vfx-matrix-camera-modes.md)
- [Legacy VFX model geometry](resource/vfx-legacy-model-geometry.md)
- [Modern VFX model geometry](resource/vfx-modern-model-geometry.md)
- [VFX morph-target model geometry](resource/vfx-morph-model-geometry.md) -
  Stride 68 declaration, full semantic and usage maps, morph frame program reads,
  selector defaults and the cube-sampler texture word.
- [VFX model material values and texture requests](resource/vfx-model-material-values.md)
- [VFX model name records](resource/vfx-model-name-records.md)
- [Qix emitters and generated motion](resource/vfx-generate-emitters.md)
- [Qix unit loop, graph rewind and Genesis rebase](resource/vfx-unit-loop-rewind.md)
- [Music IDs 13 and 57 resources](resource/music-id-resources.md)
- [Music song-id resource table](resource/music-song-table.md)
- [Music song-ID names and evidence](resource/music-song-names.md)
- [Sound effect triggers](resource/sound-effect-triggers.md)
- [SSCF sound records](resource/sscf-sound-records.md)
- [Sound stream codecs](resource/sound-stream-codecs.md)
- [Sound configuration container](resource/sound-configuration-container.md)
- [Sound playback rules](resource/sound-playback-rules.md)
- [Footstep detector and ground material](resource/footstep-detector-and-ground-material.md)
- [Character action sound clip](resource/chara-action-sound-clip.md)
- [Layout sound objects](resource/layout-sound-objects.md)
- [MapLayout numeric request boundary](resource/map-layout-request-boundary.md)
- [MapLayout fields and the client code that reads them](resource/map-layout-open-fields.md)
- [Layout object creators, block tree and occluders](resource/layout-object-creators.md)
- [Layout scheduler clips and block group overrides](resource/layout-scheduler-clips.md)
- [Region auxiliary resource completion](resource/region-auxiliary-resource.md)
- [RegionInfo and LayoutInfo selection](resource/map-layout-selector.md)
- [Seasonal BG-object assets](resource/seasonal-bgobj-assets.md)
- [Float and mask instruction sites](resource/float-and-mask-sites.md)
- [Static-actor command registry](resource/static-actor-registry.md)
- [Native widget factory, kind table and UICommands dispatch](resource/native-widget-factory.md)
- [Pack, ChunkRead, and ZiPatch architecture](resource/sqpack.md)
- [Stronghold door owners](resource/stronghold-door-owners.md)
- [Transmission Tower rendering](resource/transmission-tower-rendering.md)
- [Transmission Tower shutter clock](resource/transmission-tower-shutter-clock.md)
- [UI form path strings](resource/ui-form-path-strings.md)
- [Native aetheryte list consumers](resource/native-aetheryte-list-consumers.md)

## Lua and UI

- [Movement and target input](input/movement-and-target-input.md) - Which inputs
  send a record and what stops auto-run.
- [Character and retainer name entry](input/character-name-entry.md) -
  Text box filters, length rules, placeholder surname and rename dialogs.
- [Controller configuration](input/controller-configuration.md)
- [Controller mapping and game consumers](input/controller-mapping.md)
- [Player movement command origin](input/player-movement-command-origin.md)
- [CharaElement interface attachment](input/chara-interface-attachment.md)
- [Desktop and CharaElement selection producers](input/chara-selection-producers.md)
- [Keyboard movement bindings](input/keyboard-movement-bindings.md)
- [Sqwt delivered mouse preview producer](input/sqwt-mouse-preview-producer.md)
- [Sqwt pointer route to a widget](input/sqwt-pointer-route.md) -
  Hit order, modal and disabled gates, enter and leave, Button and ListBox release.
- [Sqwt pointer cursor selection](input/sqwt-pointer-cursor-selection.md) -
  Which cursor the world, Window surface, resize edges, text boxes and other
  elements apply, and the resize mask.
- [Character creation menu pointer route](input/sqwt-creation-menu-pointer.md) -
  Menu phase form, open names, Button tags and handlers, pick effects and world
  row gate.
- [Character creation pointer joins](input/sqwt-creation-pointer-joins.md) -
  World row Click walk and delegate argument, and the open desktop join.
- [Sqwt Button focus and untargeted Command start](input/sqwt-button-focus-recipient.md) -
  Route start selection, Button focus gates, template setters and markup counts.
- [Sqwt untargeted Buttons with a local focus flag](input/sqwt-button-local-focus-flags.md) -
  Window focus redirect, null route stores and a class for each flagged Button.
- [Escape routing and key sheet selection](input/escape-key-routing.md)
- [Saved key text and slot substitution](input/key-config-substitution.md) -
  Token format, group scan, replacement, save writer and duplicate keys.
- [Window shortcut key routing](input/window-shortcut-routing.md)
- [Target shortcut key routing](input/target-shortcut-routing.md)
- [Sqwt header press, window show and the keyboard focus query](input/sqwt-press-focus-script-query.md) -
  Focus commit writes, form resolution, header attachment, show focus step and
  the unproved links.
- [Sqwt Window raise links](input/sqwt-window-raise-links.md) -
  Script keyboard focus route, focus after a hide, close or detach, modal
  registration effects and the links each raise route still needs.
- [AddressListNamingWidget name box text entry](input/address-list-naming-text-entry.md) -
  Character restriction of the name boxes, the keyboard focus they need, the
  Tab bindings and the read of an unwritten Text.
- [Log setting window openers and their press links](input/log-setting-opener-press-links.md) -
  Markup and script facts around the two openers, their route start class and
  the unproved links to the script call.
- [Sqwt TabItem header selection](input/sqwt-tab-header-selection.md) -
  Header release, selection write order, TabChanged, header placement and tab
  command steps.
- [Sqwt scroll and drag events](input/sqwt-scroll-and-drag-events.md)
- [Sqwt drag and drop pipeline](input/sqwt-drag-drop-pipeline.md)
- [Sqwt RaptureMouseDevice report provider](input/sqwt-rapture-mouse-device.md)
- [Sqex mouse numeric callback and repeat state](input/sqex-mouse-numeric-callback.md)
- [Text command parser core](input/text-command-parser.md)
- [Chat send gates and refusals](input/chat-send-gates.md) -
  Inn areas keep say, shout and emote local, script refusals and command words.
- [Popup help show and close call sites](input/popup-help-call-sites.md)
- [Popup help type 2](input/popup-help-type-2.md)
- [Config utility settings and controls](input/config-utility-settings.md)
- [Config file and selection error handling](input/config-file-error-handling.md)
- [Config System Information collection](input/config-system-information.md)
- [Game controller startup](input/game-controller-startup.md)
- [System configuration game consumers](input/system-configuration-consumers.md)
- [Screenshot capture route](input/screenshot-capture-route.md) -
  Native key codes, element request state, actor file write, chat line and the
  unproved links.
- [User macro runner](input/user-macro-runner.md) -
  How the shipped `MacroCommand.fire` script starts, steps, spaces, waits and
  stops a user macro, and why the native macro module only stores text.
- [RaptureCommands without a visible effect](input/rapture-ui-commands.md) -
  Descriptors, raisers and handlers of FocusLogWindow, BattleAlt, ShowForm,
  ChainTimerStart, TPSCameraMemorize, the target Hide and Close families and
  the names nothing handles.
- [Text input services and the IME path](input/text-input-services.md) -
  TextService slots, the TSF or IMM32 candidate source, IME window messages,
  composition in the TextBox, the Enter and line break rule, per-control
  enabling, the candidate window and the inert software keyboard.
- [Debug windows, debug callbacks and shell commands](input/debug-windows-and-shell-commands.md) -
  Which developer surfaces retail can reach: element types 16 to 19, the empty
  shell command container, `_onDebugInput`, `_onCutScenePreview` and the `//`
  chat commands behind the GM rank.
- [Widget command admission and completion](script/widget-command-completion.md)
- [Widget native property entry](script/widget-property-entry.md)
- [Materia command callback boundary](script/materia-command-dispatch.md)
- [Lua reflective call alias](script/lua-call-function-bridge.md)
- [Lua callback dispatcher 0x00CC7A90](script/lua-callback-dispatcher.md)
- [Fire contracts of state callbacks](script/state-callback-fire-contracts.md)
- [_restrictYieldFunction and thread yield restriction](script/restrict-yield-function.md)
- [Native argument failure routes](script/native-argument-failure-routes.md)
- [Multi-key async sheet load and Excel language listeners](script/sheet-async-load-and-language-listeners.md)
- [Lua class descriptor tables and native name resolution](script/lua-class-descriptor-residue.md)
- [Script control lifecycle states, key allocation and work memory pools](script/control-lifecycle-and-key-allocation.md)
- [Work descriptor residual slots: dump, swap, alternate store and member walk](script/work-descriptor-residual-slots.md)
- [Waiting callback dispatcher, thread types and cancel checker](script/waiting-dispatcher-and-thread-types.md)
- [Lua stack operator table and return marshalling](script/stack-operator-table.md)
- [Lua error raise helpers and ErrorHandler slot survey](script/lua-error-raise-and-handler-slots.md)
- [CharaBase presentation natives](script/chara-presentation-natives.md)
- [Actor placement and scheduler target natives](script/actor-placement-natives.md)
- [Yielding text lookup and its resume path](script/yielding-text-lookup.md)
- [Command admission records](script/command-admission-records.md)
- [PlayerBase leftover natives](script/player-leftover-natives.md)
- [NpcBase state query natives](script/npc-state-query-natives.md)
- [_getHydaelynDay, its calendar siblings and _canStealth](script/hydaelyn-day-and-stealth-natives.md)
- [Hamlet defense natives and result payloads](script/hamlet-defense-natives.md)
- [Enmity query and chara iteration natives](script/enmity-and-chara-iteration-natives.md)
- [Temporary item and group lookup natives](script/chara-temporary-item-group-natives.md)
- [CharaBase sub-stat and gear natives](script/chara-sub-stat-natives.md)
- [CharaBase stat codec natives](script/chara-stat-codec-natives.md)
- [LuaControl list userdata](script/luacontrol-list-userdata.md)
- [Lua GC module controller](script/lua-gc-controller.md)
- [Frame task phase table](script/frame-task-phase-table.md)
- [Lua bootstrap chunks and standard library globals](script/lua-bootstrap-chunks.md)
- [Plain type with no value and the startCutScene scan](script/plain-type-arity-cutscene-scan.md)
- [Widget work members](script/widget-work-members.md)
- [StatusEffectWidget lifecycle](script/status-effect-widget-lifecycle.md)
- [DesktopWidget](script/desktop-widget.md)
- [`_onLoop` interval scheduler](script/loop-interval-scheduler.md)
- [Target selection receivers and player work](script/target-selection-receivers.md)
- [Target caption text](script/target-caption-text.md)
- [Player LogControl producers and English row availability](script/logcontrol-player-producer.md)
- [WorldMaster message-pool text lookup](script/worldmaster-message-pool.md)
- [SendLog sink chain](script/sendlog-sink-chain.md)
- [ActorBase text-source initialization](script/actor-base-text-source.md)
- [Bazaar client refusals and input limits](script/bazaar-client-refusals.md)
- [Player trade refusal texts and client gates](script/player-trade-refusals-and-gates.md) -
  WorldMaster trade rows, offer and cancel gates and unchecked item states.
- [Retainer menus, hire dialog and transfer gates](script/retainer-menus-hire-and-transfer-gates.md) -
  Menu choices and return codes, hire prompts, name box limits and the transfer
  predicate.
- [Direct purchase widget helper contract](script/direct-purchase-widget-contract.md)
- [Virtual-item creation completion](script/virtual-item-creation.md)
- [Item modifier block and normalItemWork](script/item-modifier-work.md)
- [Widget string call sites](script/widget-string-call-sites.md)
- [Actions and Traits menu contract](script/actions-traits-menu.md)
- [Seven-job actions and acquisition state](script/job-action-acquisition.md)
- [Seven-job action grant evidence](script/job-action-grants.md)
- [Equipment soul-crystal controls and refresh](script/equipment-soulstones.md)
- [Examine equipment and profile presentation](script/examine-equipment.md)
- [Attributes magic values and important items](script/status-attributes-key-items.md)
- [Player achievement titles](script/player-achievement-titles.md)
- [LPB corpus](script/lpb-corpus.md)
- [LPB format and filename cipher](script/lpb-format.md)
- [Lua actor class construction](script/lua-actor-class-construction.md)
- [LuaActorImpl slot map](script/lua-actor-impl.md)
- [Guildleve actor initialization route](net/guildleve-initializer-route.md)
- [Lua bytecode format](script/lua-bytecode-format.md)
- [Lua class registry](script/lua-class-registry.md)
- [Native class registration parents](script/native-class-registration-parents.md)
- [Group control name selection](script/group-control-name-selection.md)
- [Group invitation relation and confirm answer](script/group-invitation-relation.md) -
  relation group 50001 work fields, the prompt chain and the 24303 answer.
- [Script class definition and repeat definition](script/define-class-repeat-definition.md)
- [Script require of an already recorded name](script/require-reentry.md) -
  self-require and same-thread cycles, record insert and erase sites, the file
  path name and the Achievements row script route.
- [Judge sheet globals](script/sheet-globals.md)
- [Chat log window, name plates and text path](script/chat-log-window-and-nameplate.md)
- [Work update callback consumers](script/work-update-callbacks.md)
- [CharaBaseClass nameplate visibility requests](script/chara-nameplate-visibility.md)
- [Native tag member handling](script/work-tag-handling.md)
- [Work member type descriptors](script/work-type-descriptors.md)
- [Work arrays of nesting members](script/work-nesting-arrays.md) -
  element capacity and layout, group control construction and `_onInit`, the
  holder release, the group name of text row 33626 and the element property
  path strings.
- [Work-callback readiness gate](script/work-callback-readiness-gate.md)
- [DesktopWidget user config reads](script/desktop-user-config-reads.md)
- [Main menu command route](script/main-menu-command-route.md)
- [ExpPopup raise and form](script/exp-popup-raise.md)
- [Timed inform widgets](script/timed-inform-widgets.md)
- [Craft recipe list after a declined confirm](script/craft-recipe-selection.md) -
  the unresponsive list on the recomp build, its bytecode cause and the local
  levequest quantity relation.
- [Command admission, queries and cancel](script/command-admission-state.md)
- [Script number conversion and arithmetic](script/number-conversion-semantics.md)
- [Item sheet fields of the item record](script/item-sheet-record-fields.md)
- [Item package client model](script/item-package-client-model.md)
- [Native action equip widget: command sheet reads and list filter](script/native-action-equip-widget.md)
- [Native action equip widget: cost point bars and the constance slot read](script/native-action-equip-cost-bars.md)
- [Achievement reward parents, category lists and step lists](script/achievement-reward-parents-and-list-steps.md)
- [Native search for command refusal text IDs](script/refusal-text-id-native-scan.md)
- [Form operators](script/form-operators.md) -
  Native objects of seven widget forms: creation by name, slot contract,
  command routing, and the control writes of the player bar, own profile,
  selector and player detail windows.
- [Native bonus point and error dialog widgets](script/native-dialog-and-bonus-widgets.md) -
  The unfinished native bonus point windows, the fixed-text error dialog, the
  widget task tick and the queued item sheet reader with its record fields.
- [Native social and support desk widgets](script/native-social-and-support-widgets.md) -
  Openers, sample rows, button rules and close rules of seven unfinished C++
  windows.
- [DesktopWidget container and WidgetBase natives](script/desktop-widget-container-natives.md) -
  Container size, pending record to widget, widget destruction, lock-on image,
  name search and parent link rules.
- [Character popup entry gate and attachment](script/popup-entry-gate.md) -
  The desktop and shutdown test, the element name rule, colours and number.
- [Chat display type map: colour, layout and tabs](script/chat-display-type-map.md) -
  Complete map from the 16-bit display type of a log line to its text row,
  colour slot or literal colour, layout and default tabs, with types that have
  no row, type 0x1D, the unread per-type queues, the received-name completion
  byte 0x0132F818 and text id 0x0E98.

## Type notes

- [Type evidence notes](types/ffxivgame/README.md)
- [Type note 0x00006ab0](types/ffxivgame/0x00006ab0.md)
- [Type note 0x000089f0](types/ffxivgame/0x000089f0.md)
- [Type note 0x0000a510](types/ffxivgame/0x0000a510.md)
- [Type note 0x0000d300](types/ffxivgame/0x0000d300.md)
- [Type note 0x00013640](types/ffxivgame/0x00013640.md)
- [Type note 0x00013850](types/ffxivgame/0x00013850.md)
- [Type note 0x000139d0](types/ffxivgame/0x000139d0.md)
- [Type note 0x00013e50](types/ffxivgame/0x00013e50.md)
- [Type note 0x00014370](types/ffxivgame/0x00014370.md)
- [Type note 0x000144b0](types/ffxivgame/0x000144b0.md)
- [Type note 0x00014530](types/ffxivgame/0x00014530.md)
- [Type note 0x00014580](types/ffxivgame/0x00014580.md)
- [Type note 0x00014640](types/ffxivgame/0x00014640.md)
- [Type note 0x00014790](types/ffxivgame/0x00014790.md)
- [Type note 0x00014850](types/ffxivgame/0x00014850.md)
- [Type note 0x00014a10](types/ffxivgame/0x00014a10.md)
- [Type note 0x00014b50](types/ffxivgame/0x00014b50.md)
- [Type note 0x00014be0](types/ffxivgame/0x00014be0.md)
- [Type note 0x00014c10](types/ffxivgame/0x00014c10.md)
- [Type note 0x00014d40](types/ffxivgame/0x00014d40.md)
- [Type note 0x00014e60](types/ffxivgame/0x00014e60.md)
- [Type note 0x00014fc0](types/ffxivgame/0x00014fc0.md)
- [Type note 0x000154f0](types/ffxivgame/0x000154f0.md)
- [Type note 0x000158b0](types/ffxivgame/0x000158b0.md)
- [Type note 0x00015bf0](types/ffxivgame/0x00015bf0.md)
- [Type note 0x00016360](types/ffxivgame/0x00016360.md)

## Repository policy

- [AI-assisted contributions](ai_agents/README.md)
- [Comments and prose policy](ai_agents/comments-and-prose.md)
- [Evidence and claims policy](ai_agents/evidence-and-claims.md)
- [Retail input validation](ai_agents/retail-input-validation.md)
