"""Core Monte Carlo simulation routines."""

from __future__ import annotations

from collections.abc import Iterable
import numpy as np

from teleportation_sim.channels import compute_slot_duration, compute_success_probability
from teleportation_sim.config import ScenarioConfig, SimulationConfig
from teleportation_sim.fidelity import compute_repeater_pair_fidelity, meets_fidelity_threshold
from teleportation_sim.types import FailureReason, SimulationBatchResult, SimulationRunResult


def _build_attempt_targets(
    pending_indices: np.ndarray,
    num_parallel: int,
    allow_slot_refill: bool,
) -> np.ndarray:
    """Build the set of attempted qubit indices for one branch and one slot.

    Parameters
    ----------
    pending_indices:
        Zero-based indices of qubits that are still pending on the current branch.
    num_parallel:
        Maximum number of attempts allowed in the current slot.
    allow_slot_refill:
        Whether repeated identifiers can be used to fill the slot when fewer pending
        qubits remain than the available parallel attempt budget.

    Returns
    -------
    numpy.ndarray
        Zero-based qubit indices attempted in the current slot.
    """
    if pending_indices.size == 0:
        return np.empty(0, dtype=int)

    if pending_indices.size >= num_parallel:
        return pending_indices[:num_parallel].astype(int, copy=False)

    if not allow_slot_refill:
        return pending_indices.astype(int, copy=False)

    repeats = int(np.ceil(num_parallel / pending_indices.size))
    return np.tile(pending_indices, repeats)[:num_parallel].astype(int, copy=False)


def run_single_simulation(
    scenario: ScenarioConfig,
    simulation: SimulationConfig,
    rng: np.random.Generator | None = None,
) -> SimulationRunResult:
    """Execute one Monte Carlo simulation run.

    Parameters
    ----------
    scenario:
        Physical and logical scenario definition.
    simulation:
        Simulation execution settings.
    rng:
        Optional pseudo-random number generator. If omitted, a fresh default generator
        is created.

    Returns
    -------
    SimulationRunResult
        Detailed result of the executed run.
    """
    generator = rng if rng is not None else np.random.default_rng()

    max_slots = simulation.resolve_max_slots(scenario.num_qubits)
    slot_duration_s = max(
        compute_slot_duration(scenario.branch_a_distance_km, scenario.timing),
        compute_slot_duration(scenario.branch_b_distance_km, scenario.timing),
    )

    success_probability_a = compute_success_probability(scenario.link, scenario.branch_a_distance_km)
    success_probability_b = compute_success_probability(scenario.link, scenario.branch_b_distance_km)

    branch_a_slots = np.zeros(scenario.num_qubits, dtype=int)
    branch_b_slots = np.zeros(scenario.num_qubits, dtype=int)

    slot = 0
    completed = np.zeros(scenario.num_qubits, dtype=bool)

    while slot < max_slots and not np.all(completed):
        slot += 1

        pending_a = np.flatnonzero(branch_a_slots == 0)
        attempts_a = _build_attempt_targets(
            pending_indices=pending_a,
            num_parallel=scenario.num_parallel,
            allow_slot_refill=scenario.allow_slot_refill,
        )
        if attempts_a.size > 0:
            successes_a = generator.random(attempts_a.size) < success_probability_a
            for qubit_index, succeeded in zip(attempts_a, successes_a, strict=False):
                if succeeded and branch_a_slots[qubit_index] == 0:
                    branch_a_slots[qubit_index] = slot

        pending_b = np.flatnonzero(branch_b_slots == 0)
        attempts_b = _build_attempt_targets(
            pending_indices=pending_b,
            num_parallel=scenario.num_parallel,
            allow_slot_refill=scenario.allow_slot_refill,
        )
        if attempts_b.size > 0:
            successes_b = generator.random(attempts_b.size) < success_probability_b
            for qubit_index, succeeded in zip(attempts_b, successes_b, strict=False):
                if succeeded and branch_b_slots[qubit_index] == 0:
                    branch_b_slots[qubit_index] = slot

        completed = (branch_a_slots > 0) & (branch_b_slots > 0)

    if not np.all(completed):
        return SimulationRunResult(
            success=False,
            completion_slot=None,
            completion_time_s=None,
            branch_a_success_slots=branch_a_slots.tolist(),
            branch_b_success_slots=branch_b_slots.tolist(),
            final_fidelities=[],
            failure_reason=FailureReason.MAX_SLOTS_EXCEEDED,
        )

    completion_slot = slot
    completion_time_s = completion_slot * slot_duration_s

    final_fidelities: list[float] = []
    all_qubits_satisfy_threshold = True

    for branch_a_slot, branch_b_slot in zip(branch_a_slots, branch_b_slots, strict=True):
        fidelity = compute_repeater_pair_fidelity(
            completion_slot=completion_slot,
            branch_a_slot=int(branch_a_slot),
            branch_b_slot=int(branch_b_slot),
            slot_duration_s=slot_duration_s,
            tau_a_s=scenario.memory.tau_a_s,
            tau_b_s=scenario.memory.tau_b_s,
            tau_repeater_s=scenario.memory.tau_repeater_s,
            initial_fidelity=scenario.initial_pair_fidelity,
        )
        final_fidelities.append(fidelity)
        if not meets_fidelity_threshold(fidelity, scenario.fidelity_threshold):
            all_qubits_satisfy_threshold = False

    return SimulationRunResult(
        success=all_qubits_satisfy_threshold,
        completion_slot=completion_slot,
        completion_time_s=completion_time_s,
        branch_a_success_slots=branch_a_slots.tolist(),
        branch_b_success_slots=branch_b_slots.tolist(),
        final_fidelities=final_fidelities,
        failure_reason=(
            FailureReason.NONE
            if all_qubits_satisfy_threshold
            else FailureReason.FIDELITY_THRESHOLD_NOT_MET
        ),
    )


def run_multiple_simulations(
    scenario: ScenarioConfig,
    simulation: SimulationConfig,
) -> SimulationBatchResult:
    """Execute a batch of independent Monte Carlo runs.

    Parameters
    ----------
    scenario:
        Physical and logical scenario definition.
    simulation:
        Simulation execution settings.

    Returns
    -------
    SimulationBatchResult
        Aggregated result of the batch execution.
    """
    rng = np.random.default_rng(simulation.random_seed)

    run_results: list[SimulationRunResult] = []
    successful_runs = 0
    completed_runs = 0

    for _ in range(simulation.num_runs):
        run_result = run_single_simulation(scenario, simulation, rng)
        if run_result.success:
            successful_runs += 1
        if run_result.completion_slot is not None:
            completed_runs += 1
        if simulation.store_run_details:
            run_results.append(run_result)

    reliability = successful_runs / simulation.num_runs

    metadata = {
        "num_qubits": scenario.num_qubits,
        "num_parallel": scenario.num_parallel,
        "distance_km": scenario.distance_km,
        "fidelity_threshold": scenario.fidelity_threshold,
        "link_type": scenario.link.link_type,
        "num_runs": simulation.num_runs,
        "tau_a_s": scenario.memory.tau_a_s,
        "tau_b_s": scenario.memory.tau_b_s,
        "tau_repeater_s": scenario.memory.tau_repeater_s,
    }

    return SimulationBatchResult(
        reliability=reliability,
        total_runs=simulation.num_runs,
        successful_runs=successful_runs,
        completed_runs=completed_runs,
        run_results=run_results,
        metadata=metadata,
    )
