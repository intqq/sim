# Simulation of Robotic Systems — Course Repository

This repository is the working archive for the ITMO course **Simulation of Robotic Systems**. Each assignment is kept in its own top-level directory so its model, scripts, results, and report remain separate from other course work.

## Assignments

| Assignment | Folder | Topic | Status |
|---|---|---|---|
| Assignment 1 | [`task1_model_b/`](task1_model_b/) | Model B — Chebyshev lambda mechanism; numerical integrator and time-step comparison | Completed simulation and report-generation workflow |

## Repository organization

```text
sim/
├── README.md
├── task1_model_b/       # Assignment 1, Model B
│   ├── model/           # MuJoCo model
│   ├── scripts/         # Validation, experiments, analysis, report builder
│   ├── results/         # Generated locally; ignored by Git
│   ├── README.md
│   └── requirements.txt
└── taskN_<topic>/       # Add each later assignment in its own folder
```

## Working rules

1. Keep each assignment self-contained in its own folder.
2. Give each assignment its own README and, where needed, its own Python environment/dependencies.
3. Store source models and scripts in Git.
4. Keep large generated trajectories and temporary outputs out of Git unless the instructor requires them.
5. Put the final submission PDF in the corresponding assignment folder locally and submit it through the university's required portal.

## Assignment 1

See the [Assignment 1 README](task1_model_b/README.md) for setup, execution, results, and report-generation instructions.

## Adding future assignments

Create a new folder at the repository root, for example `task2_<short-topic>/`, and place that assignment's own `model/`, `scripts/`, `results/`, README, and requirements there. Do not mix files from different assignments.
