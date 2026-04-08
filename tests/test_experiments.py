"""Tests for scenario-grid builders."""

from __future__ import annotations

from teleportation_sim.config import (
    LinkConfig,
    MemoryConfig,
    ScenarioConfig,
    TimingConfig,
)
from teleportation_sim.experiments import build_experiment_1_scenarios


def test_experiment_1_builder_creates_scenarios() -> None:
    """The scenario builder should return a non-empty grid."""
    base = ScenarioConfig(
        num_qubits=2,
        num_parallel=1,
        distance_km=0.25,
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
            tau_a_s=500e-6,
            tau_b_s=500e-6,
            tau_repeater_s=500e-6,
        ),
    )
    scenarios = build_experiment_1_scenarios(base)
    assert len(scenarios) > 0
