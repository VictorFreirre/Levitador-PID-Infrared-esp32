# Levitator PID: Infrared + ESP32

Code and data of a course project (TE331, Electronic Instrumentation, UFPR): a 3D-printed spool levitates inside an acrylic tube. Its height is measured by an infrared time-of-flight laser sensor (VL53L0X), and a Delta BFB1012EH blower, driven by PWM from an ESP32-C3, keeps it suspended.

The final control combines PID, Smith predictor, equilibrium and trajectory feedforward, overdrive and integrator reset. In closed loop, at setpoints of 15 and 33 cm (30% and 70% of the range), the steady-state error stayed below 0.31% of the range and the overshoot between 1.8% and 7.0%.

![Levitator in flight](docs/media/levitador_em_voo.jpg)

[Watch the video](docs/media/levitador_em_voo.mp4) of it levitating.

Authors: Victor Lima Freire and Matheus Freitas dos Santos (Electrical Engineering, UFPR). The ESP32-C3 program, the simulations and the analysis scripts were developed with the aid of Claude Code (Anthropic).

Versão em português: [README.pt-BR.md](README.pt-BR.md).

## Structure

| Folder | Contents |
|---|---|
| `firmware/levitador_uso_ble/` | Final ESP32-C3 program, used in all tests (modes 1 to 7, from P to full control). Open in the Arduino IDE. |
| `simulacao/wokwi_v2/` | Wokwi simulation with the spool, the blower identified on the bench and the same control as the firmware. To run: new ESP32-C3 project on wokwi.com, paste the `.ino` and start; the serial output is CSV. |
| `simulacao/wokwi_v1/` | First Wokwi simulation version (disc and simple PID), made before the assembly. |
| `simulacao/cfd/` | CFD domain geometry generation (tube with the spool), SimScale results and the force-vs-air-speed fit. |
| `analise/` | Python scripts to record tests over serial, generate the report metrics and figures, and the polynomial regression for sensor calibration. |
| `cad/` | 3D models of the levitator: ready-to-print STL/3MF (blower case and its lid, nozzle, grid, sensor support and lid, cable duct, ruler, pins and clips, IEEE UFPR Student Branch logo, spool) **and the parametric FreeCAD models (`.FCStd`), with the scripts that generate them in `cad/scripts/`**. See `cad/README.md`. |
| `dados/` | CSVs of the tests used in the report (columns: time in ms, setpoint, position in cm, PWM in %). |
| `docs/` | Bill of materials ([`BOM.md`](docs/BOM.md)), assembly guide ([`ASSEMBLY_GUIDE.md`](docs/ASSEMBLY_GUIDE.md)), wiring diagram ([`wiring_diagram.svg`](docs/wiring_diagram.svg) / [PDF](docs/wiring_diagram.pdf)) and photo/video of the assembly (`media/`). |
| `LICENSES/` | Full texts of the CERN-OHL-P v2 and CC BY 4.0 licenses. |

## Firmware commands (Serial Monitor, 115200 baud)

- number (e.g., `25`): setpoint in cm above rest (2 to 46); `0` turns the blower off;
- `modo 1` to `modo 7`: P, PI, PID, PID+Smith, +Overdrive, +Trajectory, Full (default);
- `pwm 40`: manual PWM in %; `auto` returns to control;
- `csv 1`: CSV output (`t_ms,setpoint,posicao,pwm`) to record tests;
- the full command list is in the `.ino` header. The monitor line shows `Setpoint`, `Posicao`, `PWM` and the active control name.

The main commands also work over Bluetooth LE (device name `Levitador`, app Serial Bluetooth Terminal): number, `0`, `sp X`, `auto` and `modo`.

Libraries: VL53L0X (Pololu) and NimBLE-Arduino 2.x. Board "ESP32C3 Dev Module", with USB CDC On Boot.

## How to generate the figures

The scripts run from the repository root and write the figures to `relatorio/figuras/`:

```
pip install numpy matplotlib pandas pyserial
mkdir relatorio\figuras
python analise/figuras_relatorio.py
python analise/figura_zoom_serialplot.py
```

## Licenses

This repository has three licenses, each covering one kind of content:

| Content | License | Text |
|---|---|---|
| Software (`firmware/`, `simulacao/`, `analise/`) | MIT | [`LICENSE`](LICENSE) |
| Hardware design (`cad/`: STL/3MF and FreeCAD models) | CERN-OHL-P v2 (permissive) | [`LICENSES/CERN-OHL-P-v2.txt`](LICENSES/CERN-OHL-P-v2.txt) |
| Documentation (READMEs, assembly guide, BOM, images) | CC BY 4.0 | [`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt) |

CERN-OHL-P v2 is permissive: the hardware design can be used, modified and distributed, with or without commercial purposes, keeping the copyright and license notices. The documentation can be shared and adapted with credit to the author.

The parts with the IEEE UFPR Student Branch logo (`cad/logo/`, `tampa_sensor_amarelo/branco.stl`, `tampa_sensor.3mf`, `regua_a1/`) are decorative and are out of scope: the logo is a trademark of the Student Branch, and the parametric files (`cad/scripts/`) cover only the functional parts of the levitator.

Part of the code was developed with the aid of Claude Code (Anthropic).