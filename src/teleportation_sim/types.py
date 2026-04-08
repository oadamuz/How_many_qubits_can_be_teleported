"""Common result types used across the package."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class FailureReason(str, Enum):
    """Failure categories for a single simulation run."""

    NONE = "none"
    MAX_SLOTS_EXCEEDED = "max_slots_exceeded"
    FIDELITY_THRESHOLD_NOT_MET = "fidelity_threshold_not_met"


@dataclass(slots=True)
class SimulationRunResult:
    """Store the outcome of one Monte Carlo simulation run.

    Parameters
    ----------
    success:
        Whether all qubits satisfy the target fidelity threshold at completion time.
    completion_slot:
        Slot in which the last required end-to-end Bell pair becomes available.
        This field is `None` if the run does not complete within the allowed horizon.
    completion_time_s:
        Continuous time associated with `completion_slot`. This field is `None`
        if the run does not complete.
    branch_a_success_slots:
        One-based success slot recorded for each qubit on the repeater-to-Alice branch.
        A value of `0` means that the branch did not succeed for that qubit.
    branch_b_success_slots:
        One-based success slot recorded for each qubit on the repeater-to-Bob branch.
        A value of `0` means that the branch did not succeed for that qubit.
    final_fidelities:
        Fidelity values evaluated at completion time. This list is empty if the run
        does not complete.
    failure_reason:
        High-level reason for failure.
    """

    success: bool
    completion_slot: int | None
    completion_time_s: float | None
    branch_a_success_slots: list[int]
    branch_b_success_slots: list[int]
    final_fidelities: list[float]
    failure_reason: FailureReason = FailureReason.NONE


@dataclass(slots=True)
class SimulationBatchResult:
    """Store the aggregated outcome of multiple Monte Carlo runs.

    Parameters
    ----------
    reliability:
        Fraction of successful runs.
    total_runs:
        Number of executed runs.
    successful_runs:
        Number of successful runs.
    completed_runs:
        Number of runs in which all required Bell pairs were generated before the
        simulation horizon was exhausted.
    run_results:
        Per-run details. This field may be empty if the caller disables detail storage.
    metadata:
        Free-form metadata added by the caller.
    """

    reliability: float
    total_runs: int
    successful_runs: int
    completed_runs: int
    run_results: list[SimulationRunResult] = field(default_factory=list)
    metadata: dict[str, str | int | float] = field(default_factory=dict)
