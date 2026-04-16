"""
Central configuration for Smart Traffic Signal Control System.
All modules import paths and settings from here.
"""
import os
import sys


def _is_git_lfs_pointer(file_path: str) -> bool:
    """Detect whether a file is a Git LFS pointer instead of real binary content."""
    if not os.path.exists(file_path):
        return False
    try:
        with open(file_path, "rb") as f:
            header = f.read(200)
        return header.startswith(b"version https://git-lfs.github.com/spec/v1")
    except OSError:
        return False

# ── SUMO Configuration ──────────────────────────────────
# Prefer pip-installed eclipse-sumo, fall back to SUMO_HOME env var
sumo_candidates = [
    os.path.join(
        sys.prefix,
        "lib",
        f"python{sys.version_info.major}.{sys.version_info.minor}",
        "site-packages",
        "sumo",
    ),  # Typical Linux/macOS layout
    os.path.join(sys.prefix, "Lib", "site-packages", "sumo"),  # Typical Windows layout
    os.path.join(sys.prefix, "lib", "site-packages", "sumo"),  # Some Windows installs
]

PIP_SUMO = next((path for path in sumo_candidates if os.path.exists(path)), None)

if PIP_SUMO:
    SUMO_HOME = PIP_SUMO
elif "SUMO_HOME" in os.environ:
    SUMO_HOME = os.environ["SUMO_HOME"]
else:
    sys.exit("ERROR: SUMO not found. Run: pip install eclipse-sumo")

os.environ["SUMO_HOME"] = SUMO_HOME

SUMO_BIN = os.path.join(SUMO_HOME, "bin", "sumo")
SUMO_GUI_BIN = os.path.join(SUMO_HOME, "bin", "sumo-gui")
SUMO_TOOLS = os.path.join(SUMO_HOME, "tools")

# Add SUMO tools to Python path (for traci, sumolib)
if SUMO_TOOLS not in sys.path:
    sys.path.insert(0, SUMO_TOOLS)

# ── Project Paths ────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
SIMULATION_DIR = os.path.join(PROJECT_ROOT, "simulation_module")
VISION_DIR = os.path.join(PROJECT_ROOT, "vision_module")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DASHBOARD_DIR = os.path.join(PROJECT_ROOT, "dashboard")
RESULTS_FILE = os.path.join(PROJECT_ROOT, "results.json")

# ── Simulation Config ────────────────────────────────────
SIM_CONFIG = os.path.join(SIMULATION_DIR, "osm.sumocfg")
SIM_DURATION = 2000  # seconds

# ── Vision Config ────────────────────────────────────────
live_cam = os.environ.get("LIVE_CAM_URL")
if live_cam:
    # If the user passes '0', parse it as an integer for the local webcam.
    VIDEO_PATH = int(live_cam) if live_cam.isdigit() else live_cam
else:
    VIDEO_PATH = os.path.join(DATA_DIR, "traffic.mp4")

YOLO_MODEL = os.path.join(VISION_DIR, "yolov8n.pt")
# If the local weight file is a Git LFS pointer, fall back to Ultralytics auto-download.
if _is_git_lfs_pointer(YOLO_MODEL):
    YOLO_MODEL = "yolov8n.pt"

DETECTION_CLASSES = [2, 5, 7]  # car, bus, truck
VISION_API_PORT = 8000

# ── Dashboard Config ─────────────────────────────────────
DASHBOARD_PORT = 8501

# ── Emission Factor (kg CO2 per idle-second per vehicle) ─
# Average passenger car: ~2.3 kg CO2/liter, ~0.8 L/hr idle = ~0.00051 kg/s
EMISSION_FACTOR = 0.00051
