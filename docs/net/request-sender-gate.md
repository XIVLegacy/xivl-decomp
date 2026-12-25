# NetworkModule accessor and request sender gate 0x004D7460

Retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
15996808 bytes, PE32 image base `0x00400000`. All addresses are VAs.

Many request builders send "only when `0x004D7460` returns nonzero". This page
records what that function returns, which code makes the result null, and what
each group of callers does with a null result.

## Method

- `llvm-objdump -d --x86-asm-syntax=intel` on the PE for every cited
  instruction range.
- A Python scan of `.text` for the displacement dword `0x000174EC`, a scan of
  every `.text` offset for `E8` and `E9` rel32 targets, and a scan of the whole
  file for each function VA as a little-endian dword. "Reference" below means a
  hit of these scans. Indirect calls and computed addresses are not covered.
- RTTI names were read from the complete-object locator at `vtable - 4` and
  agree with `config/ffxivgame.rtti.json`.

The results are static. No client ran.

W is the receiver of `0x004D7460`. N is the object it returns.

It builds on these pages and does not repeat them:

- [Zone up send gate](zone-up-send-gate.md) for `0x004E0240`, the sink
  `0x00DAE010` and the state word behind them
- [Logout and title return](logout-and-title-return.md#module-teardown-0x004e14b0-and-0x004df4f0)
  for the bodies of `0x004E14B0` and `0x004DF4F0`
- [Record construction sites](record-construction-sites.md), which already
  quotes the accessor body

## Verdict

| Claim | Tier |
| --- | --- |
| `0x004D7460` is `mov eax,[ecx+0x174EC]` then `ret`. It reads no global and tests nothing. | STATIC |
| W is the primary `RaptureElementContainer` subobject (vtable `0x00F912E4`, locator offset 0). | STATIC |
| The returned object is the `NetworkModule` (vtable `0x00F91B5C`, `.?AVNetworkModule@Network@Application@@`). | STATIC |
| The displacement scan finds two stores to W `+0x174EC` in `.text`: zero in the W constructor (`0x004DC17B`) and the argument of the setter `0x004D7440` (`0x004D744E`). | STATIC |
| The setter has three call references. Two pass N, one passes zero. The boot call passes zero in place of N when its allocation returned null. | STATIC |
| The call that always passes zero is in the teardown `0x004E14B0`, and runs only when N `+0x234` (the zone client) is nonzero. | STATIC |
| Three of the six teardown calls are followed at once by a store of N again. The other three are in process shutdown, in the function that destroys N, and behind an AL test that no read path fails. | STATIC |
| No located store ties the result to connection state, zone session state or login state. Those are tested later, in `0x004E0240` and the sink. | INFERRED |
| In ordinary play the result is nonnull, so the null branch of the request builders is not the path that drops a request while the zone link is down. | INFERRED |
| The item search senders and the clock readers that skip the null test are never reached while W `+0x174EC` is null. | UNPROVED |

## The accessor

STATIC. `0x004D7460` is two instructions: `mov eax,[ecx+0x174EC]`
(`0x004D7460`) and `ret` (`0x004D7466`). It takes no stack argument.

STATIC. The scans find 47 `E8` calls to it, no `E9` jump and no data pointer.

## Receiver and returned object

STATIC. The constructor that zeroes the field stores vtable `0x00F912E4` at
`[esi]` (`0x004DBFAB`) and `0x00F911BC` at `[esi+0xB4]` (`0x004DBFB1`), with
the same `esi` as the store `mov [esi+0x174EC],ebx` at `0x004DC17B`. The
locator at `[0x00F912E0]` names `.?AVRaptureElementContainer@Main@Application@@`
with offset 0. The locator at `[0x00F911B8]` names the same class with offset
`0xB4`.

STATIC. The boot routine allocates `0x3B8` bytes (`0x004B36A8..0x004B36B0`)
and runs the constructor `0x004E0DC0` on them (`0x004B36CF`). That constructor
stores vtable `0x00F91B5C` at `[esi]` (`0x004E0DF8`). The locator at
`[0x00F91B58]` names `.?AVNetworkModule@Network@Application@@` with offset 0.
The result is stored at owner `+0x60` (`0x004B36E7`) and passed to the setter
(`0x004B36E3`, `0x004B36EA`). `0x004B36CF` is the only reference to
`0x004E0DC0`.

STATIC. All three setter calls form the receiver as a pointer plus `0x10`:
`[edi+0x64]+0x10` at boot (`0x004B36E0..0x004B36E7`) and `[N+0x08]+0x10` in the
two NetworkModule routines (`0x004DF53A..0x004DF53E`, `0x004E1573..0x004E1577`).
So W sits at `+0x10` of the object held at boot owner `+0x64` and at N `+0x08`.

STATIC. That outer object is the `MainModule`. The boot routine stores the
result of the constructor `0x004DC3A0` at owner `+0x64`
(`0x004B3697..0x004B36AD`). `0x004DC3A0` stores vtable `0x00F9142C` at `[esi]`
(`0x004DC407`), whose locator names `.?AVMainModule@Main@Application@@` with
offset 0, and calls the W constructor `0x004DBF40` with ECX `esi+0x10`
(`0x004DC401..0x004DC414`). That call is the only reference to `0x004DBF40`.
The N constructor stores its first stack argument, the boot owner `+0x64`
value pushed at `0x004B36C8..0x004B36CC`, at N `+0x08`
(`0x004E0DEC..0x004E0DF0`). The same layout is on
[low opcode pair staging](low-opcode-pair-staging.md).

## Writers of W +0x174EC

STATIC. The displacement scan gives 19 hits that decode as an access to
`+0x174EC`. Two are stores. The other hits of the dword are the tail of
`sub esp,0x174` immediates.

| Store | Value | Function |
| --- | --- | --- |
| `0x004DC17B` | `ebx`, cleared at `0x004DBF72` | W constructor |
| `0x004D744E` | stack argument 1 | setter `0x004D7440` |

The setter also writes `0xC0000000` to W `+0x1783C` (`0x004D7444`) and ends in
`ret 4`. It is noted on
[session control opcodes](session-control-opcodes.md#whether-the-pointer-is-null-at-the-second-record).

STATIC. The setter has three references, all `E8` calls.

| Call | Argument | Context |
| --- | --- | --- |
| `0x004B36EA` | the new N, or zero when the allocation returned null (`0x004B36C4..0x004B36D6`) | boot routine, straight after the N constructor |
| `0x004DF541` | N (`push esi` at `0x004DF53D`) | `0x004DF4F0`, the reset half of the teardown pair |
| `0x004E157A` | zero (`edi`, cleared at `0x004E14BB`) | teardown `0x004E14B0` |

### The zero store

STATIC. In `0x004E14B0` the call at `0x004E157A` sits inside the block entered
only when N `+0x234` is nonzero (`0x004E154B..0x004E1553`). Before it the block
zeroes N `+0x380` and N `+0x384` and deletes the channel manager at
`[N+0x234]+0x70`. After it the block destroys the zone client through
`0x004E0CD0` and zeroes N `+0x234` (`0x004E1599`). When N `+0x234` is already
zero the teardown leaves W `+0x174EC` unchanged.

STATIC. `0x004E14B0` has six references, all `E8` calls. `0x004DF4F0` has four.

| Teardown call | Reset call | Context |
| --- | --- | --- |
| `0x004E1ECA` | `0x004E1ED1` | dial `0x004E1EB0`, after its host and port tests |
| `0x004E212D` | `0x004E2134` | tick `0x004E20A0`, when byte N `+0x3B0` is 1 (`0x004E2122`) |
| `0x004E2453` | `0x004E245A` | tick `0x004E20A0`, the [link loss path](zone-link-loss-error.md) |
| none | `0x004B3730` | boot routine, after the setter call at `0x004B36EA` |
| `0x004B389D` | none | shutdown routine, which then deletes N (`0x004B38A9..0x004B38B1`) and the object that holds W (`0x004B38BB..0x004B38CF`) |
| `0x004E1FC4` | none | `0x004E1F70`, which first stores vtable `0x00F91B5C` at `[esi]` (`0x004E1F98`) and then destroys N members |
| `0x004E1E75` | none | dial `0x004E1600`, reached from `0x004E18D7` and `0x004E1E71` |

In the three paired sites the only instructions between the two calls are
`mov ecx,esi`.

STATIC. The unpaired call in `0x004E1600` needs AL=0 from `0x004E00E0`
(`0x004E18D0..0x004E18D7`) or from `0x004DEFC0` (`0x004E1E6A..0x004E1E71`).
Both callees load AL with 1 at their single return (`0x004E0138`,
`0x004DF018`). No other value of AL is produced in either body.

INFERRED. `0x004E1F70` is the NetworkModule destructor. The observations are
the vtable store, the seven calls of `0x00446F50` on N members that follow the
teardown call (`0x004E1FD9..0x004E2036`), and its single reference, the call at
`0x004E8093`. `0x004E8090` is slot 0 of vtable `0x00F91B5C`. It calls
`0x004E1F70` and then frees the object when bit 0 of its stack argument is
set.

### When the result is null

INFERRED from the tables above. W `+0x174EC` is null:

- from the W constructor until the boot call at `0x004B36EA`
- for the rest of the run if the `0x3B8` allocation at boot returned null
- inside a paired teardown, from `0x004E157A` until `0x004DF541`, and only
  when a zone client existed. The code between runs on the same stack:
  `0x004E0CD0`, the chat client release, `0x00CC3B80` and the head of
  `0x004DF4F0`
- after the shutdown or destructor teardown, when a zone client existed

No store ties the field to the zone link being up, to the channel state word
or to logout. A logout that keeps the process running goes through the dial
`0x004E1EB0`, which restores N in the same call.

## What the null test in a caller does not cover

STATIC. `0x004E0240` returns AL=0 when N `+0x234` is null or
`[N+0x234]+0x70` is null (`0x004E0240..0x004E0250`), and otherwise returns the
sink's AL. The sink rejects by state word. Both are on
[zone up send gate](zone-up-send-gate.md#the-common-forwarder-0x004e0240).

INFERRED. For a builder of the form "test `0x004D7460`, then call
`0x004E0240`, then test AL", a request made while the zone client is absent or
the channel is not in state 3 fails at the AL test, not at the pointer test.
The pointer test guards only the windows listed above.

## Callers

STATIC unless marked. Opcodes are the immediates stored in the record or pushed
to `0x004E0240` next to the call. The linked page owns the record layout.

### Builders that test the result and the send result

Each tests EAX after the call and skips the send on null. Each then tests AL
from `0x004E0240` and writes its pending word only on nonzero AL. On null the
builder returns AL=0. Its exit holds no call other than the stack cookie
check `0x009D20F4`, so the null path makes no text call, writes no pending
word and stores nothing for later.

| Call | Opcode | Pending word on success | Null exit | Page |
| --- | ---: | ---: | --- | --- |
| `0x004B79CE` | `0x01C5` | 1 | AL=0 (`0x004B7A13`) | [party root edit state entry](party-root-edit-state-entry.md) |
| `0x004B7A76` | `0x01C3` | 3 | AL=0 (`0x004B7ABA`) | [recruitment request reply contract](recruitment-request-reply-contract.md) |
| `0x004B7B0E` | `0x01C4` | 5 | AL=0 (`0x004B7B54`) | same |
| `0x004B7BAE` | `0x01C8` | 7 | AL=0 (`0x004B7BF4`) | same |
| `0x004B7C64` | `0x01C7` | 9 | AL=0 (`0x004B7CA8`) | same |
| `0x004B7D1D` | `0x01C6` | `0x0B` | AL=0 (`0x004B7D63`) | same |
| `0x004B7DD6` | `0x01CA` | `0x0F` | AL=0 (`0x004B7E1C`) | [friend and blacklist edits](friend-and-blacklist-edits.md) |
| `0x004B7E96` | `0x01CD` | `0x15` | AL=0 (`0x004B7EDC`) | same |
| `0x004C9F92` | `0x01C9` | `0x0D` | AL=0 (`0x004C9FD0`) | same |
| `0x004CA3B1` | `0x01CC` | `0x13` | AL=0 (`0x004CA3FB`) | same |
| `0x004B7F32` | `0x01CF` | `0x19` | AL=0 (`0x004B7F76`) | [friend and ignore list rows](friend-and-ignore-list-rows.md) |
| `0x004B7FDF` | `0x01D0` | `0x1B` | AL=0 (`0x004B8023`) | [support desk exchange](support-desk-exchange.md) |
| `0x004B8086` | `0x01D1` | `0x1D` | AL=0 (`0x004B80CC`) | same |
| `0x004B812F` | `0x01D2` | `0x1F` | AL=0 (`0x004B8173`) | same |
| `0x004B8250` | `0x01D4` | `0x23` | AL=0 (`0x004B8294`) | same |
| `0x004B830C` | `0x01D5` | `0x25` | AL=0 (`0x004B8356`) | same |
| `0x004B83B0` | `0x01D6` | `0x27` | AL=0 (`0x004B83F4`) | same |

The pending word is the dword at `+0x10` of the builder's receiver. The
builders whose head was read compare that word with zero before building
(for example `0x004B79AD`, `0x004B7AED`, `0x004B7F0F`, `0x004B838F`).

INFERRED. A null result leaves the word zero, so the feature can issue the
request again on the next user action. No builder retries by itself.

### Builders that call 0x004C7710 on failure

The load requests share one failure block for a null result and for AL=0 from
`0x004E0240`. The block calls `0x004C7710` with a text id and returns AL=0.

| Call | Opcode | Pending word on success | Text id | Page |
| --- | ---: | ---: | ---: | --- |
| `0x004CA14B` | `0x01CB` | `0x11` | `0xE9E` (`0x004CA18A`) | [friend and blacklist replies](friend-and-blacklist-replies.md) |
| `0x004CA773` | `0x01CE` | `0x17` | `0xE96` (`0x004CA7B2`) | same |

### Other builders that test the result

None of these tests the send result or writes a pending word.

| Call | Opcode | Behaviour | Page |
| --- | ---: | --- | --- |
| `0x004B81C1` | `0x01D3` | null returns AL=0 (`0x004B81EF`). Otherwise AL from `0x004E0240` is returned untested | [support desk exchange](support-desk-exchange.md) |
| `0x004C7172` | caller's record | null skips the send. AL=1 is returned on every path where `0x004C45B0` returned nonzero AL (`0x004C7163..0x004C718B`) | [zone up send gate](zone-up-send-gate.md#a-caller-that-discards-the-result) |
| `0x004B6343` | caller's record | null returns AL=0 with `ret 0xC`. Otherwise a tail jump to `0x004E0240` (`0x004B634E`). No reference to the function `0x004B6340` | [zone up send gate](zone-up-send-gate.md#functions-with-no-reference) |
| `0x0075ED58` | see page | null jumps past the record build to the epilogue (`0x0075ED61 -> 0x0075EE56`). Otherwise the send is the forwarder call at `0x0075EE51`, which falls into the same epilogue | [target lock and decide senders](target-lock-decide-senders.md) |

### Senders with no null test

These move EAX to ECX, directly or through a stack slot, and call
`0x004E0240` with no test between. `0x004E0240` begins with
`mov eax,[ecx+0x234]`, so a null result would be a read at address `0x234`.

| Call | Opcode | Hand-off to ECX | Send call |
| --- | ---: | --- | --- |
| `0x005194B9` | `0x01D7` | `[esp+0xC]`, `0x005194CC` and `0x005194EC` | `0x00519516` |
| `0x0051AAF5` | `0x01D8` | `mov ecx,eax` at `0x0051AB3B` | `0x0051AB51` |
| `0x004FA7A1` | `0x01D9` | `mov ecx,eax` at `0x004FA7BC` | `0x004FA7D6` |
| `0x00532A95` | `0x01DA` | `mov ecx,eax` at `0x00532ABB` | `0x00532AD5` |
| `0x0085E200` | `0x01DE` | `[esp+0x14]`, `0x0085E209` and `0x0085E243` | `0x0085E24F` |
| `0x0051A9F9` | `0x01DF` | `[esp+0x14]`, `0x0051AA02` and `0x0051AA58` | `0x0051AA5D` |

The six are the item search and player search requests on
[item search exchange](item-search-exchange.md) and
[player search request lifetime](player-search-request-lifetime.md).

`0x008866B8` passes the result as ECX to the dial `0x004E1EB0`
(`0x008866BD..0x008866BF`) with arguments 1, 0 and the result of
`0x006A9F50`, also with no test. It runs when the second stack argument of its
function equals `0x53510001` (`0x00886690..0x0088669E`).

### Readers of N fields

These use the result as a base pointer for a field read. None sends.

| Call | Field read | Null test | Page |
| --- | --- | --- | --- |
| `0x0075BD82` | N `+0x30C` | yes, returns EAX=0 | [cast timing clock](../actor/cast-timing-clock.md) |
| `0x0075BDA2` | N `+0x30C`, `+0x310` | yes, returns with EDX=0 (`0x0075BDAD`) | same |
| `0x00769988` | N `+0x30C` | yes, uses 0 | not on a page |
| `0x0055E677` | N `+0x30C`, `+0x310` | no | [screenshot capture route](../input/screenshot-capture-route.md) |
| `0x00561724` | N `+0x30C`, `+0x310` | no | same |
| `0x0059EBAB` | N `+0x30C`, `+0x310` | no | [eorzea clock source](../resource/eorzea-clock-source.md) |
| `0x006A0945`, `0x006A0DF5` | N `+0x30C` | no | [system tray clock and date](../resource/system-tray-clock-and-date.md) |
| `0x006A16C0` | N `+0x30C` | no | [system tray moon indicator](../resource/system-tray-moon-indicator.md) |
| `0x00798049` | N `+0x30C`, `+0x310` | no | [countdown popup update](countdown-popup-update.md) |
| `0x0069A916`, `0x0069A929` | N `+0x380`, `+0x384` | no | [system tray connection label](../resource/system-tray-connection-label.md) |
| `0x0069ABA6`, `0x0069ABC6` | N `+0x384`, `+0x3AC` | no | not on a page |
| `0x0069AC4A`, `0x0069AC5B` | N `+0x3AC`, `+0x384` | no | [system tray connection light](../resource/system-tray-connection-light.md) |
| `0x006B327E` | none, stores the pointer at `[ebp+0x50]` (`0x006B3285`) | no | [logout and title return](logout-and-title-return.md) |

INFERRED. The copy taken at `0x006B3285` is a cached N pointer. Code that
uses that copy does not see a later zero in W `+0x174EC`.

## Other reads of the same field

STATIC. The remaining displacement hits read `+0x174EC` of their base
register without calling the accessor. That the base is W in each is INFERRED
from the offset.

| Site | Form |
| --- | --- |
| `0x004D6CF0`, `0x004D6D10`, `0x004D6D30`, `0x004D6D50` | load, null returns AL=0 with `ret 0xC`, else tail jump to `0x004E0240` |
| `0x004D6D70` | load, null returns EAX=-1, else tail jump to `0x004DF9A0` |
| `0x004D87A0` | returns 1 when the pointer and N `+0x234` are both nonzero, else 0. No reference |
| `0x004D80C0`, `0x004D81A2`, `0x004D831E`, `0x004D8432` | compare with zero ahead of the loads at `0x004D8105`, `0x004D8112`, `0x004D826A`, `0x004D837D`, `0x004D84E5` |
| `0x004DCBD6` | load and compare in the dispatcher `0x004DC690`, see [position report cadence](../actor/position-report-cadence.md) |

The forwarders have 2, 12 and 15 call references (`0x004D6CF0`, `0x004D6D10`,
`0x004D6D30`). Their callers were not classified here. `0x004D6D50` and
`0x004D6D70` have no reference.

## Leads for a server

INFERRED. None of the request families above is held back or replayed by this
gate. A request that fails here or in `0x004E0240` is gone, and for the first
two tables the pending word stays zero so the window does not wait for a
reply.

INFERRED. `0x01CB` and `0x01CE` are the only requests in these tables whose
failure block calls `0x004C7710` with a text id. What that call shows the user
was not traced here. The builders in the first table reach no call on the null
path other than the stack cookie check.

## Open

- Whether any `0x004D7460` caller without a null test can run inside the
  paired teardown window, through a destructor or callback reached from
  `0x004E0CD0`, `0x00CC3B80` or the chat client release.
- The class of the boot owner that holds the `MainModule` at `+0x64` and N at
  `+0x60`.
- Entry addresses for the call sites listed without a function. Only the call
  sites were verified.
- The function around `0x00769988` and the two accessors at `0x0069ABA0` and
  `0x0069ABC0` have no page.
- Callers of the forwarders `0x004D6CF0`, `0x004D6D10` and `0x004D6D30`, and
  what each does with AL=0.
- The selector `0x53510001` at `0x00886690` and the route that reaches it.
- Stores to W `+0x174EC` through a computed pointer, another addressing form
  or a bulk copy are not excluded by the displacement scan.
- An exception thrown inside `0x004E00E0` or `0x004DEFC0` was not followed.
- All of this is static. No failure text, drop or fault was observed in a
  running client.
