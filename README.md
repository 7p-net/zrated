# Z-Rated

One repository for every Z-Rated wall panel in every house. Anything that does something is written once, in its own function file, and every panel that needs it calls it. A house only decides placement and names: which tabs it shows, where each widget sits, its entity ids and its colours. A fix to a function file reaches every panel on its next build.

## Layout

| Folder | Holds | Rule |
|---|---|---|
| `common/` | Behaviour shared by every panel, on any board: `screensaver`, `display-power` (brightness, dimming, screen off, wake), `alerts` (notification pop-up), `popups` (light, fan, shade), `speaker` (chime and volumes), `boot` (logo) | written once; no house values, no board details |
| `platform/` | One base per chip family: `p4-core` (1024x600 CrowPanels), `s3-core` (800x480 Waveshare, tabs across the top, Settings behind the gear). Top bar or header, fonts, styles, page plumbing; loads `themes/graphite` as the default | provides the font and style names `common/` and `widgets/` use |
| `themes/` | One colour scheme each (`blue`, `graphite`): every `c_*` colour plus card outline and active opacity, same keys in every file | the only place a colour is defined |
| `hw/` | One board each: display, touch, backlight, Wi-Fi chip, audio | hardware only |
| `widgets/` | Reusable screen pieces with their own logic: cards (weather, thermostat, lights rows and cells, list rows, HVAC), whole tabs (Media, Printer, Markets, Plants, Settings), shared data files (`*-data-*`) | placed by `vars:` (page, x, y ...), never by editing the file |
| `houses/<house>/` | `house.yaml`: every entity id, address, time zone, and which theme it uses. `layout-<platform>-<size>.yaml`: which tabs a panel shows and where each widget sits | placement and names only, no lambdas or scripts |
| `devices/` | One manifest per panel: platform, hardware, the common functions it calls, its layout, its house | a list of includes |
| `local/` | One file per panel to paste into the ESPHome dashboard: the GitHub hook, secrets, the Home Assistant address | copied, never included |
| `sounds/` | Notification chime | |

A house never copies a widget to change it. If a house needs something a widget can't do, the widget gets a new `vars:` option or a new widget file is added to `widgets/`, where every house can use it.

## Naming rules

**Houses** go by code names, never by who lives there: `alpha`, `beacon`. A new house gets a new code name.

**Files.** Lowercase, hyphens only.

