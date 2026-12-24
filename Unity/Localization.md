# Русский интерфейс · Russian interface

Игра открывается на русском. Для смены языка откройте **Настройки → Язык** и нажмите **English** или **Русский**. Положение на карте, маршрут, транспорт и место в автобусе сохраняются. При новом запуске снова выбран русский язык. В подсказках указаны физические клавиши. Например, J соответствует клавише О на русской раскладке.

The Web and Mac games share one interface. To use English for this session, choose **Настройки → Язык → English**. The browser launcher, offline help, comparison gallery, review tools and original walking edition are in Russian.

## What changed in 1.6

- The [Frunze caption list](Frunze/AgentScripts/Frunze.tsv) contains 407 stable keys. Each row supplies English, Russian and context. The [setup script](Frunze/AgentScripts/LocaleSetup.cs) generates the `ru` and `en` locale tables in the [Frunze collection](Frunze/Assets/Localization/Frunze) for Unity 6000.7.1f1. Unity Localization 2.0.0 loads these local resources synchronously.
- [HudBuilder](Frunze/AgentScripts/HudBuilder.cs) records the key for each authored caption. [FrunzeHud](Frunze/Assets/Frunze/Interface/FrunzeHud.cs) listens for locale changes and redraws the current page. [GameText](Frunze/Assets/Frunze/Interface/GameText.cs) also resolves dynamic place names, panorama captions, driving instructions, the bus display, routes, units and compass points. Russian coordinates and speeds use decimal commas. URLs and file data retain invariant numbers.
- Manrope Bold, Manrope Text and IBM Plex Mono in [Fonts](Frunze/Assets/Frunze/Fonts) use TextMesh Pro atlases with Cyrillic and punctuation, including «ёлочки». The original browser game and local review tool bundle Cyrillic WOFF2 fonts. The walking game's build reads place and panorama names from the same TSV.
- To change wording, edit the TSV and run `run_scene_tool LocaleSetup Apply` in Edit mode following the [scene guide](README.md#rebuilding-the-scene). Keep the stable key. If a source phrase changes, update its call sites as well. Run `run_scene_tool HudBuilder Apply` for changes to authored labels or layout, then save the scene. Rebuild each player to ship changes. Neither a player account nor a remote string catalog is required.

## Text kept as supplied

Physical keys, controller markings (including Shift, Esc, View and Start), gear positions D and R, the language names, provider names such as Google, shop brands such as Wildberries, OpenStreetMap, GEDTM30, licence text, URLs, source identifiers and user notes retain their original spelling. The dashboard texture has Russian instrument markings in both languages, like street signs in the scene. Developer diagnostics and browser or OS messages follow their respective software. The generated HUD uses its own key bindings. No automatic scene sweep ran and there were no unmatched HUD captions.

## Verification

The Editor console reported no compilation failure, errors or warnings. The locale-table check returned `COMPLETE: 814 entries checked, no gaps`. The runtime check covered 180 text objects, 137 linked captions and 1,561 layout measurements across three aspect ratios in Russian and English. The map button and M key have separate space. The 101 building cameras and ten map destinations remain addressable by the same keys.

Both local browser engines loaded the online and offline packages without fetching third-party resources. The review tool tests include transliteration, Cyrillic addresses, exact coordinates, GeoJSON round trips, overlapping tabs, conflicts and extension previews in disposable files. Its local GeoJSON schema is unchanged.

## Maintenance

The Editor loads the checked-in tables with the game. No separate Addressables build, manual asset download or locale selection is needed to play. When adding a caption, check both languages and keyboard, gamepad and landscape touch layouts.

Implementation references include the Unity Localization package guides `QuickStartGuide.md`, `LocaleSelector.md`, `LocalizationSettings.md`, `StringTables.md`, `Addressables.md`, `Scripting.md`, `Smart/SmartStrings.md`, `upgrade-guide.md`, `EditModeSupport.md` and `AssetTables.md`. The 6000.7 Editor API references for `LocalizationSettings`, `LocalizationEditorSettings`, `ResourceDatabase`, `TMP_Text`, `TMP_FontAsset` and UI auto layout take precedence for this Editor version.
