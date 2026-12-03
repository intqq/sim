# Assignment 1 — Model B: Chebyshev Lambda Mechanism

**Course:** Simulation of Robotic Systems  
**Assignment:** 1 — Influence of the numerical integrator and time step on simulation results  
**Variant:** Model B — Chebyshev lambda mechanism

This folder contains the complete source project for Assignment 1. It is intentionally isolated from other course assignments.

## Project structure

```text
task1_model_b/
├── model/
│   └── model_b.xml
├── scripts/
│   ├── config.py
│   ├── validate_model.py
│   ├── run_experiments.py
│   ├── analyse_results.py
│   ├── supplementary_tests.py
│   └── build_report.py
├── results/
│   ├── csv/             # Generated locally; excluded from Git
│   └── plots/           # Generated locally; excluded from Git
├── requirements.txt
└── README.md
```

## Model and parameter assumptions

The model is a planar four-bar Chebyshev lambda mechanism. The ground link is (O_1O_2=2a), crank (O_1B=a), coupler (BP=5a), and rocker (O_2C=2.5a), with C at the coupler midpoint.

The assignment materials did not specify a separate numerical parameter set for Model B. The study therefore uses these **representative assumptions**, not instructor-provided values:

| Parameter | Value |
|---|---:|
| (a) | 0.1 m |
| Linear density (ho) | 1.0 kg/m |
| Commanded angular speed (omega) | 1.0 rad/s |
| Velocity actuator gain (k_v) | 10 N·m·s/rad |
| Simulation duration | 10 s |

Gravity and contact are disabled. The loop is closed with a connect equality constraint at C.

## Environment setup

Run these commands from the repository root:

```bash
cd task1_model_b
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the workflow

Run from inside `task1_model_b/` with the virtual environment activated:

```bash
python scripts/validate_model.py
python scripts/run_experiments.py
python scripts/analyse_results.py
python scripts/supplementary_tests.py
python scripts/build_report.py
```

The report builder expects the experiment CSV summaries and plot files to exist. If simulations have already been run, **do not rerun them just to rebuild the PDF**; run the analysis and report-builder scripts.

The final PDF is generated locally as:

`Task1_Model_B_Report.pdf`

## Experiment design

Four MuJoCo integrators are compared: Euler, RK4, implicit, and implicitfast. Five time steps are used: 0.0001, 0.0005, 0.001, 0.01, and 0.05 s. RK4 at 0.0001 s is the reference, checked against RK4 at 0.00005 s.

The analysis considers endpoint P trajectory error, crank-angle error, loop-closure residual, computation time, and instability warnings. A finite output file does not by itself prove a simulation is physically valid.

## Generated outputs

- `results/csv/experiment_summary.csv`
- `results/csv/reference_error_summary.csv`
- Individual trajectory CSV files in `results/csv/`
- `results/plots/p_rms_error_vs_dt.png`
- `results/plots/p_max_error_vs_dt.png`
- `results/plots/computation_time_vs_dt.png`
- `Task1_Model_B_Report.pdf`

Generated outputs are excluded from Git to avoid committing large data files. Keep a local copy of the final PDF and submit it separately through the university's submission system. If the instructor requests raw data, provide the relevant CSV summaries or a compressed archive.

## Reproducibility

The project was developed with Python 3.12.3 and MuJoCo 3.17.0. Record the current Git commit and software versions when archiving a final run.

