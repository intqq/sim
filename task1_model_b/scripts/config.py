"""Shared, explicitly provisional baseline parameters for Model B."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "model" / "model_b.xml"
CSV_DIR = PROJECT_ROOT / "results" / "csv"
PLOT_DIR = PROJECT_ROOT / "results" / "plots"

# These are chosen baseline assumptions, not instructor-provided variant values.
A = 0.1                  # m
RHO = 1.0                # kg/m
OMEGA = 1.0              # rad/s
VELOCITY_GAIN = 10.0     # N m s/rad
T_END = 10.0             # s

TIME_STEPS = (1e-4, 5e-4, 1e-3, 1e-2, 5e-2)
REFERENCE_DT = 1e-4
REFERENCE_CHECK_DT = 5e-5
INTEGRATORS = ("Euler", "RK4", "implicit", "implicitfast")

# MuJoCo geometry: C is the midpoint of BP; P is the far coupler endpoint.
COUPLER_HALF = 2.5 * A
COUPLER_LENGTH = 5.0 * A
ROCKER_LENGTH = 2.5 * A
CRANK_LENGTH = A
GROUND_LENGTH = 2.0 * A
