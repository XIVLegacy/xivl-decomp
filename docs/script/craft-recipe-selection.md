# Craft recipe list after a declined confirm

With several recipe candidates the client opens a modal recipe list. On the
recomp build, after a declined confirm that list stays open and takes no command
when the server answers with `start`. Sending `selectRcp` again instead
restores it. The first section records runtime observations. The
second reads the cause from client bytecode. The last section is an inference
about which recipe a local levequest intends.

The candidate branches, the decline return and their instruction locators are
owned by
[Craft start material selection and results](https://github.com/XIVLegacy/xivl-client-scripts/blob/d4ab5822362b7d90a0f6ddf44f6fb8c03ab6168e/docs/craft-start-selection-contract.md).

## Observed on the recomp build

Label: runtime-confirmed, recomp build. A static ARM64 recompilation of the
retail `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, ran
against a local game server with a throwaway database. The recomp build commit
was `77f6df69552804abb7ba2bc88f68b64971fb2435`. This is not retail-captured
evidence and says nothing about what a retail server sent.

Setup was a level 1 carpenter with a synthesis tool in the main hand. Two
cases had two candidates each:

- local levequest 120007 variant 1, with two rows both named Maple Lumber
- normal synthesis from one Maple Log, with Maple Lumber and Maple Plank

In both cases Main Hand opened the list, a row opened the confirm window and
Back closed it. The server then sent `start` with -1, the requested-items
flag and eight zeros. The list stayed on screen.

After that the client took no input that the server could see:

- Choosing the other row highlighted it and opened nothing.
- The list Return button and the Cancel button changed no window.
- In the levequest case the first row, Main Hand, Clear, Normal Synthesis,
  the Return key and Escape were also tried, with the same result.
- The server log held no further client event update, and the client had to
  be stopped.

Three controls used the same build:

- With no list shown, Back returned to the start widget and it responded.
  This held for one candidate and for a recipe preselected from an earlier
  Recent pick.
- When the server sent `selectRcp` again instead of `start`, Back replied
  false and the list took input. The other row opened its confirm window.
  The list Return button replied 0 and the start widget responded.
- For a preselected recipe the repeated `selectRcp` replied without a click,
  and the player was left on the start widget.

The reply value false was recorded in the runs with the repeated `selectRcp`
and in a run that showed no list. The two unresponsive runs kept screen
captures and the server log, not the decoded reply.

With a list open that had never been declined, the start widget Cancel button
also did nothing. The list Return button worked there.

## Static explanation

Read from the decoded Lua 5.1 bytecode of the shipped scripts, decoded with
[`tools/decode_lpb.py`](../../tools/decode_lpb.py). Paths are below
`client/script/` in the install. PCs are zero-based. The reading assumes that
the widgets dispatch these prototypes.

| Script | Shipped file | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `CraftStartWidget` | `n1635q/7s94qrq9sqn1635q.le.lpb` | 22112 | `615f0a8068f1e322256814586a642b2d173e4fc5b633508b54b529fd6704d4e9` |
| `CraftEditWidget` | `n1635q/7s94q561qn1635q.le.lpb` | 41578 | `7a992207acea14bfbd78154e2e0923d6e7f9eab04b8f2927c78a4dd691dd80d9` |
| `CraftRecipeWidget` | `n1635q/7s94qs571u5n1635q.le.lpb` | 11529 | `c4f29ad01ba26f092789b59261fc0a839a76580458db6052b7ed13bf2ed825e8` |

`CraftEditWidget` holds its own `work.chosenOperation`, separate from the
field of the same name on the start widget.

| Step | Locator | Instructions |
| --- | --- | --- |
| List opens | CraftEdit `root/proto63` PC 1 and PCs 26-33 | Writes 0 to its `chosenOperation`, requests modal state and widget focus |
| Row picked | CraftEdit `root/proto42` PCs 59-63 and 71-73 | Writes the picked ordinal to its `chosenOperation` and disables its input |
| Back on the confirm | CraftRecipe `root/proto3` PCs 73-82 | Writes operation 0 and calls the start widget's `setRecipeOperation(0)` |
| Detail closes | CraftStart `root/proto31` PCs 15-23, CraftEdit `root/proto66` PCs 0-4 | With a list shown, calls `closeRecipeDetail`, which only requests the selected border and a display refresh |
| Start widget resumes | CraftStart `root/proto35` PCs 0-5 and 17-23 | With `historymode` not true, as on the recipe list path, resets start widget fields and enables its input, with no call to the list |
| List input | CraftEdit `root/proto39` PCs 5-9, `root/proto40` PCs 10-14, `root/proto42` PCs 5-9, `root/proto43` PCs 5-9 | Operate, Cancel, Selection and Default return early unless the list's `chosenOperation` is 0 |

The CraftEdit instructions that write 0 to that field are `root/proto1` PC
151, `root/proto58` PC 62, `root/proto63` PC 1 and `root/proto64` PCs 110 and
132. None is reached from the decline or from the `start` call that follows.
`selectRcp` reaches `root/proto63` again through `setRecipeList`, which is why
repeating it restores the list.

Inference: the start widget buttons stay dead because the list still holds
modal state. The native handling of modal state was not traced, and the
observed Cancel result on a freshly opened list agrees with it.

## Local levequest variant quantity and attempts

The client sheet `passiveGL_craft.csv`, 26972 bytes, SHA-256
`2e2b68515f43ba2898bc3c4bf642332bd924687a4d771ba8d8d9733c539cd0ba`, has four
variant cells on each of its 169 rows. Column positions follow the
[sheet mapping](https://github.com/XIVLegacy/xivl-client-data/blob/708dc9ff5a611647af24da2e970adb67965d597e/tools/mappings/passivegl_craft.py),
which names the item, quantity and attempts fields.

Observed in the sheet: the attempts field equals the variant number plus 3 on
all 676 cells.

Inference: for a crafting levequest, a recipe fits a variant when
`ceil(quantity / yield)` equals the variant number plus 1. Because of the
equality above this is the same as
`attempts == ceil(quantity / yield) + 2`. The yield is not client data. It
comes from a server project's
[recipe catalog assembled from preservation research](https://github.com/BahamutXIV/bahamut/blob/d3ffd7680bd4bddecb100b73462b230b4907e118/sql/recipe.sql),
so the relation inherits the limits of that catalog.

Candidates are the catalog recipes whose item is the variant's objective item
and whose class is the row's `recommendedClass`, reading catalog job letters A
through H as classes 29 through 36. The 68 cells of rows with `recommendedClass` 1 are left out,
which leaves 608.

| Cells | Count | Result |
| --- | ---: | --- |
| One candidate | 515 | All satisfy `quantity == yield * (variant + 1)`, including 134 with a yield above 1 |
| Several candidates | 93 | 80 have one fitting recipe, 13 have more than one and none has zero |

The one-candidate cells are the support for the relation. They do not show how
a retail server chose among several recipes. No retail capture
records a `selectRcp` call with several candidates.

## Not established

- Whether the retail client locks in the same way. The one
  [retail `confirmRcp`](https://github.com/XIVLegacy/xivl-captures/blob/12fb9f5/studies/local-guildleve-dialogue/README.md#recipe-selection-and-progress-opening)
  was accepted, so no retail decline is recorded.
- What a retail server sent after a declined confirm.
- The Off Hand path and a decline after an Awarded pick.
