# config.py
import os

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def _resolve_model_path(rel_subpath: str) -> str:
    """Resolve weights from repo-root models/ while preserving legacy local model/ paths."""
    legacy_path = os.path.join("model", *rel_subpath.split("/"))
    if os.path.exists(legacy_path):
        return legacy_path
    return os.path.normpath(os.path.join(_BASE_DIR, "..", "models", *rel_subpath.split("/")))

# MODEL_PATH      = _resolve_model_path("model1(y5s)/weights/best.pt")
# MODEL_PATH      = _resolve_model_path("model2(y5s)/yolov5s_best.pt")
MODEL_PATH      = _resolve_model_path("model3(y5m)/yolov5m_best.pt")
# MODEL_PATH      = _resolve_model_path("model4(y5l)/yolov5l_best.pt")
# MODEL_PATH      = _resolve_model_path("model5(y5x)/yolov5x_best.pt")
CONFIDENCE      = 0.23
IMGSZ           = 640
CENTER_BOX_SIZE = 15 #30
CHEST_Y_FACTOR  = 0.25    # aim 30% down from top of bbox

# ─── Serial settings ───────────────────────────────
# set SERIAL_PORT to whatever your ESP32 enumerates as:
SERIAL_PORT     = 'COM5'
SERIAL_BAUD     = 115200

# ------------------------------------------------------
# Flip these to match your wiring / wheel orientation:
FL_DIR = +1
FR_DIR = -1
BL_DIR = -1
BR_DIR = +1

# Your PID gains…

# X-axis (ยังดีอยู่)
KP_X = 0.18
KI_X = 0.5
KD_X = 15.0

KP_Y = 0.13
KI_Y = 0.3
KD_Y = 7.0


# KP_X = 0.15; KI_X = 0.002; KD_X = 60 #deadzone at 140
# KP_Y = 0.05; KI_Y = 0.03; KD_Y = 22
# KP_X = 0.2; KI_X = 6; KD_X = 2.1 #deadzone at 135 65cm/360 
# KP_Y = 0.15; KI_Y = 6; KD_Y = 2.5 

MAX_WHEEL_PERCENT = 100
