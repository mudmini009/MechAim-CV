# MechAim-CV — Hardware-Based Physical Aimbot

A closed-loop robotic mouse-actuation system combining real-time **YOLOv5** target detection, dual-axis **PID** control, **Mecanum inverse kinematics**, and an **ESP32** omnidirectional chassis that physically translates a wireless gaming mouse across the desk.

Built and evaluated in **KovaaK's Aim Trainer** as an end-to-end study in vision-guided motion control, PWM deadzone linearization, and hardware-in-the-loop tracking latency (`FRA361 — Open Topics`, FIBO, KMUTT).

> **Branches:**
> - [`main`](https://github.com/mudmini009/MechAim-CV/tree/main) — Complete **hardware robot** system (Python CV/PID/IK + ESP32 firmware + SolidWorks CAD + V100 evaluation).
> - [`software-only`](https://github.com/mudmini009/MechAim-CV/tree/software-only) — Refactored **software-only** Windows mouse controller (`win32api` + GitHub Actions PyInstaller `.exe` build).

---

## Demonstration

![Physical Mecanum Aimbot Tracking Showcase](./media/final_show_robot.gif)

*(Full-resolution recording available at [`media/final_show_robot.mp4`](./media/final_show_robot.mp4).)*

---

## System Architecture

```text
Window Capture (MSS) ──► YOLOv5m (640px) ──► Aim Point (dx, dy, 25% bbox chest)
                                                    │
                                        Deadzone (|e| < 10 px)
                                                    │
                                                    ▼
   ESP32 Firmware ◄── Serial (115200 baud) ◄── Dual-Axis PID ──► Mecanum IK (FL/FR/BL/BR %)
   (5 kHz PWM, LEDC)       "fl,fr,bl,br\n"     Kp/Ki/Kd gains     normalised [-100, +100]
         │
         ▼
   2× DRV8833 Drivers ──► 4× 1:48 Gear Motors + 48 mm Mecanum Wheels ──► Physical Mouse
```

1. **Screen Capture & Target Localization (`capture.py`, `detect.py`, `annotator.py`):**
   - Captures the selected game window via `mss` + `pygetwindow` and runs `yolov5` (`IMGSZ = 640`, `CONFIDENCE = 0.23`).
   - Selects the bounding box closest to screen center `(cx, cy)`, places the aim point `25%` down from the top edge (`CHEST_Y_FACTOR = 0.25`), and computes `(dx, dy)` pixel error plus overlap inside the `15 × 15 px` center box (`on_target`).
2. **Dual-Axis PID & Mecanum Inverse Kinematics (`pid.py`, `kinematics.py`, `wheel_control.py`):**
   - Applies a `10 px` deadzone, then computes translational velocities `(vx, vy)` with tuned gains (`KP_X = 0.18, KI_X = 0.5, KD_X = 15.0` and `KP_Y = 0.13, KI_Y = 0.3, KD_Y = 7.0`).
   - Projects `(vx, vy, ω = 0)` onto the four omni-wheels (`fl = vy + vx + ω`, `fr = vy - vx - ω`, `bl = vy - vx + ω`, `br = vy + vx - ω`), normalizes to `±100%`, applies motor polarity signs (`FL=+1, FR=-1, BL=-1, BR=+1`), and streams comma-separated percentages over USB Serial (`115200 baud`).
3. **ESP32 Motor Control & Deadzone Linearization (`Code_Program/esp32/src/main.cpp`):**
   - Runs 8 independent **5 kHz, 8-bit LEDC PWM** channels across two **DRV8833** dual H-bridge drivers at a `100 Hz` refresh loop (`delay(10)`).
   - Compensates static gearbox stiction via `percentToPwm()`, mapping `[1..100]%` directly into `[133..255]` PWM counts (`0` maps to `0`).
4. **Firing & Session Telemetry (`clicker.py`, `logger.py`, `plotter.py`):**
   - Mode `1` holds left-click while `on_target`; Mode `2` executes `70 ms` pulse-clicks (`142 ms` cycle). On exit (`Z`), plots `(mode, dx, dy)` time-series and saves `aimbot_log.csv`.

### Hardware & Pinout

| Subsystem | Component / Pin Assignment | Specification |
| :--- | :--- | :--- |
| **Controller** | ESP32 (38-pin, USB-C) | `115200 baud` UART, 8× LEDC PWM (`5 kHz`, 8-bit) |
| **Motor Drivers** | 2× DRV8833 Dual H-Bridge | `FL: GPIO 25/26`, `FR: GPIO 27/14`, `BL: GPIO 12/13`, `BR: GPIO 32/33` |
| **Drivetrain** | 4× 1:48 TT Gear Motors + 48 mm Mecanum Wheels | Custom PETG 3D-printed chassis (`CAD/`) |
| **Power** | 2× Sony VTC5A 18650 (2600 mAh) + XL4016E1 8A Buck | Regulated motor rail |

Full component pricing and sourcing links are documented in [`documentation/hardware_bom.xlsx`](./documentation/hardware_bom.xlsx).

---

## Model Evaluation & Benchmarks

Trained on custom KovaaK target datasets and validated on **Tesla V100-SXM2-32GB** (`v2i` validation set: **1,042 images**, **1,961 instances**, `imgsz = 640`, `conf = 0.001`, `iou = 0.6`):

| Model | Weights | Params | GFLOPs | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | V100 Inference |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **YOLOv5s** (`model2`) | `models/model2(y5s)/yolov5s_best.pt` | 7.01M | 15.8 | 0.885 | 0.652 | 0.789 | 0.380 | `2.0 ms` |
| **YOLOv5m** (`model3`, default) | `models/model3(y5m)/yolov5m_best.pt` | 20.85M | 47.9 | 0.843 | 0.602 | 0.748 | 0.312 | `4.7 ms` |
| **YOLOv5l** (`model4`) | `models/model4(y5l)/yolov5l_best.pt` | 46.11M | 107.6 | 0.821 | 0.681 | 0.761 | 0.256 | `8.2 ms` |
| **YOLOv5x** (`model5`*) | *omitted (>100 MB Git limit)* | 86.17M | 203.8 | 0.844 | 0.681 | 0.770 | 0.290 | `14.6 ms` |

- Baseline `model1(y5s)` (`v1i`, 100 epochs): peak **`mAP@0.5 = 0.944`**, final **`0.903`** (`P = 0.917`, `R = 0.841` — see [`models/model1(y5s)/results.png`](./models/model1%28y5s%29/results.png)).
- Offline clip evaluation (`research_testing/yolo_evaluation/model test.xlsx`, 10 s @ 12 fps): `120/120` frames detected on *Close Fast Colosseum* and *Close Fast Strafes*, `119/119` on *[N] CLS Click*, and `108/119` on *Cata IC Fast Strafes*.
- *Note:* `YOLOv5x` weights are excluded from Git tracking due to GitHub file size limits and higher latency (`14.6 ms` V100, `>30 ms` desktop) bottlenecking the physical PID loop.

---

## Repository Structure

```text
MechAim-CV/
├── CAD/                        # SolidWorks assembly, part files & STEP/IGES models
│   ├── Assembly.SLDASM         # Top-level chassis assembly
│   ├── draw part/              # Custom chassis, ESP32 mount & mouse lock parts
│   └── exist part/             # COTS CAD (Mecanum, DRV8833, TT motor, XL4016, 18650, mouse)
├── Code_Program/               # Runtime vision/control loop & ESP32 firmware
│   ├── main.py                 # Host loop (capture → YOLO → PID/IK → serial → click)
│   ├── config.py               # Model selector, PID gains, serial port & wheel polarity
│   ├── capture.py / detect.py  # Window selection (MSS) & YOLOv5 inference
│   ├── annotator.py / distance.py # Chest target point, pixel error & OpenCV HUD
│   ├── pid.py / kinematics.py / wheel_control.py # Dual-axis PID & Mecanum IK mixer
│   ├── serial_sender.py / clicker.py # 115200-baud UART stream & pynput firing modes
│   ├── logger.py / plotter.py  # CSV session logging & post-run Matplotlib charts
│   └── esp32/                  # PlatformIO firmware (5 kHz LEDC PWM + deadzone map)
├── models/                     # Trained YOLOv5 weights (.pt) & baseline metrics
├── model_evaluation/           # Training commands, loss curves & V100 validation logs
├── research_testing/           # Hardware unit tests, no-serial prototype & clip benchmarks
├── documentation/              # Final report, learning reflections, Presentation.pdf & BOM
├── media/                      # Robot tracking demo video (.mp4) & showcase (.gif)
├── archive/                    # Legacy logs, old draft reports & unused scripts
└── requirements.txt            # Python dependencies (PyTorch CUDA 12.1, YOLOv5, OpenCV)
```

---

## Setup & Usage

### 1. Prerequisites
- **Python 3.9–3.11** (tested with PyTorch 2.1 + CUDA 12.1 on RTX 3060)
- **PlatformIO** (to flash `Code_Program/esp32/`)
- **Hardware:** ESP32 (38-pin), 2× DRV8833, 4× TT motors + Mecanum wheels, or run without hardware (`SerialSender` automatically falls back to vision/logging-only mode if `SERIAL_PORT` is absent)

### 2. Flash ESP32 Firmware

```bash
cd Code_Program/esp32
pio run --target upload
```

Update `SERIAL_PORT` in [`Code_Program/config.py`](./Code_Program/config.py) (default `'COM5'`) to match your OS serial device.

### 3. Install Python Dependencies & Run

```bash
git clone https://github.com/mudmini009/MechAim-CV.git
cd MechAim-CV
pip install -r requirements.txt

cd Code_Program
python main.py
```

Select the target game window title when prompted.

### 4. Global Keyboard Controls

| Key | Mode / Action | Behavior |
| :--- | :--- | :--- |
| `X` | **Mode 0 — Idle** | Motors zeroed (`[0, 0, 0, 0]`), clicking disabled |
| `C` | **Mode 1 — Track + Hold** | Tracks target via chassis and holds left mouse button while `on_target` |
| `V` | **Mode 2 — Track + Pulse** | Tracks target via chassis and sends `70 ms` pulse-clicks while `on_target` |
| `Z` | **Quit** | Closes serial port, displays `(mode, dx, dy)` plots, writes `aimbot_log.csv` |

---

## Academic Context

Developed for **FRA361 — Open Topics** at the **Institute of Field Robotics (FIBO), King Mongkut's University of Technology Thonburi (KMUTT)**. Full design iterations, PWM deadzone characterization, and evaluation artifacts are in [`documentation/Presentation.pdf`](./documentation/Presentation.pdf) and [`documentation/6546_Pollapaat_FinalReport.pdf`](./documentation/6546_Pollapaat_FinalReport.pdf).

**Lead Engineer:** Pollapaat Suttimala
