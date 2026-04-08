"""Post-processing utilities for simulation outputs."""

from __future__ import annotations

import numpy as np

from teleportation_sim.types import SimulationBatchResult, SimulationRunResult


def estimate_reliability(batch_result: SimulationBatchResult) -> float:
    """Return the empirical reliability estimated from a batch result."""
    return batch_result.reliability


def estimate_completion_time_pmf(batch_result: SimulationBatchResult) -> tuple[np.ndarray, np.ndarray]:
    """Estimate the PMF of completion slots from stored run details.

    Parameters
    ----------
    batch_result:
        Aggregated batch result containing per-run details.

    Returns
    -------
    tuple[numpy.ndarray, numpy.ndarray]
        Pair `(slots, probabilities)` describing the empirical completion-slot PMF.
        If no run details are stored or no run completed, empty arrays are returned.
    """
    completion_slots = [
        run.completion_slot
        for run in batch_result.run_results
        if run.completion_slot is not None
    ]
    if not completion_slots:
        return np.array([], dtype=int), np.array([], dtype=float)

    counts = np.bincount(np.asarray(completion_slots, dtype=int))
    slots = np.flatnonzero(counts > 0)
    probabilities = counts[slots] / counts[slots].sum()
    return slots, probabilities


def estimate_branch_success_pmf(
    batch_result: SimulationBatchResult,
    qubit_index: int,
    branch: str,
) -> tuple[np.ndarray, np.ndarray]:
    """Estimate the PMF of per-qubit branch success slots.

    Parameters
    ----------
    batch_result:
        Aggregated batch result containing per-run details.
    qubit_index:
        Zero-based qubit index.
    branch:
        Either `"a"` or `"b"`.

    Returns
    -------
    tuple[numpy.ndarray, numpy.ndarray]
        Pair `(slots, probabilities)` describing the empirical PMF.
    """
    branch_normalized = branch.lower()
    if branch_normalized not in {"a", "b"}:
        raise ValueError("branch must be either 'a' or 'b'")

    slot_values: list[int] = []
    for run in batch_result.run_results:
        source = run.branch_a_success_slots if branch_normalized == "a" else run.branch_b_success_slots
        if qubit_index >= len(source):
            raise IndexError("qubit_index is out of range for the stored run results")
        slot_value = source[qubit_index]
        if slot_value > 0:
            slot_values.append(slot_value)

    if not slot_values:
        return np.array([], dtype=int), np.array([], dtype=float)

    counts = np.bincount(np.asarray(slot_values, dtype=int))
    slots = np.flatnonzero(counts > 0)
    probabilities = counts[slots] / counts[slots].sum()
    return slots, probabilities


def summarize_feasible_qubits(
    batch_results: list[SimulationBatchResult],
    target_reliability: float,
) -> dict[tuple[float, int, str], int]:
    """Summarize the maximum feasible number of qubits for grouped scenarios.

    Parameters
    ----------
    batch_results:
        List of batch results generated over a scenario grid.
    target_reliability:
        Minimum reliability required for feasibility.

    Returns
    -------
    dict[tuple[float, int, str], int]
        Mapping from `(distance_km, num_parallel, link_type)` to the maximum feasible
        number of qubits observed in the input list.
    """
    feasibility: dict[tuple[float, int, str], int] = {}
    for batch in batch_results:
        if batch.reliability < target_reliability:
            continue
        distance_km = float(batch.metadata["distance_km"])
        num_parallel = int(batch.metadata["num_parallel"])
        link_type = str(batch.metadata["link_type"])
        num_qubits = int(batch.metadata["num_qubits"])
        key = (distance_km, num_parallel, link_type)
        feasibility[key] = max(num_qubits, feasibility.get(key, 0))
    return feasibility
