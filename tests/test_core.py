"""Tests for the core simulation routines."""

from __future__ import annotations

from teleportation_sim.config import (
    LinkConfig,
    MemoryConfig,
    ScenarioConfig,
    SimulationConfig,
    TimingConfig,
)
from teleportation_sim.core import run_multiple_simulations, run_single_simulation


def _build_scenario() -> ScenarioConfig:
    """Create a small deterministic-friendly scenario."""
    return ScenarioConfig(
        num_qubits=2,
        num_parallel=2,
        distance_km=0.5,
        fidelity_threshold=0.75,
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
            propagation_speed_km_s=299792.458 / 1.468,
        ),
        memory=MemoryConfig(
            tau_a_s=5e-3,
            tau_b_s=5e-3,
            tau_repeater_s=5e-3,
        ),
    )


def test_single_run_returns_consistent_shapes() -> None:
    """A single run should return one slot per qubit on each branch."""
    scenario = _build_scenario()
    simulation = SimulationConfig(num_runs=1, random_seed=3, max_slots=50)
    result = run_single_simulation(scenario, simulation)
    assert len(result.branch_a_success_slots) == scenario.num_qubits
    assert len(result.branch_b_success_slots) == scenario.num_qubits


def test_batch_reliability_is_bounded() -> None:
    """Reliability must remain within the probability range."""
    scenario = _build_scenario()
    simulation = SimulationConfig(num_runs=20, random_seed=5, max_slots=50)
    batch = run_multiple_simulations(scenario, simulation)
    assert 0.0 <= batch.reliability <= 1.0
