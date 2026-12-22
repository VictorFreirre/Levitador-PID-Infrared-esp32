# 3D models

All printed parts of the levitator, ready to print.

Besides the STLs, the [`scripts/`](scripts/) folder has the **parametric
FreeCAD models** (`.FCStd`) of the parts and the Python scripts that generate
them — spool, pin, clip, case lid, nozzle, case, grid, sensor support and
sensor lid — all verified against the original STLs (volume and profiles).

![Complete assembly](levitador/montagem.png)

## `levitador/stl/`: levitator structure

| File | Part |
|---|---|
| `corpo.stl` | Blower case body (with floor and window for the grid) |
| `tampa_case.stl` | Case lid, with the blower outlet hole |
| `bocal.stl` | Nozzle / flow rectifier (rectangular blower outlet → Ø50 mm tube) |
| `grade.stl` | Hexagonal front grid (press-fit) |
| `suporte_sensor.stl` | VL53L0X sensor support on top of the tube |
| `tampa_sensor.3mf` | Sensor support lid, with the Student Branch logo in 3 colors (see below) |
| `tampa_sensor.stl`, `tampa_sensor_branco.stl`, `tampa_sensor_amarelo.stl` | The same lid in STL: blue body, white logo and yellow logo |
| `pino.stl` | Case fixing pin (print 4) |
| `clip.stl` | Pin locking clip (print 4); the FreeCAD model of it is saved as `clipe.FCStd` in the same folder |
| `eletroduto.stl` | Cable duct for the sensor wires, in snap-fit segments (all segments side by side; each at most 175 mm long) |
| `regua.stl` | Old ruler, in 4 segments printed standing up (180 mm bed). Replaced by the ruler below |
| `marcas_regua.stl` | Lines and numbers of the old ruler, to glue into the recesses |

Purchased parts: Delta BFB1012EH (9733) blower, Ø50 mm × 500 mm acrylic tube,
VL53L0X sensor and 2 M3 screws with nuts.

### Sensor lid with the logo

![Sensor lid with the Student Branch logo](levitador/tampa_sensor.png)

Fits the same `suporte_sensor.stl` (the support did not change), with a
3-claw bayonet lock:

1. Align the 3 white triangles on the rim with the 3 slots on the cup rim.
2. Push until the lid seats.
3. Turn counter-clockwise (seen from above), about 20°, until it stops.

To remove, turn clockwise and lift.

What changed compared to the previous lid:

- **Looser skirt:** 0.2 mm per side. It used to be 0.075 mm, too tight for FDM.
- **Claws tighter in the channel:** 0.1 mm clearance in height. It used to be 0.5 mm, which left the lid loose.
- **Ring-shaped skirt:** the center is free for the wires.
- **Ribbed rim:** easy to turn with the fingers.

Print it logo-down on the bed, no supports, 0.2 mm layers. The colors stay in
the first 4 layers only (0.8 mm). In `tampa_sensor.3mf`, use blue in slot 1,
white in 2 and yellow in 3.

## `levitador/stl/regua_a1/`: 0–50 cm ruler for a 256 mm printer (Bambu Lab A1)

![Ruler pieces on the A1 bed](levitador/regua_impressao.png)

The ruler prints **lying down**, in 2 pieces (294 and 306 mm) on the bed
diagonal, plus a foot. The numbers come **on the ruler itself**, with the AMS,
nothing to glue.

- **Numbers embedded in both faces:** the marks occupy only the first and the
  last 3 layers (0.6 mm). The color change happens in ~6 layers, not through
  the whole ruler, so it wastes little purge and prints fast.
- **No supports:** the joint is half-thickness (each piece keeps, at the tip,
  only the half that sits on the bed). The pieces overlap by 30 mm and are
  locked by 2 pins of 1.75 mm filament (or M2 screws): press-fit, pass the
  filament through the holes and cut flush.
- **Separate foot:** fits the bottom tip of the ruler and rests on the nozzle
  flange, next to the tube.
- **Zero at the spool's center at rest:** the ruler reads the same "Posicao"
  as the firmware (spool center, in cm above rest). At rest the spool rests
  on the flow rectifier at the tube base, so 0 cm is 17 mm above the tube
  base (half the spool height).

| File | Use |
|---|---|
| `regua_1.3mf`, `regua_2.3mf` | **Recommended.** Open directly in Bambu Studio: each is one object with 2 parts, body in filament 1 and numbers in filament 2. Use white in slot 1 and yellow in 2, like the assembly (or any high-contrast pair). The "invalid configuration" warning is normal: it only loads the geometry and uses your printer's profiles. |
| `regua_N_corpo.stl` + `regua_N_marcas.stl` | The same pieces in STL. Import both **together**, answer "yes" to load as one multi-part object and choose white for the body and yellow for the marks. |
| `regua_base.stl` | Foot, printed standing up, in a single color (blue in the assembly), with the opening facing up. |

Use 0.2 mm layers and no supports. The pieces already come rotated 45° and
centered on the bed. `ferramentas/stl_para_3mf.py` generates the 3MFs from the
STLs.

## `logo/`: IEEE UFPR Student Branch logo

Round plate Ø100 × 3 mm, glued to the case face opposite the grid, centered.

| File | Use |
|---|---|
| `logo_ramo_ieee_ufpr.3mf` | Bambu Studio project, already with the 3 colors (white `#F3F3F3`, yellow `#FDD215` and blue `#0F629C`). |
| `logo_branco.stl`, `logo_amarelo.stl`, `logo_azul.stl` | One part per color, centered at the same point. Import the 3 together as one multi-part object. |

## `carretel/`: the levitating object

Two disks joined by a hollow shaft. It works as a piston, and the top disk is
flat so the sensor measures better. Prints in two halves, no supports, with
100% infill; the halves are glued with CA glue.

| File | Version |
|---|---|
| `carretel.stl` | v1: used in the report tests and in the CFD simulations |

## License

The design files in this folder (STL, 3MF and `.FCStd`) are licensed under the
CERN-OHL-P v2 (permissive), see
[`LICENSES/CERN-OHL-P-v2.txt`](../LICENSES/CERN-OHL-P-v2.txt) in the
repository root. The decorative parts with the IEEE UFPR Student Branch logo
(`logo/`, `regua_a1/`, colored sensor lids) are not part of the open design —
the logo is a trademark of the Student Branch.
