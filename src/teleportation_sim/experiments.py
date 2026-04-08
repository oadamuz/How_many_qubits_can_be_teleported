"""Scenario-grid builders and experiment runners."""

from __future__ import annotations

from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
import os

import numpy as np

from teleportation_sim.config import ScenarioConfig, SimulationConfig
from teleportation_sim.core import run_multiple_simulations
from teleportation_sim.types import SimulationBatchResult


def build_experiment_1_scenarios(
    base_scenario: ScenarioConfig,
    num_qubits_values: Iterable[int] = (2, 4, 8),
    num_parallel_values: Iterable[int] = (1, 4),
    distance_values_km: Iterable[float] = (0.25, 0.50, 0.75, 1.00, 1.25),
    fidelity_threshold_values: Iterable[float] = tuple(
        round(float(x), 3) for x in np.linspace(0.75, 0.99, 20)
    ),
) -> list[ScenarioConfig]:
    """Build the scenario grid for experiment 1.

    Experiment 1 evaluates:
    - num_qubits in {2, 4, 8}
    - num_parallel in {1, 4}
    - distance in {0.25, 0.50, 0.75, 1.00, 1.25} km
    - 20 fidelity-threshold points in [0.75, 0.99]

    The distance d = 0 is intentionally excluded.
    """
    scenarios: list[ScenarioConfig] = []
    for num_qubits in num_qubits_values:
        for num_parallel in num_parallel_values:
            for distance_km in distance_values_km:
                for fidelity_threshold in fidelity_threshold_values:
                    scenarios.append(
                        ScenarioConfig(
                            num_qubits=num_qubits,
                            num_parallel=num_parallel,
                            distance_km=distance_km,
                            fidelity_threshold=fidelity_threshold,
                            link=base_scenario.link,
                            timing=base_scenario.timing,
                            memory=base_scenario.memory,
                            initial_pair_fidelity=base_scenario.initial_pair_fidelity,
                            repeater_position_fraction=base_scenario.repeater_position_fraction,
                            allow_slot_refill=base_scenario.allow_slot_refill,
                        )
                    )
    return scenarios


def build_experiment_2_scenarios(
    base_scenario: ScenarioConfig,
    tau_values_s: Iterable[float],
    num_qubits_values: Iterable[int] = (2, 4, 8),
    num_parallel_values: Iterable[int] = (1, 4),
    fidelity_threshold_values: Iterable[float] = (0.76, 0.80, 0.84, 0.88, 0.92, 0.96),
    fixed_distance_km: float = 1.5,
) -> list[ScenarioConfig]:
    """Build the scenario grid for experiment 2."""
    scenarios: list[ScenarioConfig] = []
    for tau_s in tau_values_s:
        for num_qubits in num_qubits_values:
            for num_parallel in num_parallel_values:
                for fidelity_threshold in fidelity_threshold_values:
                    scenarios.append(
                        ScenarioConfig(
                            num_qubits=num_qubits,
                            num_parallel=num_parallel,
                            distance_km=fixed_distance_km,
                            fidelity_threshold=fidelity_threshold,
                            link=base_scenario.link,
                            timing=base_scenario.timing,
                            memory=type(base_scenario.memory)(
                                tau_a_s=tau_s,
                                tau_b_s=tau_s,
                                tau_repeater_s=tau_s,
                            ),
                            initial_pair_fidelity=base_scenario.initial_pair_fidelity,
                            repeater_position_fraction=base_scenario.repeater_position_fraction,
                            allow_slot_refill=base_scenario.allow_slot_refill,
                        )
                    )
    return scenarios


