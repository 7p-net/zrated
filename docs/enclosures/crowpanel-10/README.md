# Z-Rated 10.1" enclosure and stand

The original clamshell case and stand for the Elecrow CrowPanel Advanced 10.1" (ESP32-P4, 1024x600). The 7" design in `../crowpanel-7/` was scaled from this one.

<img width="800" alt="Assembled case and stand, seen from the front" src="images/assembled.png" />

## Files

| File | Purpose |
|---|---|
| `stl/z-rated-v3_shell.stl` | Front shell with the bezel |
| `stl/z-rated-v3_cover.stl` | Back cover |
| `stl/z-rated-v3_stand.stl` | Stand with the USB-C jack fin |
| `source/z_rated_v3.py` | Parametric source (CadQuery, Python). There is no SCAD file. |
| `images/` | Renders |

## Rebuild

```
pip install cadquery
python source/z_rated_v3.py      # writes the STLs to source/out/
```

The logo uses Poppins Bold. Without it CadQuery falls back to a default font.

## Status

This is the v3 clamshell. It was printed and fitted, and the fixes that came out of that print are in these files: heat-insert bores, a trimmed stand front, and the USB-C jack in a hollow left fin. The 7" files contain later changes (two fins, logo on the stand base, stand screws moved for driver access) that are not back-ported here. The stand's top-surface rippling seen on the print came from low infill, so use higher infill on the stand.
