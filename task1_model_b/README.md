# Task 1 — Model B: Chebyshev Lambda Mechanism

A reproducible MuJoCo study of numerical integrators and time-step effects for the closed-chain Chebyshev lambda mechanism.

## Status

This is the initial project scaffold. The geometry and physical parameters below are **working baseline assumptions**, not values supplied by the instructor. Validate the compiled model and initial constraint residual before treating results as report-ready.

## Baseline assumptions

| Parameter | Value | Rationale |
|---|---:|---|
| (a) | 0.1 m | Compact, well-scaled geometry |
| (ho) | 1 kg/m | Simple linear density for uniform rods |
| (omega) | 1 rad/s | Moderate commanded crank speed |
| (k_v) | 10 N·m·s/rad | Initial velocity-servo gain; test sensitivity |
| (T_{end}) | 10 s | About 1.59 commanded crank revolutions |

Geometry:
- Ground: (O_1O_2=2a)
- Crank: (O_1B=a)
- Coupler: (BP=5a), with rocker point C at its midpoint
- Rocker: (O_2C=2.5a)
- Initial assembly branch: upper branch, with (O_1=(0,0)), (O_2=(2a,0)), (B=(a,0)), (C=(1.5a,\sqrt{6}a)), and (P=(2a,2\sqrt{6}a))

## Environment

Use Python 3.12 in a virtual environment. From the repository root in Codespaces:

```bash
cd task1_model_b
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If venv creation reports that ensurepip is missing, install the matching OS package (on Ubuntu, usually `sudo apt install python3.12-venv`) and retry.

Verify:

```bash
python -c "import mujoco, numpy, scipy, matplotlib, pandas; print('MuJoCo', mujoco.__version__)"
```

## Run order

1. Validate model compilation and initial geometry:
   ```bash
   python scripts/validate_model.py
   ```
2. Run the integrator/time-step experiment:
   ```bash
   python scripts/run_experiments.py
   ```
3. Generate comparison plots:
   ```bash
   python scripts/analyse_results.py
   ```

The default experiment uses Euler, RK4, implicit, and implicitfast with time steps (10^{-4}), (5\times10^{-4}), (10^{-3}), (10^{-2}), and (5\times10^{-2}) s. RK4 at (10^{-4}) s is the provisional reference; a second RK4 run at (5\times10^{-5}) s checks reference convergence.

## Outputs

- `results/csv/`: trajectories and experiment summary
- `results/plots/`: error, constraint residual and timing plots

## Important interpretation notes

- The actuator supplies energy, so total mechanical energy is **not expected to be conserved**. Do not use energy conservation as the sole accuracy test.
- Compare end-point P trajectory, crank motion, actuator torque, equality-constraint residual, and wall-clock computation time.
- Compare runs at common timestamps. The analysis script interpolates each trajectory onto the reference timestamps.
- A large time step may produce a poor or unstable result; this must be established from actual data, not assumed.
- MuJoCo's equality constraint solver affects the observed constraint residual. Keep solver settings identical between runs.
- The model uses a connect equality constraint at C, with MuJoCo default equality/solver parameters.

## Reproducibility

Record the output of `python --version`, `python -c "import mujoco; print(mujoco.__version__)"`, and the Git commit used for each final experiment. Do not edit the baseline parameters silently: change them in `scripts/config.py` and document the reason.
