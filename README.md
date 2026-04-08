# Teleportation Simulator

A Python package for Monte Carlo simulation of multi-qubit quantum teleportation between Alice and Bob through a single intermediate repeater.

## Overview

This repository provides a clean and reusable code base to simulate:

- stochastic Bell-pair generation on two repeater branches;
- parallel entanglement-generation attempts per time slot;
- optical fiber and terrestrial free-space optical (FSO) links;
- memory decoherence at Alice, Bob, and the intermediate repeater;
- completion-time statistics for multi-qubit teleportation stages;
- application-level reliability under fidelity constraints.

The code is designed for reproducibility, readability, and public release. All source files, public function names, comments, and docstrings are written in English.

## Current scope

Version `0.1.0` supports the following scenario:

- two endpoints: Alice and Bob;
- one intermediate repeater;
- slotted-time execution;
- symmetric or asymmetric repeater placement;
- one link technology per scenario (`fiber` or `fso`);
- one teleportation stage requiring `num_qubits` end-to-end Bell pairs;
- up to `num_parallel` entanglement-generation attempts per branch and per slot;
- fidelity evaluation at the slot in which the last required Bell pair becomes available.

The implementation intentionally focuses on a narrow and reproducible baseline. It does **not** currently include:

- multiple repeaters;
- purification or distillation;
- arbitrary network topologies;
- contention among multiple concurrent applications;
- advanced atmospheric turbulence models beyond the effective FSO parameters exposed by the current channel model.

## Repository structure

```text
teleportation-simulator/
├─ README.md
├─ LICENSE
├─ CITATION.cff
├─ pyproject.toml
├─ .gitignore
├─ requirements-dev.txt
├─ src/
│  └─ teleportation_sim/
│     ├─ __init__.py
│     ├─ constants.py
│     ├─ types.py
│     ├─ config.py
│     ├─ channels.py
│     ├─ fidelity.py
│     ├─ core.py
│     ├─ metrics.py
│     ├─ experiments.py
│     ├─ io.py
│     └─ plotting.py
├─ scripts/
│  ├─ run_experiment_1.py
│  ├─ run_experiment_2.py
│  ├─ run_experiment_3.py
│  └─ reproduce_all_figures.py
├─ tests/
├─ examples/
└─ docs/
```

## Installation

Create a virtual environment and install the package in editable mode:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

On Windows:

```bash
.venv\Scripts\activate
pip install -e .
```

Install development tools if needed:

```bash
pip install -r requirements-dev.txt
```

## Quick start

```python
from teleportation_sim.config import (
    ScenarioConfig,
    LinkConfig,
    TimingConfig,
    MemoryConfig,
    SimulationConfig,
)
from teleportation_sim.core import run_multiple_simulations

scenario = ScenarioConfig(
    num_qubits=4,
    num_parallel=2,
    distance_km=1.5,
    fidelity_threshold=0.85,
    link=LinkConfig(
        link_type="fiber",
        emission_probability=0.6,
        detection_probability=0.85,
        coupling_efficiency=0.9,
        attenuation_length_km=21.7,
        theta_rad=3.141592653589793 / 4.0,
    ),
    timing=TimingConfig(
        attempt_duration_s=5.5e-6,
        bsm_duration_s=50e-9,
        pauli_correction_duration_s=10e-9,
        propagation_speed_km_s=299792.458,
    ),
    memory=MemoryConfig(
        tau_a_s=500e-6,
        tau_b_s=500e-6,
        tau_repeater_s=500e-6,
    ),
)

simulation = SimulationConfig(
    num_runs=1000,
    random_seed=7,
    max_slots=80,
)

batch_result = run_multiple_simulations(scenario, simulation)
print(batch_result.reliability)
```

## Reproducing scenario grids

The package contains helper functions and scripts for the three scenario groups used in the associated study workflow:

- `scripts/run_experiment_1.py`
- `scripts/run_experiment_2.py`
- `scripts/run_experiment_3.py`

These scripts build scenario grids, run simulations, and store machine-readable summaries in an output directory.

## Development conventions

This repository uses:

- `black` for formatting;
- `ruff` for linting;
- `pytest` for tests.

Recommended commands:

```bash
black src tests scripts examples
ruff check src tests scripts examples
pytest
```

## Documentation notes

The package uses:

- explicit `dataclass`-based configuration objects;
- NumPy-style docstrings for public functions;
- comments only where implementation details are not obvious from the code.

## Citation

If you use this simulator in academic work, please cite the following paper:

O. Adamuz-Hinojosa, J. Prados-Garzon, S. Vaquero-Gil, and J. M. Lopez-Soler, "How Many Qubits Can Be Teleported? Scalability of Fidelity-Constrained Quantum Applications," Joint European Conference on Networks and Communications & 6G Summit (EuCNC/6G Summit), Malaga, Spain, June 2026.

A post-print version is available at:
https://arxiv.org/abs/2603.28672
