# Sqwt Grid column span measurement

A Grid child that spans two or more columns raises the desired width of the
Grid, including when every spanned column is a star column. The Friend List
and Blacklist windows depend on it: their 400 unit wide list sits in a child
that spans both star columns of the root Grid.

## Input and method

Target is FINAL FANTASY XIV 1.23b build 2012.09.19.0001, `ffxivgame.exe`,
PE32 i386, base `0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Evidence IDs GCS-MEASURE and GCS-COLUMNS are STATIC.
GCS-FORM is decoded client data. Ghidra CLI provided the decompilation and
the instruction listing of Grid measure override `0x00976D60`, the entry
selected at `+0xDC` of Grid table `0x01074554` that the
[row measurement page](sqwt-number-input-row-measure.md#grid-desired-height)
traces for rows. The installed `widget/AddressListWidget.form` and
`widget/AddressListWidget.tpl` were extracted with `xivl extract-resource
--as sqwt`. Executable verification was static.

## One routine for both axes

STATIC. The override keeps the column definitions at `+0x304` and the row
definitions at `+0x334`, each element 0x1C bytes with the unit byte at
element `+0x14` (0 Auto, 1 pixel, 2 star). Column and row demands are
separate arrays at `+0x35C` and `+0x36C`. The routine sizes columns with
`0x00975300` at `0x0097716E` and rows with `0x00975EB0` at `0x0097717C`,
both against the available size it was given. It then measures each child
once through `0x0093CD90` at `0x009775DA` at the sum of the current
lengths of the columns and rows the child covers.

## Single column demand

STATIC. For a child whose clamped column span is 1 the demand pass
(`0x00977770..0x00977830`) treats a pixel column (unit byte 1) as its
declared length clamped by the definition minimum and maximum. For any
other unit it keeps the greater of the stored demand and the child desired
width read from child `+0x128` (`0x00977802`, `0x00977830`). The rows use
`+0x12C` the same way.

## Column span of two or more

STATIC. The span loop skips a child whose byte at child `+0x158` is zero
(`0x00977A6C..0x00977A73`). Whether that byte is the collapsed state is
INFERRED. A child with a
clamped column span of at least two (`0x00977AE4`) starts from the smaller
of its desired width `+0x128` and the available width the override
received (`0x00977AF1..0x00977B1E`). For each covered column it counts the
unit and subtracts the stored demand (`0x00977C57`). It selects star when
any covered column is star, otherwise pixel when any is pixel, otherwise
Auto. A positive remainder is divided by the count of the selected unit and
added to the stored demand of each covered column of that unit
(`0x00977DAB..0x00977DCF`). Nothing in this path tests whether the
available width is finite, so a bounded available width still grows star
columns. The row loop that follows repeats the steps for rows with `+0x12C`.

## Desired width

STATIC. The width written to the output is the sum over columns of the
stored demand, each clamped to the definition bounds (`0x0097833C`,
`0x00978342`, output at `0x00978615`). Star shares do not enter the sum.

## Friend List and Blacklist windows

GCS-FORM. The root Window of `AddressListWidget.form` names no `Width` and
aligns Left and Top. Its Grid declares two column definitions with no
`Width`, four Auto rows, and a Label with `Margin=2,2,2,0` and
`Grid.ColumnSpan=2` that holds `ListBox_Address` with `Width=400`,
`Height=400` and `Margin=2`. The Label is therefore the widest child, and
the single column children (the add Button, the max TextBlock, the paging
Buttons and the total TextBlock) are far narrower. Under the rule above the
remainder of the Label demand over the two column demands is split between
the two columns, so the Grid desires the Label width and the list lies
inside the window. `TextBlock_Message` (`Text=@3715`, `Width=320`,
`Grid.ColumnSpan=2`, collapsed in the form) spans the same two columns and
is the shorter spanning child.

INFERRED: a column definition with no `Width` is a star column of weight 1,
which the column definition reader was not traced for. INFERRED: the
root Window measure supplies a width at least as large as the Label demand,
so the min with the available width does not clip it.

## Replay

1. Extract `widget/AddressListWidget.form` and `.tpl` with
   `xivl extract-resource <file> --output <dir> --as sqwt`.
2. Decompile `0x00976D60` and read the column loops at
   `0x00977770..0x00977830` and `0x00977A5C..0x00977DEE`.
3. Read `0x00975300` against `0x00975EB0` to confirm the column and row
   sizing take the same definition layout.
