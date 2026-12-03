"""Compile Model B and verify the initial four-bar geometry/constraint."""

import sys
from pathlib import Path

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import A, MODEL_PATH, RHO  # noqa: E402


def point_on_body(model, data, body_name: str, local_x: float) -> np.ndarray:
    body_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, body_name)
    rotation = data.xmat[body_id].reshape(3, 3)
    return data.xpos[body_id] + rotation @ np.array([local_x, 0.0, 0.0])


def main() -> None:
    model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
    data = mujoco.MjData(model)
    data.ctrl[0] = 0.0
    mujoco.mj_forward(model, data)

    o1 = np.array([0.0, 0.0, 0.0])
    o2 = np.array([2 * A, 0.0, 0.0])
    b = point_on_body(model, data, "crank", A)
    c_coupler = point_on_body(model, data, "coupler", 2.5 * A)
    c_rocker = point_on_body(model, data, "rocker", 2.5 * A)
    p = point_on_body(model, data, "coupler", 5 * A)

    print(f"MuJoCo version: {mujoco.__version__}")
    print(f"nq={model.nq}, nv={model.nv}, nu={model.nu}, neq={model.neq}")
    print(f"Crank mass: {RHO * A:.6f} kg")
    print(f"Coupler mass: {RHO * 5 * A:.6f} kg")
    print(f"Rocker mass: {RHO * 2.5 * A:.6f} kg")
    print(f"B: {b}")
    print(f"C from coupler: {c_coupler}")
    print(f"C from rocker:  {c_rocker}")
    print(f"Initial loop closure residual: {np.linalg.norm(c_coupler-c_rocker):.3e} m")
    print(f"P: {p}")

    expected_c = np.array([1.5 * A, np.sqrt(6) * A, 0.0])
    expected_p = np.array([2 * A, 2 * np.sqrt(6) * A, 0.0])
    assert np.allclose(b, [A, 0, 0], atol=1e-9), "Crank endpoint B is misplaced"
    assert np.allclose(c_coupler, expected_c, atol=1e-8), "Coupler midpoint C is misplaced"
    assert np.allclose(c_rocker, expected_c, atol=1e-8), "Rocker endpoint C is misplaced"
    assert np.allclose(p, expected_p, atol=1e-8), "Coupler endpoint P is misplaced"
    assert np.linalg.norm(c_coupler-c_rocker) < 1e-8, "Initial loop is not closed"
    print("PASS: model compiles and initial geometry closes to tolerance.")


if __name__ == "__main__":
    main()
