"""Tests for fidelity computations."""

from __future__ import annotations

from teleportation_sim.fidelity import compute_direct_pair_fidelity, compute_repeater_pair_fidelity


def test_direct_fidelity_starts_at_one_when_storage_is_zero() -> None:
    """A direct pair with zero storage time should preserve the initial fidelity."""
    fidelity = compute_direct_pair_fidelity(
        completion_slot=5,
        success_slot=5,
        slot_duration_s=1e-6,
        tau_a_s=1e-3,
        tau_b_s=1e-3,
        initial_fidelity=1.0,
    )
    assert abs(fidelity - 1.0) < 1e-12


def test_repeater_fidelity_is_bounded() -> None:
    """The repeater-assisted fidelity must remain within [0.25, 1.0]."""
    fidelity = compute_repeater_pair_fidelity(
        completion_slot=10,
        branch_a_slot=4,
        branch_b_slot=6,
        slot_duration_s=1e-6,
        tau_a_s=1e-3,
        tau_b_s=1e-3,
        tau_repeater_s=1e-3,
        initial_fidelity=1.0,
    )
    assert 0.25 <= fidelity <= 1.0
