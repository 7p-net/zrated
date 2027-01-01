# Z-Rated

Internal reference for the Z-Rated wall panels: ESPHome + LVGL touch panels that run each house's Home Assistant. One repository holds every panel in every house. Anything that does something is written once, in its own file, and every panel that needs it includes it. A house only decides placement and names: which tabs it shows, where each widget sits, its entity ids and its colour theme. A fix to a shared file reaches every panel on its next build.

**Contents:** [Panels](#panels) · [Features](#features) · [Hardware](#hardware) · [Repository layout](#repository-layout) · [Naming](#naming) · [How a panel is put together](#how-a-panel-is-put-together) · [Design rules](#design-rules) · [Notifications](#notifications) · [Home Assistant setup](#home-assistant-setup) · [Building](#building) · [Moving or renaming a panel](#moving-or-renaming-a-panel) · [Known limits](#known-limits) · [Enclosures](#enclosures)

---

## Panels

| Device | House | Hardware | Notes |
|---|---|---|---|
| `zrated-office-w4` | beacon | Waveshare 4.3B, encoder, piezo | builds from this repo |
| `zrated-bedroom-w4` | beacon | Waveshare 4.3B | builds from this repo |
| `zrated-living-w4` | beacon | Waveshare 4.3B | builds from this repo |
| `zrated-test-w4` | beacon | Waveshare 4.3B | builds from this repo; the panel to try changes on first |
| `zrated-office-c7` | beacon | CrowPanel 7", audio V1, battery | builds from this repo (HA still lists its pre-rename build until reinstalled) |
| `zrated-bedroom-c7` | beacon | CrowPanel 7", audio V1, battery | new panel; first install over USB |
| `zrated-office-c10` | alpha | CrowPanel 10", audio V1, battery | ready to flash from `devices/alpha/` (renamed; first install needs `use_address`) |
| `zrated-bedroom-w4` | alpha | Waveshare 4.3B | ready to flash from `devices/alpha/` (renamed from `zrated-bedroom`) |

Both houses have a `zrated-bedroom-w4`. That is fine: each house has its own Home Assistant, so a name only has to be unique within a house. The house's files live in their own folder (`devices/alpha/`, `local/alpha/`).

---

## Features

### Every panel
- **Tabs across the top** with a settings **gear** at the right end. The gear is gray normally, gold on Settings, **green while a Home Assistant notification is waiting**, and **red while Wi-Fi or Home Assistant is down** (red wins).
- **Home Assistant notifications** on every panel, cleared from any panel: see [Notifications](#notifications).
- **Lights by room:** a room button (whole group) and its lights in one row, a short vertical rule between them, rules between rooms. Tap toggles, hold opens a brightness pop-up (a fan light opens fan speed). An "on" light gets a faint gold fill with a gold icon and name.
- **Climate:** a dial with the set point, −/+ tucked into the base of the arc, mode keys, an HVAC fan key, and four readings chosen by the house. The action word is blue while cooling and orange while heating.
- **Settings:** brightness, dimmed level, dim after, screensaver after, screen off after, **Home screen** (return to Home after N minutes, default 5). Device card: location, name, Wi-Fi, IP, Home Assistant link, presence, uptime, firmware, **battery** (CrowPanels only, see below), Restart.
- **Screen care:** dim, then a clock screensaver with slowly turning gears whose colours, sizes and positions reshuffle each time; then the backlight off. Touch wakes it.
- **Themes:** one file per colour scheme (`themes/`), picked per house. Both houses use `blue`.
- **12 or 24 hour clock**, per panel (`cfg_clock_24h`).
- **Boot logo** on a background matched to the logo's own colour.

### 4.3" Waveshare panels (`s3`)
- **Home:** large clock, date, a faint rule level with the gap between the two quick-button rows, weather (gold icon), High / Low with the values in white, and four **quick buttons** (the only room-specific part of a 4.3" panel): light, cover, fan, media, action or lock. Hold opens the same pop-up as on the tabs. A lock locks on a tap and unlocks only on a hold.
- **Now playing:** while the house player plays, the last row of Home shows a gold note and the song title.
- **Update button** in Settings: hold it and HA rebuilds and installs the panel from the latest push (see Update button).
- **Volume knob** (rotary encoder) on every 4.3": turn for volume, push for play/pause. While a pop-up is open it drives the pop-up instead: brightness 5 % a click, fan one speed a click, shade clockwise open / counter-clockwise close (push stops); a push closes the brightness and fan pop-ups. While turning, the volume number shows bottom right and a thin gold line along the bottom of the cards grows with it; both go 2.5 s after the last click. A push shows "Playing" / "Paused" in the same place.
- **Piezo chime** for alerts on every 4.3" (silent where no piezo is fitted).
- **Tabs used by beacon:** Home, Lights, Shades (shades + ceiling fans), Climate, Media (art, metadata, transport, volume, stations), Scenes.
- **Tabs used by alpha:** Home, Lights, Climate (adds a heat/cool mode key), **Utility** (front door lock, garage door, attic vent, fans), **Sensors** (room temperature and humidity, attic, garage, soil moisture with sensor battery).

### CrowPanel 7" / 10" (`p4`)
- **Home:** weather, thermostat, lights and media cards (beacon); weather, thermostat, lights, fans and access lists (alpha). Time and date in the tab bar.
- **Media tab** (beacon): album art, title (scrolls), artist, album, transport and volume groups, station presets.
- **Printer** and **Markets** tabs (beacon), **Plants**, **Sensors**, **HVAC** tabs (alpha).
- **Speaker:** notification chime (ship preamble) and HA announcements through the panel's own speaker, with alert and announcement volumes and test buttons in Settings.
- **Battery:** level, voltage and state from the board's STC8 helper chip, in Home Assistant and on the Settings Device card.

---

## Hardware

### Waveshare ESP32-S3-Touch-LCD-4.3B (`w4`)

| Part | Notes |
|---|---|
| Display | 800x480 RGB, GT911 touch |
| MCU | ESP32-S3, 8 MB flash, octal PSRAM (80 MHz) |
| IO expander | CH422G: display reset, display enable, touch reset, encoder button |
| Power | 5 V, 2 A or better over USB-C |
| Battery | CS8501 charger with a battery switch, CHG/DONE LEDs only. **There is no battery-voltage sensing on this board** (no BAT_ADC line, no gauge), so the 4.3" panels show no battery level. |

| Function | Pin |
|---|---|
| I2C SDA / SCL | GPIO8 / GPIO9 |
| Touch interrupt | GPIO4 |
| Display reset / enable / touch reset | CH422G 3 / 2 / 1 |
| Backlight PWM | GPIO44, inverted, 25 kHz (**needs the jumper below**) |
| Encoder A / B | GPIO11 / GPIO12 |
| Encoder push button | CH422G EXIO4 (active low) |
| Piezo + | GPIO13 (LEDC PWM) |

**Backlight jumper (required for dimming).** Out of the box the backlight is only on or off. Solder a short wire from the test pad marked **`BL`** on the back of the board to **GPIO44**, the fifth pin down on the right-hand side of the ESP32 module. The firmware drives GPIO44 as an inverted PWM output. Without the jumper the brightness and dimming settings do nothing.

**Encoder and piezo on the SD-card header.** The unused SD-card slot gives access to enough pins:

| SD pin | Use |
|---|---|
| 1 | not used |
| 2 | encoder push button (→ CH422G EXIO4) |
| 3 | encoder A (GPIO11) |
| 4 | not used |
| 5 | encoder B (GPIO12) |
| 6 | GND: encoder C, encoder button, piezo − |
| 7 | piezo + (GPIO13) |
| 8 | not used |

The piezo needs a real PWM-capable pin, which is why the encoder's button sits on the CH422G expander instead of a GPIO. Both are in the shared 4.3" hardware file, so every 4.3" panel has the code; a panel without the parts fitted just never sees the knob turn and stays silent.

References: Waveshare wiki "ESP32-S3-Touch-LCD-4.3B" (schematic ESP32-S3-Touch-LCD-4.3B-Sch.pdf). Display cutout for an enclosure: 111.30 x 74 mm.

### Elecrow CrowPanel Advanced 7" (`c7`, DHE04107D) and 10.1" (`c10`)

| Part | Notes |
|---|---|
| Display | 1024x600 MIPI-DSI (EK79007 on the 7"), GT911 touch |
| MCU | ESP32-P4, 16 MB flash, 360 MHz |
| Wi-Fi | The P4 has no radio: Wi-Fi runs on the on-board ESP32-C6 over SDIO (`esp32_hosted`) |
| Power | 5 V, 2 A or better |
| Battery | PH2.0 lithium connector with a charger; level read from the STC8 helper (below) |

| Function | Pin |
|---|---|
| Touch I2C SDA / SCL (bus_a) | GPIO45 / GPIO46 |
| Touch reset / interrupt | GPIO40 / GPIO42 |
| Display reset | GPIO41 |
| Backlight PWM / power enable | GPIO31 / GPIO29 |
| ESP32-C6 SDIO: reset / cmd / clk | GPIO32 / GPIO19 / GPIO18 |
| ESP32-C6 SDIO d0..d3 | GPIO17 / 16 / 15 / 14 (V1.1 and later) |
| Audio LRCLK / BCLK / data | GPIO21 / GPIO22 / GPIO23 (V2.0 adds MCLK GPIO24) |
| Speaker amplifier enable | GPIO30 |

**Board revision** (silkscreen on the back) picks the files:

| Board | Audio file | `p4_engineering_sample` |
|---|---|---|
| V1.0 to V1.3 | `hw/p4-audio-v1.yaml` (two NS4168 amps, shared enable on GPIO30, active low; R71 holds them off until the firmware enables them) | `"true"` (default) |
| V2.0 | `hw/p4-audio-v2.yaml` (codec into an NS4263B amp) | `"false"` |

- On a **V1.0** board the SDIO data lines run the other way. If Wi-Fi never connects, set `sdio_d0`..`sdio_d3` to GPIO14 / 15 / 16 / 17.
- On V1.x both amplifiers share one enable pin; the firmware keeps them off except while playing (`cfg_amp_always_on: "true"` on the 10", which needs them on to play reliably).
- **Battery (STC8 helper):** there is no battery ADC pin. A small STC8 microcontroller on I2C (address **0x2F**) reports it: millivolts as a u32 at register 0x04, percent at 0x08, state at 0x09 (0 idle, 1 charging, 2 full, 3 on battery, 4 error). `hw/p4-battery.yaml` reads it every 15 s. The Settings row stays hidden unless the chip answers, and polling stops after three failed reads. With no cell fitted the chip still answers and reports about 4.6 V "Full" (the charger's output).

---

## Repository layout

| Folder | Holds | Rule |
|---|---|---|
| `common/` | Behaviour every panel shares, on any board: `alerts` (HA notifications), `popups` (light / fan / shade on the CrowPanels), `speaker` (chime, announcements, volumes), `screensaver`, `display-power` (brightness, dim, screen off, wake), `home-return`, `boot` (logo) | written once; no house values, no board details |
| `platform/` | One base per chip family: `p4-core` (1024x600 CrowPanels), `s3-core` (800x480 Waveshare). Tab bar and gear, fonts and icon glyph lists, styles, page plumbing; loads `themes/graphite` as the default theme | provides the font and style names everything else uses |
| `themes/` | One colour scheme each (`blue`, `graphite`): every `c_*` colour plus card outline and active opacity. Same keys in every file | the only place a colour is defined |
| `hw/` | One board each, plus its add-ons: display, touch, backlight, Wi-Fi chip, audio, battery, encoder, piezo | hardware only |
| `widgets/` | Screen pieces with their own logic: tabs, cards, rows, cells, quick buttons, pop-ups, shared data files (`*-data-*`) | placed by `vars:` (page, x, y, row ...), never edited per house |
| `houses/<house>/` | `house.yaml`: entity ids, addresses, time zone, house settings and its theme. `layout-<platform>-<size>.yaml`: which tabs a panel shows and where each widget sits | placement and names only, no lambdas |
| `devices/` | One manifest per panel: platform, hardware, the common functions, its layout, its house. Alpha's in `devices/alpha/` | a list of includes |
| `local/` | One file per panel to paste into the ESPHome dashboard: the GitHub hook, secrets, the HA address. Alpha's in `local/alpha/` | copied, never included |
| `sounds/` | Notification chime (`ship-preamble.mp3`) | |
| `docs/enclosures/` | 3D-printable cases and stands for all three boards | |

A house never copies a widget to change it. If a house needs something a widget can't do, the widget gets a new `vars:` option or substitution, or a new widget is added, where every house can use it. **No per-panel exceptions:** behaviour is the same on every panel of a type; panels that aren't updated simply keep their old build.

---

## Naming

**Houses** go by code names, never by who lives there: `alpha`, `beacon`. A new house gets a new code name. Only files under `houses/` may name a house; no person's name appears anywhere in the repo or in commit messages.

**Panels** are `zrated-<room>-<type>`, type `w4` (Waveshare 4.3"), `c7` / `c10` (CrowPanel 7" / 10"). No house in the name.

**Files:** lowercase, hyphens only.
- `common/<function>.yaml`: no platform prefix, works on every board
- `platform/`, `hw/`, `widgets/`: `<platform>-<kind>-<name>.yaml`
  - platform `p4` (CrowPanels, 1024x600) or `s3` (Waveshare 4.3", 800x480)
  - kinds: `core`, `hw`, `audio`, `battery`, `encoder`, `piezo`, `tab`, `card`, `data`, `popups`; on `s3` also `quick` (Home quick button), `light`, `shade`, `fan`, `scene`, `setting`, `util` (Utility rows), `sensor` (Sensors rows)
  - sub-parts add a level: `p4-card-lights-row.yaml`, `s3-util-cover.yaml`
- `houses/<house>/house.yaml`, `houses/<house>/layout-<platform>-<size>.yaml`
- `devices/[<house>/]<device_name>.yaml`: the file name equals the ESPHome `device_name`

**Substitution keys:**

| Prefix | Meaning | Lives in | Example |
|---|---|---|---|
| `ent_` | a Home Assistant entity id | `house.yaml` (or the device file for one panel) | `ent_climate`, `ent_kitchen_group`, `ent_kitchen_1` |
| `cfg_` | a setting | default in the file that uses it, override in `house.yaml` or the device file | `cfg_tz`, `cfg_clock_24h`, `cfg_cl_modes` |
| `c_` | a theme colour | `themes/<theme>.yaml` only | `c_bg`, `c_gold`, `c_text` |
| no prefix | include `vars:` for one widget | the layout's include line | `x`, `y`, `page`, `row`, `col`, `room`, `slot` |

**Lights:** a room is `ent_<room>_group`, its lights `ent_<room>_1..3`, a ceiling fan light's fan `ent_<room>_fan`.

**Ids in code:** pages `pg_<tab>`, tab buttons `tab_<tab>`, light rows `grp_<room>`, overlays `ov_<name>`, quick buttons `qk_<slot>`, Utility rows `ur_<key>`, Sensors rows `sr_<key>`.

---

## How a panel is put together

The YAML in the ESPHome dashboard is only the hook to this repo plus secrets (`local/`). It pulls `devices/[<house>/]<device_name>.yaml`, which lists, in order:

1. `platform` (chip family; it loads the default theme)
2. `hw` (board) and its add-ons: `audio`, `battery` on the CrowPanels. On the 4.3" the board file itself includes the encoder and piezo.
3. the `common/` functions: `popups`, `alerts`, `speaker`, `screensaver`, `display-power`, `boot`, `home_return`. Order matters for which overlay draws on top (boot logo above everything; on the 4.3", `alerts` comes after the layout so the alert draws above its pop-ups).
4. `layout`: the house's layout file, which includes the tabs left to right and places every widget
5. `house` **last**, so its values (and its theme) override the defaults
6. on the 4.3": the four Home quick buttons (`qk_0..qk_3`), the only room-specific lines

### How the pieces connect
- **Events:** the owner declares an almost empty script and others add to it with `- id: !extend <script>` (the steps are appended): `on_ha_connected`, `settings_changed` (platform), `on_wake` (`display-power`), `play_chime` (`alerts`; filled in by `speaker` or `hw/s3-piezo`), `gear_hold` (platform; `alerts` adds the notification), `media_changed`, `media_art_changed` (`p4-data-media`).
- **Idle steps** are owned by their file through `lvgl: on_idle:` (lists from several files are joined): dim and off in `display-power`, sleep in `screensaver`, back to Home in `home-return`.
- **Widgets add themselves** to a page with `id: !extend <page>` and to a container with `id: !extend <id>` (light rows into `lights_card`, Utility rows into `util_l` / `util_r`, Sensors rows into `sens_l` / `sens_r`).
- **Tabs add their own button** to the tab bar (`platform/p4-tab-button.yaml`, `widgets/s3-tab-page.yaml`).
- **Positions** come from `vars:` and arithmetic in substitutions, e.g. `y: ${8 + n * pitch}`. Integers used in arithmetic must be unquoted substitutions.
- **Data files** (`*-data-*`) are included once per panel, from the layout.
- **Screen size** comes from `cfg_screen_w` / `cfg_screen_h` (platform), so full-screen overlays in `common/` fit any panel.

---

## Design rules

These came out of a long series of reviews on the real panels. Keep to them when adding anything.

- **One look and behaviour across sizes:** the 4.3", 7" and 10" must feel like the same product: same fonts, icons, colours and gestures.
- **Plain backgrounds;** cards are filled (`c_card`) with **no outline**, separated by a **4 px gap**. Every tab, Home included, has its card; most cards have no title.
- **Colour use:**
  - names, titles and idle icons are **gray** (`c_soft`, `c_dim`)
  - entity **values** and the **selected** option are **white** (`c_text`); readings are written `Label: value` with the value white
  - something **on / open / playing** shows a **gold icon** (`c_gold`) at 75 % opacity (`cfg_active_opa`), with no fill
  - the one fill for state is a **light that is on**: a faint gold fill (8 %) with gold icon and name; room buttons show only a gold icon
  - no brown or amber button fills anywhere
- **No state text on buttons:** a button shows its icon and name only; the icon colour is the state.
- **Icon sizes** no larger than the 7": tabs 20 px, lights / rows / settings 22, keys and quick buttons 28, climate −/+ 36.
- **Gestures:** tap toggles (`on_short_click`, so a hold never also toggles); hold opens a pop-up (brightness, fan speed, open/stop/close).
- **Groups of like buttons** are one rounded block (− value +, transport, volume, open/stop/close). Side-by-side cover buttons read **close · stop · open**, left to right.
- **Rules:** a thin horizontal rule between rows of controls (a row, not a cluster); a short vertical rule between a room button and its lights.
- **Organise by function, not by room** (Lights, Climate, ...). The only room-specific part of a panel is its Home quick buttons.

---

## Notifications

Messages reach a panel only as **Home Assistant persistent notifications** (the old per-panel `notification_show` action and text fields are gone).

| Notification id | On every panel |
|---|---|
| starts with `*` (e.g. `*hvac`, `*leak`) | **Alert:** pops up at once, wakes the screen, plays the chime (speaker or piezo), gear turns green |
| anything else (HA's own notices, integrations) | Gear turns **green** only; **long-press the gear** to read it |

- **Dismiss** in the pop-up closes it and dismisses the notification in HA, which clears it on every panel.
- Tapping outside the pop-up just closes it; the notification stays and the gear stays green.
- Dismissing in HA (or on another panel) turns every gear back and closes any pop-up showing it.
- To make a new automation's notification an alert, start its id with `*`. Nothing else needs changing.

**How it works.** The HA automation **"Display - Panels show HA notifications"** triggers on every persistent notification added, updated or removed, and calls each listed panel's `esphome.<panel>_ha_notify(notification_id, title, message)` or `esphome.<panel>_ha_notify_clear(notification_id)`. The panel decides by the id's first character whether to pop up. A long-press or Dismiss on the panel calls `persistent_notification.dismiss` in HA.

- **Every panel must be listed** in that automation's two `parallel` blocks. Add a panel only once it runs code with `ha_notify`: a missing action stops the whole run (`continue_on_error` does not cover "action not found").
- Current alerts: **"HVAC - Plant State Notification"** (`*hvac`: cooling tower / boilers / inactive) and **"HVAC - Leak Sensor"** (`*leak`: detected / cleared; the cleared message replaces the detected one under the same id).
- A panel holds **one** notification, the latest (see [Known limits](#known-limits)).

---

## Home Assistant setup

For each panel, in **Settings → Devices & services → ESPHome → the panel → Configure**, turn on **Allow the device to perform Home Assistant actions**. Without it, buttons that call HA actions and the notification Dismiss do nothing.

- **Volume knob:** needs `ent_script_volume_up`, `ent_script_volume_down` and `ent_media_player` in the house file (beacon: the volume scripts and `media_player.kitchen`). A house without them keeps placeholder defaults and the knob does nothing useful.
- **Album art:** from the Convert Media Album Art integration (writes a BMP, exposes a sensor with its URL).
- **Markets tab:** reads `sensor.zrated_quote_1..5` / `sensor.zrated_chart_1..5`, symbols in `input_text.zrated_symbols`.
- **Printer tab:** Bambu Lab integration sensors (`printer_prefix`) and a snapshot at `www/zrated/p1p.jpg`.
- **Wake on occupancy:** the automation "Display - Office panels wake on occupancy" presses the office panels' Wake Display buttons every minute while the room is occupied (the keep-alive must be shorter than the panel's sleep timeout).
- A panel's firmware update entity (`update.<panel>_firmware`) exists but is disabled by the integration; it only offers ESPHome version updates, not config changes.
- To see which build a panel runs: its device page in HA shows the firmware compile time (`sw_version`, e.g. `2026.12.2 (2026-12-26 18:39:54)`).

---

## Building

### Versions and requirements
- **ESPHome 2026.11 or newer** (`min_version` is set); developed and validated on **2026.12.2** (LVGL 9.6, ESP-IDF 6.1). Update the ESPHome app before installing new code.
- The build machine needs **internet access**: the repo, fonts (Montserrat, Material Design Icons) and the chime are downloaded during the build.

### Secrets (in each house's ESPHome `secrets.yaml`, never in this repo)
`wifi_ssid`, `wifi_password`, `api_key`, `github_user`, `github_token`, plus `ota_pass` only for a panel's first install from this repo. **No `!secret` anywhere in this repo**: ESPHome cannot read secrets inside a remote package. No captive portal or fallback AP on any panel.

### The local file
```yaml
packages:
  zrated:
    url: https://github.com/7p-net/zrated
    ref: main
    username: !secret github_user      # fine-grained token, Contents: read-only, this repo only
    password: !secret github_token
    files: [devices/zrated-office-w4.yaml]
    refresh: 0s
```
- **Use `refresh: 0s`.** With `refresh: 300s` ESPHome reuses its copy of the repo for 5 minutes, so an install right after a push can silently build the old code. `0s` costs a few seconds per build.
- Before making the repo **private**, every local file needs the `username` / `password` lines (beacon's local files do not have them yet).

### Private repo: the chime file
The CrowPanels download the chime at build time from `raw.githubusercontent.com/7p-net/zrated/main/sounds/ship-preamble.mp3` (`cfg_chime_file` in `common/speaker.yaml`). That address stops working once the repo is private, and the 7" / 10" builds will fail. Before going private, copy `sounds/ship-preamble.mp3` to HA's `www/zrated/` and point `cfg_chime_file` at `<HA address>/local/zrated/ship-preamble.mp3`, or host it elsewhere.

### Faster builds: the Mac build server
ESPHome Device Builder can hand compiles to another machine; installs still go out from HA.
```bash
python3.12 -m venv ~/.venvs/esphome
~/.venvs/esphome/bin/pip install --upgrade 'esphome-device-builder[esphome]'
~/.venvs/esphome/bin/esphome-device-builder --remote-build-only ~/esphome-builder
```
Pair it from HA: ESPHome → Settings → Send builds → Pair with a build server, enter the Mac's IP and port 6055, check the fingerprint, enter the printed key. Keep the Mac awake and its ESPHome version matched to the add-on (re-run the `pip` line after each add-on update). A launchd job can start it at login. (The old `esphome dashboard` command was removed from ESPHome; use `esphome-device-builder`.)

### Things to know
- **Cold builds:** a new device name, an ESPHome update or a new build machine compiles everything (several minutes on the Mac, 10-20 on the HA VM). The first build on a new machine also downloads the toolchains.
- **`NOTE ... ignored because it is not displayed` lines** in the log are harmless ESP-IDF Kconfig notes.
- **Warnings vs errors:** `warning:` lines (for example a deprecated LVGL call) don't stop a build; `error:` does.
- **LVGL 9.6:** show and hide with `lv_obj_set_hidden(obj, bool)`; the flag functions (`lv_obj_set_flag`, `add_flag`, `clear_flag` for HIDDEN) are deprecated.
- **New icons:** every MDI glyph must be in the glyph list of each `mdi_*` font in the platform file, or it draws blank. No duplicates in a list (the build fails).
- **API action variables** arrive as `StringRef`, not `std::string`: use `.str()` / `.empty()`.
- **Theme gotcha:** LVGL's stock theme paints checked or pressed buttons red/orange. Every checkable widget sets its own `bg_color` / `bg_opa` in `checked:` and `pressed:`.
- **Flex rows:** with `flex_align_cross: CENTER` also set `flex_align_track: CENTER`, or the row sits at the top. An obj with no width is narrow; use `SIZE_CONTENT` or `flex_grow`.
- Lambdas reach a `buttonmatrix` through `id(x)->obj`; other widgets are `lv_obj_t *`.
- **YAML booleans:** never name a script parameter `on`, `off`, `yes` or `no`, and quote labels like `'Off'`.
- **Test first** on `zrated-test-w4` (or one panel) before installing on the rest.

### Validating a change without a panel (how changes are checked before a push)
1. `esphome config <file>` for an affected panel of each type (a wrapper YAML that includes the local `devices/...` file instead of the GitHub package).
2. `esphome compile --only-generate` to produce `main.cpp`.
3. Extract every lambda from `main.cpp` and compile it with `g++ -fsyntax-only` against the LVGL headers, with ESPHome types stubbed. One known false alarm: `ESPTime::strftime` in `p4-core`.

This catches YAML, substitution and C++ errors in minutes. It does not catch layout problems or runtime behaviour, so a new screen still gets looked at on the test panel.

---

## Update button

Settings → Device card → **Update** (hold it; a tap only says "Hold to update").
Home Assistant asks the ESPHome Device Builder to compile this panel's config
from the latest push and install it over the air. The panel shows "Update
queued" and restarts on the new firmware when the job is done. The job shows in
the Device Builder like any install, and builds on the Mac build server when
one is paired.

How it works: the panel calls `script.zrated_update` with its device name.
The script asks the Device Builder for its device list, finds the panel's
config file by name (the file can be called anything, e.g. `waveshare1.yaml`),
then POSTs the Device Builder's own `install` tool (its MCP endpoint,
`/api/mcp`) on the add-on's ingress port. HA reaches that port on 127.0.0.1
without a login, because the add-on runs on the host network and trusts
loopback. If the file isn't found or the Device Builder refuses, the script
raises an HA notification (`zrated_update_<device>`), so the gear turns green.
`script.zrated_update` lives in HA (Settings → Scripts), created from the UI.

Once per house, in `configuration.yaml` (then restart HA):

```yaml
rest_command:
  zrated_install:                      # Z-Rated panels: hold Update in Settings
    url: http://127.0.0.1:65027/api/mcp   # the add-on's ingress_port
    method: POST
    content_type: application/json
    timeout: 30
    payload: >-
      {"jsonrpc":"2.0","id":1,"method":"tools/call",
       "params":{"name":"install","arguments":{"configuration":"{{ configuration }}"}}}
  zrated_builder_devices:              # the Device Builder's device list (script.zrated_update reads it)
    url: http://127.0.0.1:65027/api/mcp
    method: POST
    content_type: application/json
    timeout: 30
    payload: '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_devices","arguments":{}}}'
```

- **Ingress port:** `65027` is beacon's. Find a house's in Settings → Apps →
  ESPHome Device Builder (or the Supervisor API, `ingress_port`). It survives
  restarts and updates; reinstalling the add-on can change it.
- **File name:** found by device name, so no per-panel setting.
- **Latest code:** the local files use `refresh: 0s`, so every build fetches
  the repo. With a longer refresh the button can rebuild old code.
- Needs the panel's "Allow the device to perform Home Assistant actions"
  option on (it already is: the panels call light and media actions).

## Moving or renaming a panel

1. Paste the panel's `local/...` file into the ESPHome dashboard (a new file named after the device), set `cfg_ha_url`, keep the house's `secrets.yaml` and `custom/logo.bmp`.
2. **Renamed panel, first install only:** add `use_address: <old-name>.local` under `wifi:`. If the old firmware used an OTA password, keep `password: !secret ota_pass` and `allow_plaintext_upload: true` under `ota:` for that one install. Remove all three afterwards.
3. Install. If the build fails, nothing on the panel changes; paste the old file back if needed.
4. HA finds a renamed panel as a new device: adopt it with `api_key`, delete the old offline device, and update anything using the old entity names. Add the panel to the notification automation.
5. Entity ids in HA keep their old names after a device rename (e.g. `button.zrated_office_show_notification`); only new entities get the new name.

---

## Known limits

- **One notification per panel.** A panel keeps only the latest. If two are waiting, dismissing the newer one leaves the older one in HA with no green gear.
- **No battery level on the 4.3"**: the board has no way to measure it.
- **Utility tab HVAC fan** is not shown on alpha's 4.3": its switch picks low/high speed, so an on/off button would mislead; the Climate tab's fan key handles it.
- **Automatic install on a new commit** is not set up. Staying inside HA would need the ESPHome Update Manager integration (HACS) for force-install plus a GitHub commit sensor; the plan was: wait 15 min after the last push, install the test panel first, then the rest one at a time.

---

## Enclosures

`docs/enclosures/`:

| Folder | Board | Contents |
|---|---|---|
| `waveshare-4-3/` | Waveshare 4.3B | Desk stand / enclosure STL (`enclosure.stl`) |
| `crowpanel-7/` | CrowPanel 7" | Clamshell shell, cover and stand STLs, CadQuery source, renders, print notes and hardware list |
| `crowpanel-10/` | CrowPanel 10.1" | The original clamshell the 7" was scaled from: STLs, CadQuery source, renders |

**Waveshare 4.3" stand:** holds the panel at a desk angle with a USB-C panel-mount socket for the cable. Display cutout 111.30 x 74 mm. Print in PLA Matte or PETG, 0.2 mm layers, 100 % infill, tree supports (strong, 3 mm branches, 0.1 mm top/bottom Z distance).

**CrowPanel cases:** PETG or ASA, no supports, each STL already in print orientation. Use 35-40 % (or 100 %) infill and ironing on the stand; 15 % left a rippled top. M3 heat inserts and screws as listed in each folder's README.
