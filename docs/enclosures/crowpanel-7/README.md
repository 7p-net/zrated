# Z-Rated 7" enclosure and stand

A 3D-printed clamshell case and stand for the Elecrow CrowPanel Advanced 7" (DHE04107D, ESP32-P4, no camera). Printed on a Bambu P1 (256 mm bed).

<img width="800" alt="Assembled case and stand, seen from the front" src="images/assembled.png" />

## Print files

Each STL is already in its print orientation. None needs supports.

| File | Part | Orientation | Size (mm) |
|---|---|---|---|
| `stl/z-rated-v3-7in_shell.stl` | Front shell with the bezel | Bezel face down | 185.6 x 126.0 x 14.7 |
| `stl/z-rated-v3-7in_cover.stl` | Back cover | Floor down | 185.6 x 126.6 x 15.9 |
| `stl/z-rated-v3-7in_stand.stl` | Stand | Base down | 165.0 x 100.2 x 36.2 |

Slicer settings that were recommended for PETG or ASA on a 0.4 mm nozzle:

| Setting | Shell | Cover | Stand |
|---|---|---|---|
| Layer height | 0.16 mm | 0.20 mm | 0.20 mm (the base is 6.0 mm = 30 layers) |
| Wall loops | 3-4 | 3 | 5 |
| Top / bottom layers | 4 / 5 | 4 / 5 | 6 / 5 |
| Sparse infill | Gyroid 15% | Gyroid 15% | Gyroid 35-40%, or 100% (see below) |

On the stand, 15% infill left a rippled top surface (pillowing) on the 10.1" version. Use 35-40% infill or 100%, and ironing on top surfaces. Print a 40 x 40 x 6 mm test slab first to tune it.

## Hardware

| Qty | Part | Used for |
|---|---|---|
| 8 | M3 heat insert, 4.0 mm long | Shell edge columns |
| 8 | M3 x 6 screw | Cover to shell |
| 2 | M3 heat insert, 5.7 mm long | Cover bosses for the stand |
| 2 | M3 x 10 screw (socket head, ball-end hex key) | Stand to cover |
| 4 | 1.0 mm self-adhesive foam pad | On the four board posts |
| 4 | Rubber foot, 10 mm, 1.2 mm recess | Under the stand |
| 1 | USB-C panel-mount jack, 10.6 mm hole | Through the left fin |

The insert bores are 4.0 mm. This is not checked against real inserts, so print a short test coupon first.

## Assembly order

1. Heat-set all inserts.
2. Put the foam pads on the four posts.
3. Lay the board face down in the shell, glass against the bezel.
4. Fit the cover and fasten it with the M3 x 6 screws along the top and bottom edges.
5. Screw the stand on before you plug a cable into the jack. The left stand screw is in line with the plug's path.
6. Mount the jack through the left fin. Route the wires through the square hole in the blade and the round hole in the cover floor.

## Source

`source/z_rated_v3_7in.py` is the editable parametric source and the only source file for this design. It is CadQuery (Python); there is no OpenSCAD file. All settings are in the blocks at the top of the file.

```
pip install cadquery
python source/z_rated_v3_7in.py      # writes the three STLs to source/out/
```

The logo uses Poppins Bold. If that font is not installed, CadQuery falls back to a default font and the lettering changes. The STLs in `stl/` are the files that were actually printed.

Settings you are most likely to change:

| Variable | What it does |
|---|---|
| `ACTIVE_X`, `ACTIVE_U` | Where the lit area sits on the board. These set the bezel window. |
| `WINDOW_MARGIN` | Gap between the window and the lit area (0.8 mm) |
| `POST_TOP` | Post height. Together with the foam it sets the clamp on the board (-0.7 mm). |
| `INSERT_D` | Insert bore diameter (4.0 mm) |
| `RIB_X`, `RIB_T` | Fin positions and thickness |
| `WEDGE_SCREW_X`, `STAND_SCREW_U` | Where the stand screws sit |
| `JACK_*`, `HOUSING_*` | USB-C jack and wiring void |

## Board data

All dimensions come from Elecrow's STEP and Eagle files for the 7" board (V1.3 and V2.0 outlines are identical). The board is 176.9 x 104.0 mm, the glass is 164.9 x 100 mm, and the M3 holes are at +-85.45 / +-49.0 mm.

Elecrow's STEP has the LCD module upside-down compared with the real board. The flex tail is at the top in the STEP and at the bottom on the real unit. `ACTIVE_U` is corrected for that from photos of the real board.

## Known limits

- The bezel window follows the lit area, which sits off-centre in the glass. The left and right case borders therefore measure about 14 mm and 16 mm. That was measured on the printed shell and matches the model.
- Nothing locates the board sideways or up and down. It can float about 1.25 mm sideways and about 3 mm vertically, so the window margins can shift slightly. Locating pins on the posts would fix this and need a cover reprint. They were not added.
- The camera variant of the board does not fit. The camera module sticks out 16.8 mm below the bottom edge.

## Revision history

| Date | Change |
|---|---|
| 2026-12-03 | First 7" design, scaled from the 10.1" clamshell |
| 2026-12-03 | Fins moved in and reduced to two, logo added to the stand base, void ceiling chamfered, board posts lowered to -0.7 mm |
| 2026-12-03 | Stand screws moved up into the gaps between the tall board parts so a driver can reach them |
| 2026-12-10 | Bezel window moved about 4.3 mm after a fit test on the real board |
