# Config Slider declarations of the widget_c Camera and Sound forms

The `widget_c` Camera and Sound forms declare the config Slider style and
their toggles differently from the standard forms recorded in the
[float Slider study](sqwt-track-rectangle-requests.md#float-slider-and-its-sound-configuration-styles).
This page records those markup differences. It is MEASURED from the decoded
containers below and makes no claim about native delivery of a ValueChanged
command. Decoded markup is outside this page.

| Carrier under `client/sqwt` | Bytes | Container SHA-256 |
| --- | ---: | --- |
| `widget_c/ConfigCameraWidget.form` | 12640 | `db726ee6c5bea043ba753e31cbb231d17adce0c13203d8ea743a7552eb686427` |
| `widget_c/ConfigCameraWidget.tpl` | 421 | `a9c715ad286962f26c02c9e9d3def2895bbcf0e2e08a59a96b3e25e40c16eee9` |
| `widget_c/ConfigSoundWidget.form` | 11219 | `2a93980669daa812cb2798e787cf8b86b6b749225dc8b509503dc0b5bc246e9f` |
| `widget_c/ConfigSoundWidget.tpl` | 666 | `7f0a68b230e0b9ee35dbfab28f380d7dbabea4cfdfdcafc7f379f706e0792692` |
| `common_c/default.style` | 268669 | `027e8cf950f36fe22a1409980ceb1b35b7ba1ded57b32984b35b89bafe939f79` |
| `common_c/default.skin` | 110626 | `a1f3c8999822e4d6acff880119a8854f153535b8f342cb1ef43ebe047a31887d` |

## Style entries

The Camera template holds one `Style` keyed `Style_Slider`. The Sound template
holds one `Style` keyed `Style_Slider_SE`. Both target Slider, have an empty
`SqwtIsAutoSetSkin` and have no setters. Their first trigger is an
`EventTrigger` on `ValueChanged` with one `ExecuteCommandAction` whose command
is `UICommands.Operate`, where the standard forms request
`UILuaCommands.SliderValueChanged`. The action has no declared parameter or
target.

The Camera style has no further trigger. The Sound style adds two
`CommandTrigger` entries, `SE_SYS_TestSound` with `SoundPlayerAction`
`FileNumber` 20 and `SE_TestSound` with 57, in that order. It has no
`SE_VOICE_TestSound` entry.

## Sliders

The Camera form declares `Slider_CameraView` (Maximum omitted, width 240) and
`Slider_CameraOffset` (Maximum 12, width 240). Both use `SmallChange` 1,
`LargeChange` 2, `SqwtStyle` `SLD_basis` and `Style_Slider`.

The Sound form declares `Slider_BGM`, `Slider_SystemSE` and `Slider_SE`, each
with Maximum 100, `SmallChange` 1, `LargeChange` 10, width 260, `SLD_basis`
and `Style_Slider_SE`. It declares no Voice or sound-position Slider.

Each Slider holds the four self-targeted repeat bindings of the standard
forms, with `CommandTarget` written as `{Binding ElementName=NAME}` for the
Slider's own name. `Slider_SystemSE` and `Slider_SE` add the five release
declarations of the standard forms for `SE_SYS_TestSound` and `SE_TestSound`.
`Slider_BGM` adds none.

## Camera toggles

The five Camera toggles (`ToggleButton_Camera1` to `ToggleButton_Camera5`)
are childless `TOG_config` ToggleButtons that write `IsChecked`, width 140 and
height 20, with `Command` `UICommands.Operate`.

## common_c TOG_config frames

In `common_c/default.style` the `TOG_config` style holds `CheckedButton` and
`UncheckedButton` parts that redirect to the Button styles `TOG_config_leftOn`
and `TOG_config_rightOn`. Each of those Button styles has a `Frame` part with
the eight conditions. Normal names the `_N` skin and Hover, Active, Anchored
and Reserved name the `_H` skin. Focused and Droppable name `NULL`. Disabled
names the `_N` skin, where `common/default.style` names `_D`.
`common_c/default.skin` holds the `_N` and `_H` cell skins (`Cells` 3,1 and
`HitMargin` 0,0,0,2) and no `_D` skin.

## Limits

Which handler receives `UICommands.Operate` from a Slider `ValueChanged` is
UNKNOWN here. The standard form's trace says native delivery to
`UILuaCommands.SliderValueChanged` is outside that style trace, and this page
adds nothing to it.
