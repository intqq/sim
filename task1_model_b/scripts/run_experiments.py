"""Run the Model B integrator/time-step matrix and save trajectories + metrics."""

import argparse
import sys
import time
from pathlib import Path

import mujoco
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (  # noqa: E402
    CSV_DIR, INTEGRATORS, MODEL_PATH, OMEGA, REFERENCE_CHECK_DT,
    REFERENCE_DT, T_END, TIME_STEPS, VELOCITY_GAIN,
)

INTEGRATOR_ENUM = {
    "Euler": mujoco.mjtIntegrator.mjINT_EULER,
    "RK4": mujoco.mjtIntegrator.mjINT_RK4,
    "implicit": mujoco.mjtIntegrator.mjINT_IMPLICIT,
    "implicitfast": mujoco.mjtIntegrator.mjINT_IMPLICITFAST,
}


def body_point(model, data, body_name: str, local_x: float) -> np.ndarray:
    bid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, body_name)
    return data.xpos[bid] + data.xmat[bid].reshape(3, 3) @ np.array([local_x, 0.0, 0.0])


def run_one(integrator_name: str, dt: float, tag: str) -> tuple[pd.DataFrame, dict]:
    model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
    model.opt.timestep = dt
    model.opt.integrator = INTEGRATOR_ENUM[integrator_name]
    data = mujoco.MjData(model)
    data.ctrl[0] = OMEGA

    n_steps = int(round(T_END / dt))
    if not np.isclose(n_steps * dt, T_END, rtol=0, atol=1e-10):
        raise ValueError(f"T_END={T_END} is not an integer multiple of dt={dt}")

    mujoco.mj_forward(model, data)
    rows = []
    start = time.perf_counter()
    for step in range(n_steps + 1):
        if step < n_steps:
            mujoco.mj_step(model, data)
        c1 = body_point(model, data, "coupler", 2.5 * 0.1)
        c2 = body_point(model, data, "rocker", 2.5 * 0.1)
        p = body_point(model, data, "coupler", 5.0 * 0.1)
        rows.append({
            "time_s": data.time,
            "crank_angle_rad": data.qpos[0],
            "crank_velocity_rad_s": data.qvel[0],
            "actuator_torque_Nm": data.actuator_force[0],
            "p_x_m": p[0],
            "p_y_m": p[1],
            "p_z_m": p[2],
            "closure_error_m": np.linalg.norm(c1 - c2),
        })
    elapsed = time.perf_counter() - start
    frame = pd.DataFrame(rows)
    path = CSV_DIR / f"trajectory_{tag}.csv"
    frame.to_csv(path, index=False)
    metrics = {
        "tag": tag,
        "integrator": integrator_name,
        "dt_s": dt,
        "steps": n_steps,
        "wall_time_s": elapsed,
        "final_crank_angle_rad": float(frame.crank_angle_rad.iloc[-1]),
        "final_crank_velocity_rad_s": float(frame.crank_velocity_rad_s.iloc[-1]),
        "max_closure_error_m": float(frame.closure_error_m.max()),
        "rms_closure_error_m": float(np.sqrt(np.mean(frame.closure_error_m.to_numpy() ** 2))),
        "max_abs_p_x_m": float(np.max(np.abs(frame.p_x_m))),
        "max_abs_p_y_m": float(np.max(np.abs(frame.p_y_m))),
        "finite": bool(np.isfinite(frame.select_dtypes(include=[np.number]).to_numpy()).all()),
    }
    return frame, metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="Run a short smoke test at 1e-3 s")
    args = parser.parse_args()
    CSV_DIR.mkdir(parents=True, exist_ok=True)

    if args.quick:
        jobs = [("RK4", 1e-3, "smoke_RK4_dt1e-3")]
    else:
        jobs = []
        for method in INTEGRATORS:
            for dt in TIME_STEPS:
                jobs.append((method, dt, f"{method}_dt{dt:.0e}"))
        jobs.extend([
            ("RK4", REFERENCE_DT, f"reference_RK4_dt{REFERENCE_DT:.0e}"),
            ("RK4", REFERENCE_CHECK_DT, f"reference_check_RK4_dt{REFERENCE_CHECK_DT:.0e}"),
        ])

    summary = []
    for method, dt, tag in jobs:
        print(f"Running {tag} ...", flush=True)
        try:
            _, metrics = run_one(method, dt, tag)
            summary.append(metrics)
            print(
                f"  {metrics['steps']} steps, {metrics['wall_time_s']:.3f} s, "
                f"max closure={metrics['max_closure_error_m']:.3e} m, "
                f"finite={metrics['finite']}",
                flush=True,
            )
        except Exception as exc:
            print(f"  FAILED: {type(exc).__name__}: {exc}", flush=True)
            summary.append({
                "tag": tag, "integrator": method, "dt_s": dt,
                "wall_time_s": np.nan, "finite": False, "error": repr(exc),
            })

    summary_path = CSV_DIR / "experiment_summary.csv"
    pd.DataFrame(summary).to_csv(summary_path, index=False)
    print(f"Summary saved to {summary_path}")


if __name__ == "__main__":
    main()
