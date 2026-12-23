# Assembly Guide

How to assemble the levitator, from printed parts to a flying spool.
See [`BOM.md`](BOM.md) for the parts list. Portuguese version of the project
documentation: [README.pt-BR.md](../README.pt-BR.md).

![Assembled levitator](media/levitador_em_voo.jpg)

## 1. Printing

- Layer height 0.2 mm, no supports, for all parts.
- **Spool (`carretel`)**: prints in two halves with 100% infill (it must be
  heavy enough to levitate at ~10 g); glue the halves with CA glue.
- **Sensor lid (`tampa_sensor`)**: the plain STL prints in one color; the
  3MF version prints logo-down with the colors only in the first 4 layers
  (0.8 mm).
- **Ruler**: the `regua_a1/` pieces print lying down, in two overlapping
  halves (294 and 306 mm) on the diagonal of a 256 mm bed, plus the foot.
  The old `regua.stl` prints standing up on a 180 mm bed.
- **Cable duct (`eletroduto`)**: all segments print side by side; each one is
  at most 175 mm long.

## 2. Mechanical assembly

1. **Blower into the case**: the blower sits inside `corpo`; bolt the nozzle
   (`bocal`) flange to the blower with the blower's own four screws (holes
   Ø3.4 at ±50 mm from the center). The nozzle is the flow rectifier: its
   funnel turns the rectangular outlet flow into a centered round flow.
2. **Paper restriction**: a paper towel sheet with one central hole (made by
   hand) goes under the nozzle, between the blower outlet and the nozzle
   flange. It restricts the airflow; the firmware's default parameters were
   measured with it in place.
3. **Grid**: press-fit `grade` into the case's 100 × 100 mm front window
   (blower protection).
4. **Case lid and pins**: put `tampa_case` on the case; pass the four `pino`
   through the Ø7.6 corner-column holes and lock them with the four `clipe`.
5. **Tube**: insert the acrylic tube (Ø50 mm outer) into the nozzle socket
   (Ø50.4 mm inner, ~20 mm deep).
6. **Sensor**: fix the VL53L0X module to the `suporte_sensor` floor with the
   two M3 screws and nuts (the hexagonal nut traps are in the floor); put the
   support on top of the tube.
7. **Sensor lid**: the lid is a bayonet — align it, push until it seats, and
   turn ~20° counter-clockwise (seen from above) to lock. To remove, turn
   clockwise and lift.
8. **Cable duct**: snap the `eletroduto` segments together and route the
   sensor wires from the support down to the case.
9. **Ruler**: stand it next to the tube. Zero is 17 mm above the tube base,
   which is where the spool's center sits when it rests on the nozzle funnel
   (the same "Posicao" the firmware reports).

## 3. Wiring

Power the blower from the 12 V / 5 A supply and the ESP32-C3 from USB;
**join the two grounds**.

![Wiring diagram](wiring_diagram.svg)

*Wiring diagram — [PDF](wiring_diagram.pdf) for printing.*

| From | To | Note |
|---|---|---|
| Blower red wire | +12 V (supply) | Via perfboard/terminals |
| Blower black wire | GND | Common with the ESP32 |
| Blower blue wire | ESP32-C3 GPIO10 | PWM, 25 kHz |
| Blower yellow wire | — | Tachometer, unused |
| VL53L0X VIN | ESP32-C3 3V3 | The module's I2C pull-ups then go to 3.3 V, safe for the ESP32-C3 (not 5 V tolerant) |
| VL53L0X GND | GND | |
| VL53L0X SDA | ESP32-C3 GPIO8 | I2C |
| VL53L0X SCL | ESP32-C3 GPIO9 | I2C |

The blower PWM is driven directly from the GPIO (`PWM_INVERTIDO = 0` in the
firmware); set it to 1 only if the PWM passes through an inverting transistor.

## 4. Firmware

1. Arduino IDE: board **"ESP32C3 Dev Module"** with **USB CDC On Boot:
   Enabled** (ESP32 core 3.x).
2. Install the libraries **VL53L0X (Pololu)** and **NimBLE-Arduino 2.x**.
3. Open `firmware/levitador_uso_ble/levitador_uso_ble.ino` and upload.
4. Serial Monitor at 115200 baud, or Bluetooth LE: device **`Levitador`**
   (app Serial Bluetooth Terminal).

Main commands: a number sets the setpoint in cm above rest (`25`), `0` turns
the blower off, `modo 7` selects the full control (default), `pwm 40` is a
manual PWM, `auto` returns to control, `csv 1` enables CSV recording. The
full list is in the `.ino` header.

## 5. Calibration and tests

- **Sensor calibration**: measure real distances with a tape measure at
  several points inside the tube; fill a spreadsheet with the columns
  `distancia medida (mm)` and `distancia real (mm)`; run
  `python analise/regressao_sensor.py` and paste the cubic coefficients into
  `CAL_C0`...`CAL_C3` in the firmware.
- **Equilibrium feedforward (`ueq`)**: adapts automatically in flight and is
  saved to flash; set it manually with `ueq <value>` if needed.
- The default control parameters assume **spool v1 with the paper in place**.
- **First flight**: `modo 7` and a setpoint of `25`. At the bottom the spool
  sticks to the rectifier; the firmware ramps the PWM until it releases
  (takeoff). In closed loop the steady-state error stays below 0.31% of the
  range; record runs with `csv 1`.
- **Safety**: the blower is cut if the spool comes within 50 mm of the sensor;
  control resumes once it has fallen below 200 mm. If the sensor stops answering
  for 300 ms, the PWM drops to 90% of the equilibrium value and the spool comes
  down slowly. A task watchdog restarts the firmware if the program itself locks
  up.