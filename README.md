# MechAim-CV (Software-Only) — YOLOv5 Windows Aim Assistant

Software-only Windows refactoring of **MechAim-CV**, replacing the ESP32 Mecanum hardware stage with perspective-correct `win32api` relative mouse actuation and automated **PyInstaller** standalone `.exe` builds via GitHub Actions.

Tested in **KovaaK's Aim Trainer** (`103°` FOV, `800 DPI`, `33 cm/360°`).

> **Looking for the physical Mecanum robot + ESP32 firmware?** Switch to the [`main`](https://github.com/mudmini009/MechAim-CV/tree/main) branch.

---

## Architecture & Key Capabilities

- **Target Detection (`detect.py`):** Loads custom-trained `YOLOv5m` (`models/model3(y5m)/yolov5m_best.pt`, `imgsz = 640`, `conf = 0.23`), including PyInstaller `Path.stat` / `PosixPath` monkeypatches for standalone Windows freezing.
- **Perspective-Correct Mouse Mapping (`mouse_mover.py`):** Converts pixel error `(dx, dy)` into angular offset using horizontal FOV (`focal = screen_width / (2 * tan(FOV / 2))`) and translates angle into raw sensor counts (`COUNTS_PER_360 = CM_PER_360 * MOUSE_DPI / 2.54`) to avoid edge overshoot.
- **Operating Modes (`control.py`, `clicker.py`):**
  - `X` — **Mode 0 (Idle):** Detection/HUD active without mouse actuation.
  - `C` — **Mode 1 (Track + Hold):** Aims continuously and holds left-click while overlapping the `15 × 15 px` center box (`on_target`).
  - `V` — **Mode 2 (Flick + Pulse):** Aims and triggers `70 ms` pulse-clicks (`142 ms` cycle) while `on_target`.
  - `F9` — **Pause / Resume** edge toggle (`_PauseToggle`).
  - `Z` — **Quit**, render Matplotlib `(mode, dx, dy)` plots, and save `aimbot_log.csv`.
- **On-Screen Telemetry (`annotator.py`):** Renders current mode, pause state, `(dx, dy)` pixel error, `on_target` indicator, and hotkey legend.

---

## Project Structure

```text
MechAim-CV (software-only)/
├── .github/workflows/
│   └── build_exe.yml          # GitHub Actions CI building VirtualAimbot.exe (CUDA 12.1)
├── Code_Program/
│   ├── main.py                # Entry point & capture/inference/actuation loop
│   ├── config.py              # Model resolution (_MEIPASS & local), DPI, cm/360, FOV, deadzone
│   ├── capture.py             # Window picker & MSS screen capture generator
│   ├── detect.py              # YOLOv5 loader (with PyInstaller stat patch) & inference
│   ├── annotator.py           # Chest target selection, error computation & OpenCV HUD
│   ├── mouse_mover.py         # Perspective-correct pixel-to-count conversion (win32api)
│   ├── clicker.py             # Hold-click & pulse-click logic (win32api)
│   ├── control.py             # Hotkeys & pause state machine
│   ├── distance.py            # Screen center & angular distance utilities
│   ├── logger.py              # Per-frame CSV logging (aimbot_log.csv)
│   └── plotter.py             # Post-session Matplotlib diagnostics
├── models/
│   └── model3(y5m)/yolov5m_best.pt  # Default bundled YOLOv5m weights
├── archive/                   # Archived hardware robot source, CAD, V100 evals & docs
└── requirements.txt           # Windows/CUDA runtime & PyInstaller dependencies
```

---

## Quick Start

### Option A — Prebuilt Windows Executable (GitHub Actions)

1. Open [**Actions → Build Windows EXE**](https://github.com/mudmini009/MechAim-CV/actions/workflows/build_exe.yml).
2. Select the latest completed run on `software-only`.
3. Download the **`VirtualAimbot`** artifact, extract, and launch `VirtualAimbot.exe`.

### Option B — Run from Source (Windows)

```bash
conda create -n aimbot python=3.10 -y
conda activate aimbot

pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt

cd Code_Program
python main.py
```

---

## Configuration (`Code_Program/config.py`)

```python
CONFIDENCE     = 0.23      # YOLO confidence threshold
IMGSZ          = 640       # Inference input resolution
CHEST_Y_FACTOR = 0.25      # Aim 25% down from bounding-box top

MOUSE_DPI      = 800       # Physical mouse DPI
CM_PER_360     = 33.0      # Centimeters per full 360° turn
GAME_FOV       = 103.0     # Horizontal FOV (degrees)
AIM_SPEED      = 1.0       # Gain multiplier (1.0 = full step, <1.0 = smoothed)
PIXEL_DEADZONE = 5         # Deadzone threshold (px)
```

---

## Origin & Credits

Refactored from the hardware Mecanum-wheeled robot originally engineered for **FRA361 — Open Topics** at the **Institute of Field Robotics (FIBO), KMUTT** (preserved on the [`main`](https://github.com/mudmini009/MechAim-CV/tree/main) branch and in `archive/`).

**Lead Engineer:** Pollapaat Suttimala
