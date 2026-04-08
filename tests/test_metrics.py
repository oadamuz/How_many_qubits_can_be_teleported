"""Tests for result post-processing."""

from __future__ import annotations

from teleportation_sim.metrics import estimate_branch_success_pmf, estimate_completion_time_pmf
from teleportation_sim.types import FailureReason, SimulationBatchResult, SimulationRunResult


def test_completion_time_pmf_is_empty_when_no_run_details_exist() -> None:
    """No stored runs should produce an empty PMF."""
    batch = SimulationBatchResult(
        reliability=0.0,
        total_runs=0,
        successful_runs=0,
        completed_runs=0,
        run_results=[],
    )
    slots, probabilities = estimate_completion_time_pmf(batch)
    assert slots.size == 0
    assert probabilities.size == 0


def test_branch_success_pmf_returns_expected_mass() -> None:
    """The estimated PMF should sum to one when data are available."""
    batch = SimulationBatchResult(
        reliability=1.0,
        total_runs=2,
        successful_runs=2,
        completed_runs=2,
        run_results=[
            SimulationRunResult(
                success=True,
                completion_slot=3,
                completion_time_s=3.0,
                branch_a_success_slots=[1, 2],
                branch_b_success_slots=[1, 3],
                final_fidelities=[1.0, 0.9],
                failure_reason=FailureReason.NONE,
            ),
            SimulationRunResult(
                success=True,
                completion_slot=4,
                completion_time_s=4.0,
                branch_a_success_slots=[1, 3],
                branch_b_success_slots=[2, 4],
                final_fidelities=[1.0, 0.9],
                failure_reason=FailureReason.NONE,
            ),
        ],
    )
    slots, probabilities = estimate_branch_success_pmf(batch, qubit_index=0, branch="a")
    assert slots.size > 0
    assert abs(probabilities.sum() - 1.0) < 1e-12
