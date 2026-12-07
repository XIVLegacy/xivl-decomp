# UI form path strings

The pinned `ffxivgame.exe` contains these seven NUL-terminated ASCII form-path
literals in `.rdata`:

| Literal | RVA and file offset |
|---|---:|
| `\widget_c\BazaarEditWidget.form` | `0x00B93BE0` |
| `\widget\ItemSearchWidget.form` | `0x00B977B0` |
| `\widget\ItemSearchListWidget.form` | `0x00B99CD8` |
| `\widget_c\RetainerListWidget.form` | `0x00B9BCDC` |
| `\widget\ItemSearchHelpWidget.form` | `0x00C47550` |
| `\system\bootup\Retainer\RetainerMenu.form` | `0x00C54F94` |
| `\system\bootup\retainer\RetainerNameChangeInput.form` | `0x00C55028` |

Direct search of the pinned PE confirms each exact literal occurs once with a
trailing NUL, at the listed file offset and RVA. The string presence does not establish
that a corresponding form asset is present, loaded, or used at runtime.

## Additional code-referenced paths

Two more NUL-terminated paths have direct push references in the pinned PE.
Their instruction sites are recorded in
[widget-string-call-sites.md](../script/widget-string-call-sites.md):

| Literal | Code-referenced RVA and file offset | Occurrence count |
|---|---:|---:|
| `\widget\DirectPurchaseWidget.form` | `0x00C49AD0` | 1 |
| `\system\bootup\BootupMenu.form` | `0x00C55608` | 9 |

Direct byte search of the pinned executable confirms one occurrence of
`\widget\DirectPurchaseWidget.form` and nine occurrences of
`\system\bootup\BootupMenu.form`. The linked code-site page records the
pinned-PE push addresses and bytes. The push references do not establish that
the client loads either form. The executable is pinned by SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.

## Native LogSettingWidget carrier

STATIC. The executable has a C++ class
`Application::Main::Element::Window::Widget::LogSettingWidget` beside the Lua
class of the same name. Its constructor `0x0052AE90` names
`\widget_c\LogSettingWidget.form` (`0x00F9A9FC`, one data reference at
`0x0052AEC1`). The factory `0x0066DD00` reaches it at `0x0066E4C2` for kind
`0x3A` (byte table `0x0066E8F0`, address table `0x0066E7F8`). The C++
`ConfigWidget` slot `+0x2C` (`0x00508780`, vtable `0x00F9E1BC`) passes kind
`0x3A` to `0x004F52A0` at `0x005087F8`. This does not establish that the
client creates that C++ `ConfigWidget`, or that it opens either form. The
[script callers](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/log-setting-widget-contract.md#opening-callers)
of the Lua class are recorded separately.

## Resolution of the paths

The opener that receives these literals tests a language variant of each path
before the plain path. The directory search for script form names and the
language token are on the
[form and template path resolution](sqwt-form-locale-resolution.md) page.
