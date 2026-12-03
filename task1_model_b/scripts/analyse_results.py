"""Compare experiment trajectories against the provisional fine-step RK4 reference."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import CSV_DIR, PLOT_DIR, REFERENCE_DT  # noqa: E402

REFERENCE_TAG = f"reference_RK4_dt{REFERENCE_DT:.0e}"


def main() -> None:
    summary_path = CSV_DIR / "experiment_summary.csv"
    reference_path = CSV_DIR / f"trajectory_{REFERENCE_TAG}.csv"
    if not summary_path.exists() or not reference_path.exists():
        raise FileNotFoundError("Run scripts/run_experiments.py first.")

    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    summary = pd.read_csv(summary_path)
    ref = pd.read_csv(reference_path)
    ref_t = ref.time_s.to_numpy()
    ref_p = ref[["p_x_m", "p_y_m"]].to_numpy()
    ref_theta = ref.crank_angle_rad.to_numpy()

    rows = []
    for _, item in summary.iterrows():
        tag = item.get("tag")
        if not isinstance(tag, str) or tag == REFERENCE_TAG:
            continue
        path = CSV_DIR / f"trajectory_{tag}.csv"
        if not path.exists():
            continue
        run = pd.read_csv(path)
        t = run.time_s.to_numpy()
        if not np.isfinite(run[["p_x_m", "p_y_m", "crank_angle_rad"]].to_numpy()).all():
            continue
        p = np.column_stack([
            np.interp(ref_t, t, run.p_x_m),
            np.interp(ref_t, t, run.p_y_m),
        ])
        theta = np.interp(ref_t, t, run.crank_angle_rad)
        p_error = np.linalg.norm(p - ref_p, axis=1)
        theta_error = np.abs(theta - ref_theta)
        rows.append({
            "tag": tag,
            "integrator": item["integrator"],
            "dt_s": item["dt_s"],
            "p_rms_error_m": float(np.sqrt(np.mean(p_error**2))),
            "p_max_error_m": float(np.max(p_error)),
            "crank_angle_rms_error_rad": float(np.sqrt(np.mean(theta_error**2))),
            "crank_angle_max_error_rad": float(np.max(theta_error)),
            "wall_time_s": item.get("wall_time_s", np.nan),
            "max_closure_error_m": item.get("max_closure_error_m", np.nan),
        })

    errors = pd.DataFrame(rows)
    errors.to_csv(CSV_DIR / "reference_error_summary.csv", index=False)
    if errors.empty:
        print("No comparable trajectories found.")
        return

    for metric, ylabel, filename in [
        ("p_rms_error_m", "RMS P-position error (m)", "p_rms_error_vs_dt.png"),
        ("p_max_error_m", "Maximum P-position error (m)", "p_max_error_vs_dt.png"),
    ]:
        fig, ax = plt.subplots(figsize=(8, 5))
        for method, group in errors.groupby("integrator"):
            group = group.sort_values("dt_s")
            ax.loglog(group.dt_s, group[metric], marker="o", label=method)
        ax.set_xlabel("Time step dt (s)")
        ax.set_ylabel(ylabel)
        ax.set_title(f"{ylabel} relative to {REFERENCE_TAG}")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
        fig.tight_layout()
        fig.savefig(PLOT_DIR / filename, dpi=180)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    for method, group in errors.groupby("integrator"):
        group = group.sort_values("dt_s")
        ax.loglog(group.dt_s, group.wall_time_s, marker="o", label=method)
    ax.set_xlabel("Time step dt (s)")
    ax.set_ylabel("Wall-clock computation time (s)")
    ax.set_title("Computation time versus time step")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "computation_time_vs_dt.png", dpi=180)
    plt.close(fig)

    print(errors.to_string(index=False))
    print(f"Plots saved in {PLOT_DIR}")


if __name__ == "__main__":
    main()
