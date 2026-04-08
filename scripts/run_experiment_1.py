#!/usr/bin/env python3
"""Run experiment 1 and store aggregated outputs for plotting."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import argparse
import time

import numpy as np

from teleportation_sim.config import LinkConfig, MemoryConfig, ScenarioConfig, SimulationConfig, TimingConfig
from teleportation_sim.constants import (
    DEFAULT_ATTEMPT_DURATION_S,
    DEFAULT_BSM_DURATION_S,
    DEFAULT_DETECTION_PROBABILITY,
    DEFAULT_EMISSION_PROBABILITY,
    DEFAULT_FIBER_ATTENUATION_LENGTH_KM,
    DEFAULT_FIBER_COUPLING_EFFICIENCY,
    DEFAULT_PAULI_CORRECTION_DURATION_S,
    DEFAULT_PROPAGATION_SPEED_FIBER_KM_S,
    DEFAULT_THETA_RAD,
)
from teleportation_sim.experiments import build_experiment_1_scenarios, run_scenario_grid_parallel
from teleportation_sim.io import save_batch_summary_json, save_experiment_summary_json, save_npz


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = SCRIPT_DIR / "outputs" / "experiment_1"


def main() -> None:
    """Parse arguments, execute experiment 1, and save aggregated files."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--num-runs", type=int, default=50000)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--max-slots", type=int, default=None)
    parser.add_argument("--num-workers", type=int, default=None)
    parser.add_argument("--cpu-fraction", type=float, default=0.75)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--write-scenario-json", action="store_true")
    args = parser.parse_args()

    start_time = time.perf_counter()

    base_scenario = ScenarioConfig(
        num_qubits=2,
        num_parallel=1,
        distance_km=0.25,
        fidelity_threshold=0.75,
        link=LinkConfig(
            link_type="fiber",
            emission_probability=DEFAULT_EMISSION_PROBABILITY,
            detection_probability=DEFAULT_DETECTION_PROBABILITY,
            coupling_efficiency=DEFAULT_FIBER_COUPLING_EFFICIENCY,
            attenuation_length_km=DEFAULT_FIBER_ATTENUATION_LENGTH_KM,
            theta_rad=DEFAULT_THETA_RAD,
        ),
        timing=TimingConfig(
            attempt_duration_s=DEFAULT_ATTEMPT_DURATION_S,
            bsm_duration_s=DEFAULT_BSM_DURATION_S,
            pauli_correction_duration_s=DEFAULT_PAULI_CORRECTION_DURATION_S,
            propagation_speed_km_s=DEFAULT_PROPAGATION_SPEED_FIBER_KM_S,
        ),
        memory=MemoryConfig(
            tau_a_s=500e-6,
            tau_b_s=500e-6,
            tau_repeater_s=500e-6,
        ),
    )

    scenarios = build_experiment_1_scenarios(base_scenario)
    simulation = SimulationConfig(
        num_runs=args.num_runs,
        random_seed=args.seed,
        max_slots=args.max_slots,
        store_run_details=False,
    )
    batch_results = run_scenario_grid_parallel(
        scenarios,
        simulation,
        num_workers=args.num_workers,
        cpu_fraction=args.cpu_fraction,
        show_progress=True,
        progress_label="Experiment 1 progress",
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)

    num_qubits_values = sorted({scenario.num_qubits for scenario in scenarios})
    num_parallel_values = sorted({scenario.num_parallel for scenario in scenarios})
    distance_values = sorted({scenario.distance_km for scenario in scenarios})
    fidelity_values = sorted({scenario.fidelity_threshold for scenario in scenarios})

    reliability_lookup: dict[tuple[int, int, float, float], float] = {}
    for batch in batch_results:
        key = (
            int(batch.metadata["num_qubits"]),
            int(batch.metadata["num_parallel"]),
            float(batch.metadata["distance_km"]),
            float(batch.metadata["fidelity_threshold"]),
        )
        reliability_lookup[key] = float(batch.reliability)

    for num_qubits in num_qubits_values:
        for num_parallel in num_parallel_values:
            reliability_matrix = np.zeros((len(distance_values), len(fidelity_values)), dtype=float)
            for distance_index, distance_km in enumerate(distance_values):
                for fidelity_index, fidelity_threshold in enumerate(fidelity_values):
                    reliability_matrix[distance_index, fidelity_index] = reliability_lookup[
                        (num_qubits, num_parallel, distance_km, fidelity_threshold)
                    ]

            save_npz(
                args.output_dir / f"reliability_Nqubits{num_qubits}_Npar{num_parallel}.npz",
                distances=np.asarray(distance_values, dtype=float),
                fidelities=np.asarray(fidelity_values, dtype=float),
                reliabilities=reliability_matrix,
                N_qubits=num_qubits,
                N_par=num_parallel,
            )

    if args.write_scenario_json:
        scenario_dir = args.output_dir / "scenario_json"
        scenario_dir.mkdir(parents=True, exist_ok=True)
        for index, batch in enumerate(batch_results, start=1):
            save_batch_summary_json(batch, scenario_dir / f"scenario_{index:04d}.json")

    elapsed_s = time.perf_counter() - start_time
    save_experiment_summary_json(
        {
            "experiment": "experiment_1",
            "num_runs": args.num_runs,
            "seed": args.seed,
            "max_slots": args.max_slots,
            "num_workers": args.num_workers,
            "cpu_fraction": args.cpu_fraction,
            "num_scenarios": len(scenarios),
            "num_qubits_values": num_qubits_values,
            "num_parallel_values": num_parallel_values,
            "distance_values_km": distance_values,
            "fidelity_threshold_values": fidelity_values,
            "elapsed_time_s": elapsed_s,
            "output_files": [
                f"reliability_Nqubits{num_qubits}_Npar{num_parallel}.npz"
                for num_qubits in num_qubits_values
                for num_parallel in num_parallel_values
            ],
        },
        args.output_dir / "experiment_1_summary.json",
    )
    print(f"Experiment 1 finished in {elapsed_s:.2f} s")


if __name__ == "__main__":
    main()