**Panels** are `zrated-<room>-<type>`, type `w4` (Waveshare 4.3"), `c7` / `c10` (CrowPanel 7" / 10"): `zrated-office-w4`. No house in the name: each house has its own Home Assistant, so a name only has to be unique within a house (the device file picks the house).

- `common/<function>.yaml`: no platform prefix, works on every board
- `platform/`, `hw/`, `widgets/`: `<platform>-<kind>-<name>.yaml`
  - platform: `p4` (CrowPanel 7" and 10", 1024x600) or `s3` (Waveshare 4.3", 800x480)
  - kind: `core`, `hw`, `audio`, `tab`, `card`, `data`, `bar`; on `s3` also `quick` (Home quick button), `light`, `shade`, `fan`, `scene`, `setting` (rows and buttons that add themselves to a tab)
  - sub-parts add a level: `p4-card-lights-row.yaml`, `p4-card-lights-cell-fan.yaml`
- `houses/<house>/house.yaml` and `houses/<house>/layout-<platform>-<size>.yaml` (`layout-p4-7`, `layout-p4-10`, `layout-s3-4`). Only files under `houses/` may name a house.
- `devices/<device_name>.yaml`: the file name equals the panel's ESPHome `device_name`. Names only have to be unique within a house, so house alpha's panels sit in `devices/alpha/` and `local/alpha/` (both houses have a `zrated-bedroom-w4`).

**Substitution keys.**

| Prefix | Meaning | Lives in | Example |
|---|---|---|---|
| `ent_` | a Home Assistant entity id | `house.yaml` (or the device file if it belongs to one panel) | `ent_climate`, `ent_kitchen_group`, `ent_kitchen_1` |
| `cfg_` | a setting | default in the file that uses it, override in `house.yaml` | `cfg_tz`, `cfg_climate_min`, `cfg_gear_tick` |
| `c_` | a theme colour | default in the platform file, override in `house.yaml` | `c_bg`, `c_gold` |
| no prefix | include `vars:` for one widget | the layout's include line | `x`, `y`, `page`, `row`, `col`, `room` |

**Lights.** A room is `ent_<room>_group`, its cells are `ent_<room>_1..3`, a ceiling fan's fan entity is `ent_<room>_fan`.

**Ids inside the code.** Pages `pg_<tab>`, tab buttons `tab_<tab>`, lights `grp_<room>` and `c_<room>_<col>`, overlays `ov_<name>`. Sensors are prefixed by what they feed: `st_` state, `br_` brightness, `pct_` fan speed, `wx_` weather, `th_` thermostat, `mp_` media, `pr_` printer.

## How a panel is put together

The ESPHome file on the device is only the hook to this repo plus secrets (see "Moving a panel over" below). It pulls `devices/<device_name>.yaml`, which lists, in order:

1. `platform` for the chip family
2. `hw` (board) and `audio`
3. the `common/` functions, in this order: `popups`, `alerts`, `speaker`, `screensaver`, `display-power`, `boot`. The order sets which overlay draws on top (boot logo above everything).
4. `layout`: the house's layout file for this panel, which includes the tabs left to right (settings last) and places every widget: `!include {file: ../../widgets/p4-card-weather.yaml, vars: {page: pg_home, x: 8, y: 64}}`
5. `house` last, so its values override the defaults

A panel without a speaker leaves out `common/speaker.yaml`. The 4.3" panels have no audio at all, and leave out `popups` and `alerts` too (their lights tab has its own brightness panel).

## How the pieces connect

- **Events** let one file react to another without knowing it exists. The owner declares an almost empty script; others add to it with `- id: !extend <script>`:
  - `on_ha_connected` (platform): Home Assistant just connected
  - `settings_changed` (platform): a display or volume setting changed; the Settings tab redraws
  - `on_wake` (`common/display-power`): the screen woke; the screensaver hides itself
  - `play_chime` (`common/alerts`): a notification is showing; `common/speaker` plays the preamble
  - `media_changed`, `media_art_changed` (`widgets/p4-data-media`): now playing changed
- **Idle steps** are each owned by their function file through `lvgl: on_idle:` (lists from several files are joined): dim and screen off in `display-power`, sleep in `screensaver`.
- **Widgets add themselves to a page** with `id: !extend <page>`, and to a container with `id: !extend <id>` (lights rows and cells into `lights_card`, list rows into their list card).
- **Tabs add their own button** to the top bar through `platform/p4-tab-button.yaml` (`widgets/s3-tab-page.yaml` on the 4.3").
- **4.3" Home quick buttons** are the only room-specific part of a 4.3" panel: they are included in the device file, any kind (`light`, `cover`, `fan`, `media`, `action`) in any of the four slots; `cfg_qk_*` sets their size.
- **Positions** come from `vars:` and simple arithmetic in substitutions, for example `y: ${34 + row * 70}`.
- **Data files** (`*-data-*`) are included once per panel, from the layout, never from inside a widget.
- **Screen size** comes from `cfg_screen_w` / `cfg_screen_h`, set by the platform file, so full-screen overlays in `common/` fit any panel.

## Rules that keep it working

- **Colour use on the 4.3" panels** (`s3`): names, titles and idle icons are gray (`c_soft`, `c_dim`); entity values (state, level, readings) and the chosen option in a set (mode, fan speed, station) are white (`c_text`); something that is on, open or playing shows a gold icon (`c_gold`), with no fill. The one fill for state is a light that is on: a faint gold fill (20 %) with gold icon and name, as on the 7"; room buttons show only a gold icon. Song title, artist and album are gold, as on the 7".
- **No state text on buttons**: a button shows its icon and name only; the icon colour is the state. Values (readings, levels) appear only where there is room for them, outside buttons.
- **Icon sizes no larger than the 7"**: tabs 20 px, lights / rows / settings 22, keys and quick buttons 28.
- **Same behaviour as the 7"**: tap toggles, hold opens the panel for more (a light or room: brightness; a fan light: fan speed; a quick shade: open / stop / close). Toggles use `on_short_click`, so a hold never also toggles. Icons match the 7" where the control is the same (volume down / up); the climate dial keeps - / +.
- New MDI icons must be added to the glyph list of the matching `mdi_*` font in the platform file, or they draw blank.
- Panels need ESPHome 2026.11 or newer. In lambdas show and hide with `lv_obj_set_hidden(obj, bool)` (LVGL 9.6 deprecates the flag functions).
- A flex container with `flex_align_cross: CENTER` also needs `flex_align_track: CENTER`, or its row sits at the top.
- A button whose look should not change when checked or pressed sets `bg_opa: 0%` in `checked:` / `pressed:`; otherwise the LVGL theme paints it orange.
- Lambdas reach a `buttonmatrix` through `id(x)->obj`; other widgets are `lv_obj_t *` directly.
- Never name a script parameter `on`, `off`, `yes` or `no`: YAML reads them as true/false.
- No `!secret` anywhere in this repo: ESPHome cannot read secrets inside remote packages.
- Test a change on one panel before others pull `main`.

## Panels

| Device | House | Hardware | Status |
|---|---|---|---|
| `zrated-office-c7` | beacon | CrowPanel 7", audio V1 | builds from this repo (was `zrated-office-7`) |
| `zrated-office-c10` | alpha | CrowPanel 10", audio V1, battery | ready to flash: `devices/alpha/` (was `montana-panel`, old repository) |
| `zrated-bedroom-w4` (alpha) | alpha | Waveshare 4.3B | ready to flash: `devices/alpha/` (was `zrated-bedroom`, old repository) |
| `zrated-office-w4` | beacon | Waveshare 4.3B | builds from this repo (was `zrated-office`) |
| `zrated-bedroom-w4` | beacon | Waveshare 4.3B | ready to flash (was `zrated-bedroom`, waveshare2.yaml) |
| `zrated-living-w4` | beacon | Waveshare 4.3B | ready to flash (was `zrated-living`, waveshare3.yaml) |
| `zrated-test-w4` | beacon | Waveshare 4.3B | ready to flash (was `zrated-test`, waveshare4.yaml) |

Until a panel shows "builds from this repo", it keeps using its old repository
(its previous repository).

## Moving a panel over

Paste `local/<device_name>.yaml` over the panel's YAML in the ESPHome dashboard,
set `cfg_ha_url` to that house's Home Assistant address, and keep the panel's
existing `secrets.yaml`. `custom/logo.bmp` stays next to it, as today. The
Home Assistant address is kept out of this repo on purpose.


1. Press Install. The device name
   in `devices/` matches the current one (except a renamed panel, step 3), so Home Assistant keeps the same
   device and entities.
2. If the build fails, paste the old file back: nothing on the panel changes
   until an install succeeds.
3. **A panel whose name changes**: for the first install only, add `use_address` under
   `wifi:` with the old name, so ESPHome uploads to the panel at its old
   address. Remove it once the panel is back online under the new name.
   ```yaml
   wifi:
     use_address: <old-device-name>.local
   ```
   Home Assistant then finds it as a new device. Add it with the API key,
   delete the old offline device, and update anything that
   pointed at the old names:
   - the panel's own entities, now `*.zrated_office_c10_*`
     (e.g. `media_player.zrated_office_c10_speaker`)
   - the panel in the HA notification automation
     (`esphome.zrated_office_c10_ha_notify` / `_ha_notify_clear`)
4. After a push to this repo, ESPHome can take up to 5 minutes (`refresh`)
   to see it. Use `refresh: 0s` so every install fetches the latest code.

## Notifications

Messages reach the panels only as Home Assistant persistent notifications.
The HA automation "Display - Panels show HA notifications" sends each one to
every panel (`esphome.<panel>_ha_notify`) and clears it on every panel when it
is dismissed (`esphome.<panel>_ha_notify_clear`). A panel's gear turns green
while one waits. An id starting with `*` (for example `*hvac`, `*leak`) is an
alert: it also pops up at once, wakes the screen and plays the chime; any
other id waits for a long press on the green gear. Dismiss on any panel
dismisses it in HA, which clears it everywhere.
