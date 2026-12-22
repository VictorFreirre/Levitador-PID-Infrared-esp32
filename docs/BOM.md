# Bill of Materials (BOM)

## 3D-printed parts

| Part | Qty | File | Notes |
|---|---|---|---|
| Blower case (`corpo`) | 1 | `cad/levitador/stl/corpo.stl` | PETG |
| Case lid (`tampa_case`) | 1 | `cad/levitador/stl/tampa_case.stl` | PETG |
| Nozzle / flow rectifier (`bocal`) | 1 | `cad/levitador/stl/bocal.stl` | PLA; adapts the blower's rectangular outlet to the Ø50 mm tube |
| Blower protection grid (`grade`) | 1 | `cad/levitador/stl/grade.stl` | Press-fit into the case's 100 × 100 mm front window |
| Sensor support (`suporte_sensor`) | 1 | `cad/levitador/stl/suporte_sensor.stl` | Holds the VL53L0X on top of the tube |
| Sensor lid (`tampa_sensor`) | 1 | `cad/levitador/stl/tampa_sensor.stl` | Plain version; `tampa_sensor.3mf` is the same lid in 3 colors with the logo |
| Spool (`carretel`) | 1 (2 halves) | `cad/carretel/carretel.stl` | PLA, 100% infill, halves glued with CA glue; 10.14 g |
| Case fixing pin (`pino`) | 4 | `cad/levitador/stl/pino.stl` | Passes through the case corner columns |
| Pin locking clip (`clipe`) | 4 | `cad/levitador/stl/clipe.stl` | Locks the pins |
| Cable duct (`eletroduto`) | 1 set | `cad/levitador/stl/eletroduto.stl` | Snap-fit segments, each at most 175 mm long |
| Ruler 0–50 cm (optional) | 1 | `cad/levitador/stl/regua.stl` or `cad/levitador/stl/regua_a1/` | A1 version prints lying down on a 256 mm bed |
| Student Branch logo (optional, decorative) | 1 | `cad/logo/` | IEEE UFPR Student Branch; not part of the functional design |

The project report used PETG for the base and top pieces and PLA for the flow
rectifier (nozzle) and the spool; the material of the remaining parts is not
specified there — PLA works for all of them.

## Purchased parts

| Item | Qty | Notes |
|---|---|---|
| ESP32-C3 Dev Module board | 1 | Generic board |
| VL53L0X time-of-flight sensor (Pololu) | 1 | I2C |
| Delta BFB1012EH blower, 12 V, 4-wire (PWM) | 1 | Max 2.94 A; tach wire unused |
| Acrylic tube, Ø50 mm outer (46 mm inner) × 500 mm | 1 | Fits the nozzle socket with 0.4 mm clearance |
| 12 V / 5 A power supply (P4 plug) | 1 | Powers the blower |
| M3 screw + M3 nut | 2 of each | Fixes the VL53L0X module to the support (hexagonal nut traps in the support floor) |
| Perfboard + connection cables | — | Power distribution and wiring |
| USB cable | 1 | Powers and programs the ESP32-C3 |
| Paper towel sheet | 1 | One central hole made by hand; airflow restriction under the nozzle |
| CA glue (cyanoacrylate) | — | Glues the spool halves |

## Tools

- 3D printer (FDM). The ruler pieces need a 256 mm bed (Bambu Lab A1); every other part fits a 180 mm bed.
- Soldering iron (optional, for the perfboard).
- Tape measure (sensor calibration).