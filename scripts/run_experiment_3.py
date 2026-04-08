#!/usr/bin/env python3
"""Run experiment 3 and store aggregated outputs for plotting."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import argparse
from dataclasses import replace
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
    DEFAULT_FSO_ATTENUATION_LENGTH_KM,
    DEFAULT_FSO_BEAM_WAIST_M,
    DEFAULT_FSO_COUPLING_EFFICIENCY,
    DEFAULT_FSO_RECEIVER_APERTURE_M,
    DEFAULT_FSO_WAVELENGTH_M,
    DEFAULT_PAULI_CORRECTION_DURATION_S,
    DEFAULT_PROPAGATION_SPEED_FIBER_KM_S,
    DEFAULT_PROPAGATION_SPEED_FSO_KM_S,
    DEFAULT_THETA_RAD,
)
from teleportation_sim.experiments import run_scenario_grid_parallel
from teleportation_sim.io import save_batch_summary_json, save_experiment_summary_json, save_npz


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = SCRIPT_DIR / "outputs" / "experiment_3"


def _build_case_scenarios(
    num_qubits_values: np.ndarray,
    num_parallel_values: tuple[int, ...],
    fidelity_threshold_values: tuple[float, ...],
    distance_values_km: np.ndarray,
) -> tuple[list[ScenarioConfig], list[str]]:
    """Build the labeled scenario list used in experiment 3."""
    base_scenarios = {
        "fiber_nv": ScenarioConfig(
            num_qubits=1,
            num_parallel=1,
            distance_km=1.0,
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
                tau_a_s=3e-3,
                tau_b_s=3e-3,
                tau_repeater_s=3e-3,
            ),
        ),
        "fiber_ion": ScenarioConfig(
            num_qubits=1,
            num_parallel=1,
            distance_km=1.0,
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
                tau_a_s=250e-3,
                tau_b_s=250e-3,
                tau_repeater_s=250e-3,
            ),
        ),
        "fso_nv": ScenarioConfig(
            num_qubits=1,
            num_parallel=1,
            distance_km=1.0,
            fidelity_threshold=0.75,
            link=LinkConfig(
                link_type="fso",
                emission_probability=DEFAULT_EMISSION_PROBABILITY,
                detection_probability=DEFAULT_DETECTION_PROBABILITY,
                coupling_efficiency=DEFAULT_FSO_COUPLING_EFFICIENCY,
                attenuation_length_km=DEFAULT_FSO_ATTENUATION_LENGTH_KM,
                theta_rad=DEFAULT_THETA_RAD,
                receiver_aperture_m=DEFAULT_FSO_RECEIVER_APERTURE_M,
                beam_waist_m=DEFAULT_FSO_BEAM_WAIST_M,
                wavelength_m=DEFAULT_FSO_WAVELENGTH_M,
            ),
            timing=TimingConfig(
                attempt_duration_s=DEFAULT_ATTEMPT_DURATION_S,
                bsm_duration_s=DEFAULT_BSM_DURATION_S,
                pauli_correction_duration_s=DEFAULT_PAULI_CORRECTION_DURATION_S,
                propagation_speed_km_s=DEFAULT_PROPAGATION_SPEED_FSO_KM_S,
            ),
            memory=MemoryConfig(
                tau_a_s=3e-3,
                tau_b_s=3e-3,
                tau_repeater_s=3e-3,
            ),
        ),
    }

    scenarios: list[ScenarioConfig] = []
    case_labels: list[str] = []

    for case_name, base_scenario in base_scenarios.items():
        for num_qubits in num_qubits_values:
            for num_parallel in num_parallel_values:
                for fidelity_threshold in fidelity_threshold_values:
                    for distance_km in distance_values_km:
                        scenarios.append(
                            replace(
                                base_scenario,
                                num_qubits=int(num_qubits),
                                num_parallel=int(num_parallel),
                                fidelity_threshold=float(fidelity_threshold),
                                distance_km=float(distance_km),
                            )
                        )
                        case_labels.append(case_name)

    return scenarios, case_labels


def main() -> None:
    """Parse arguments, execute experiment 3, and save aggregated files."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--num-runs", type=int, default=50000)
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--max-slots", type=int, default=None)
    parser.add_argument("--num-workers", type=int, default=None)
    parser.add_argument("--cpu-fraction", type=float, default=0.75)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--write-scenario-json", action="store_true")
    args = parser.parse_args()

    start_time = time.perf_counter()

    num_qubits_values = np.asarray([1, 2, 3, 4, 5], dtype=int)
    num_parallel_values = (1, 2, 4)
    fidelity_threshold_values = (0.75, 0.80, 0.85)
    distance_values_km = np.asarray([float(value) for value in range(1, 101)], dtype=float)
    target_reliability_values = np.linspace(
        0.50,
        0.96,
        int((0.96 - 0.50) / 0.005) + 1,
    )

    scenarios, case_labels = _build_case_scenarios(
        num_qubits_values=num_qubits_values,
        num_parallel_values=num_parallel_values,
        fidelity_threshold_values=fidelity_threshold_values,
        distance_values_km=distance_values_km,
    )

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
        progress_label="Experiment 3 progress",
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)

    reliability_lookup: dict[tuple[str, int, int, float, float], float] = {}
    for case_name, batch in zip(case_labels, batch_results, strict=True):
        key = (
            case_name,
            int(batch.metadata["num_parallel"]),
            int(batch.metadata["num_qubits"]),
            float(batch.metadata["fidelity_threshold"]),
            float(batch.metadata["distance_km"]),
        )
        reliability_lookup[key] = float(batch.reliability)

    for case_name in sorted(set(case_labels)):
        for num_parallel in num_parallel_values:
            for fidelity_threshold in fidelity_threshold_values:
                d_max_matrix = np.full(
                    (len(num_qubits_values), len(target_reliability_values)),
                    np.nan,
                    dtype=float,
                )

                for qubit_index, num_qubits in enumerate(num_qubits_values):
                    reliability_curve = np.asarray(
                        [
                            reliability_lookup[
                                (
                                    case_name,
                                    num_parallel,
                                    int(num_qubits),
                                    fidelity_threshold,
                                    float(distance_km),
                                )
                            ]
                            for distance_km in distance_values_km
                        ],
                        dtype=float,
                    )

                    for rel_index, target_reliability in enumerate(target_reliability_values):
                        feasible_mask = reliability_curve >= target_reliability
                        if np.any(feasible_mask):
                            d_max_matrix[qubit_index, rel_index] = float(
                                distance_values_km[np.flatnonzero(feasible_mask)[-1]]
                            )

                save_npz(
                    args.output_dir / f"{case_name}_Npar{num_parallel}_Fth{fidelity_threshold:.2f}.npz",
                    case_name=case_name,
                    Npar=num_parallel,
                    Fth=fidelity_threshold,
                    R_th_values=target_reliability_values,
                    d_max_matrix=d_max_matrix,
                    Nqubit_list=num_qubits_values,
                    distance_values_km=distance_values_km,
                )

    if args.write_scenario_json:
        scenario_dir = args.output_dir / "scenario_json"
        scenario_dir.mkdir(parents=True, exist_ok=True)
        for index, batch in enumerate(batch_results, start=1):
            save_batch_summary_json(batch, scenario_dir / f"scenario_{index:05d}.json")

    elapsed_s = time.perf_counter() - start_time
    save_experiment_summary_json(
        {
            "experiment": "experiment_3",
            "num_runs": args.num_runs,
            "seed": args.seed,
            "max_slots": args.max_slots,
            "num_workers": args.num_workers,
            "cpu_fraction": args.cpu_fraction,
            "num_scenarios": len(scenarios),
            "case_names": sorted(set(case_labels)),
            "num_qubits_values": num_qubits_values.tolist(),
            "num_parallel_values": list(num_parallel_values),
            "fidelity_threshold_values": list(fidelity_threshold_values),
            "distance_values_km": distance_values_km.tolist(),
            "target_reliability_values": target_reliability_values.tolist(),
            "elapsed_time_s": elapsed_s,
        },
        args.output_dir / "experiment_3_summary.json",
    )
    print(f"Experiment 3 finished in {elapsed_s:.2f} s")


if __name__ == "__main__":
    main()