def build_experiment_3_scenarios(
    base_scenarios: Iterable[ScenarioConfig],
    num_qubits_values: Iterable[int],
    num_parallel_values: Iterable[int] = (1, 2, 4),
    fidelity_threshold_values: Iterable[float] = (0.75, 0.80, 0.85),
    distance_values_km: Iterable[float] = tuple(float(x) for x in range(1, 101)),
) -> list[ScenarioConfig]:
    """Build the scenario grid for experiment 3."""
    scenarios: list[ScenarioConfig] = []
    for base_scenario in base_scenarios:
        for num_qubits in num_qubits_values:
            for num_parallel in num_parallel_values:
                for fidelity_threshold in fidelity_threshold_values:
                    for distance_km in distance_values_km:
                        scenarios.append(
                            ScenarioConfig(
                                num_qubits=num_qubits,
                                num_parallel=num_parallel,
                                distance_km=distance_km,
                                fidelity_threshold=fidelity_threshold,
                                link=base_scenario.link,
                                timing=base_scenario.timing,
                                memory=base_scenario.memory,
                                initial_pair_fidelity=base_scenario.initial_pair_fidelity,
                                repeater_position_fraction=base_scenario.repeater_position_fraction,
                                allow_slot_refill=base_scenario.allow_slot_refill,
                            )
                        )
    return scenarios


def _resolve_num_workers(num_workers: int | None, cpu_fraction: float) -> int:
    """Resolve the number of worker processes used for scenario execution."""
    if num_workers is not None:
        if num_workers <= 0:
            raise ValueError("num_workers must be strictly positive when provided")
        return num_workers

    if not 0.0 < cpu_fraction <= 1.0:
        raise ValueError("cpu_fraction must lie in the interval (0, 1]")

    cpu_count = os.cpu_count() or 1
    return max(1, int(cpu_count * cpu_fraction))


def _run_scenario_job(job: tuple[int, ScenarioConfig, SimulationConfig]) -> tuple[int, SimulationBatchResult]:
    """Execute one scenario job and keep the original scenario order."""
    scenario_index, scenario, simulation = job
    batch_result = run_multiple_simulations(scenario, simulation)
    batch_result.metadata["scenario_index"] = scenario_index
    return scenario_index, batch_result


def run_scenario_grid(
    scenarios: Iterable[ScenarioConfig],
    simulation: SimulationConfig,
) -> list[SimulationBatchResult]:
    """Execute a full scenario grid sequentially."""
    return [run_multiple_simulations(scenario, simulation) for scenario in scenarios]


def run_scenario_grid_parallel(
    scenarios: Iterable[ScenarioConfig],
    simulation: SimulationConfig,
    num_workers: int | None = None,
    cpu_fraction: float = 0.75,
    show_progress: bool = True,
    progress_label: str = "Progress",
) -> list[SimulationBatchResult]:
    """Execute a full scenario grid in parallel.

    Each scenario is assigned to a worker process. The Monte Carlo runs inside one
    scenario remain sequential, which keeps the implementation simple and avoids
    nested process pools.
    """
    scenario_list = list(scenarios)
    if not scenario_list:
        return []

    resolved_workers = _resolve_num_workers(num_workers, cpu_fraction)
    scenario_jobs: list[tuple[int, ScenarioConfig, SimulationConfig]] = []

    for scenario_index, scenario in enumerate(scenario_list):
        scenario_seed = None
        if simulation.random_seed is not None:
            scenario_seed = simulation.random_seed + scenario_index
        scenario_jobs.append(
            (
                scenario_index,
                scenario,
                replace(simulation, random_seed=scenario_seed),
            )
        )

    total_jobs = len(scenario_jobs)
    ordered_results: list[SimulationBatchResult | None] = [None] * total_jobs
    completed_jobs = 0

    if show_progress:
        print(f"{progress_label}: 0%")
        last_percent_printed = 0
    else:
        last_percent_printed = -1

    with ProcessPoolExecutor(max_workers=resolved_workers) as executor:
        futures = [executor.submit(_run_scenario_job, job) for job in scenario_jobs]
        for future in as_completed(futures):
            scenario_index, batch_result = future.result()
            ordered_results[scenario_index] = batch_result
            completed_jobs += 1
            percent = int(100 * completed_jobs / total_jobs)

            if show_progress and percent > last_percent_printed:
                for value in range(last_percent_printed + 1, percent + 1):
                    print(f"{progress_label}: {value}%")
                last_percent_printed = percent

    return [result for result in ordered_results if result is not None]