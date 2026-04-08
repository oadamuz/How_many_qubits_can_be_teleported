"""Tests for channel-related computations."""

from __future__ import annotations

from teleportation_sim.channels import compute_fso_geometric_coupling, compute_success_probability
from teleportation_sim.config import LinkConfig


def test_fiber_success_probability_is_bounded() -> None:
    """The fiber success probability must remain within [0, 1]."""
    link = LinkConfig(
        link_type="fiber",
        emission_probability=0.6,
        detection_probability=0.85,
        coupling_efficiency=0.9,
        attenuation_length_km=21.7,
        theta_rad=3.141592653589793 / 4.0,
    )
    probability = compute_success_probability(link, distance_km=1.0)
    assert 0.0 <= probability <= 1.0


def test_fso_geometric_coupling_is_bounded() -> None:
    """The FSO geometric term must remain within [0, 1]."""
    coupling = compute_fso_geometric_coupling(
        distance_km=1.0,
        receiver_aperture_m=0.20,
        beam_waist_m=0.015,
        wavelength_m=1550e-9,
    )
    assert 0.0 <= coupling <= 1.0
