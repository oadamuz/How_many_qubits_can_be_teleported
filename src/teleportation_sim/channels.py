"""Channel-level calculations used by the simulator."""

from __future__ import annotations

import math

from teleportation_sim.config import LinkConfig, ScenarioConfig, TimingConfig


def compute_slot_duration(branch_distance_km: float, timing: TimingConfig) -> float:
    """Compute the duration of one simulation slot.

    Parameters
    ----------
    branch_distance_km:
        Distance between the repeater and a remote node in kilometers.
    timing:
        Timing configuration of the scenario.

    Returns
    -------
    float
        Slot duration in seconds.
    """
    round_trip_time_s = 2.0 * branch_distance_km / timing.propagation_speed_km_s
    return (
        round_trip_time_s
        + timing.attempt_duration_s
        + timing.bsm_duration_s
        + timing.pauli_correction_duration_s
    )


def compute_fso_beam_radius(distance_km: float, beam_waist_m: float, wavelength_m: float) -> float:
    """Compute the FSO beam radius at a given propagation distance.

    Parameters
    ----------
    distance_km:
        Propagation distance in kilometers.
    beam_waist_m:
        Beam waist at the transmitter in meters.
    wavelength_m:
        Optical wavelength in meters.

    Returns
    -------
    float
        Beam radius in meters.
    """
    distance_m = distance_km * 1000.0
    return beam_waist_m * math.sqrt(
        1.0 + (wavelength_m * distance_m / (math.pi * beam_waist_m**2)) ** 2
    )


def compute_fso_geometric_coupling(
    distance_km: float,
    receiver_aperture_m: float,
    beam_waist_m: float,
    wavelength_m: float,
) -> float:
    """Compute the geometric coupling efficiency of an FSO link.

    Parameters
    ----------
    distance_km:
        Propagation distance in kilometers.
    receiver_aperture_m:
        Receiver aperture diameter in meters.
    beam_waist_m:
        Beam waist at the transmitter in meters.
    wavelength_m:
        Optical wavelength in meters.

    Returns
    -------
    float
        Geometric coupling efficiency in the interval [0, 1].
    """
    aperture_radius_m = receiver_aperture_m / 2.0
    beam_radius_m = compute_fso_beam_radius(distance_km, beam_waist_m, wavelength_m)
    coupling = 1.0 - math.exp(-2.0 * aperture_radius_m**2 / beam_radius_m**2)
    return min(max(coupling, 0.0), 1.0)


def compute_link_efficiency(link: LinkConfig, distance_km: float) -> float:
    """Compute the effective transmission efficiency of one branch.

    Parameters
    ----------
    link:
        Link configuration.
    distance_km:
        Physical branch length in kilometers.

    Returns
    -------
    float
        Effective link efficiency in the interval [0, 1].
    """
    if distance_km < 0.0:
        raise ValueError("distance_km must be non-negative")

    attenuation_term = math.exp(-distance_km / link.attenuation_length_km)

    if link.link_type == "fiber":
        geometric_term = 1.0
    else:
        geometric_term = compute_fso_geometric_coupling(
            distance_km=distance_km,
            receiver_aperture_m=link.receiver_aperture_m,
            beam_waist_m=link.beam_waist_m,
            wavelength_m=link.wavelength_m,
        )

    efficiency = (
        link.emission_probability
        * link.detection_probability
        * link.coupling_efficiency
        * geometric_term
        * attenuation_term
    )
    return min(max(efficiency, 0.0), 1.0)


def compute_success_probability(link: LinkConfig, distance_km: float) -> float:
    """Compute the per-attempt entanglement success probability for one branch.

    Parameters
    ----------
    link:
        Link configuration.
    distance_km:
        Physical branch length in kilometers.

    Returns
    -------
    float
        Success probability in the interval [0, 1].
    """
    efficiency = compute_link_efficiency(link, distance_km)
    cos_sq = math.cos(link.theta_rad) ** 2
    probability = 2.0 * efficiency * cos_sq * (1.0 - efficiency**2 * cos_sq)
    return min(max(probability, 0.0), 1.0)


def compute_symmetric_slot_duration(scenario: ScenarioConfig) -> float:
    """Compute the slot duration of a centered or symmetric scenario.

    Notes
    -----
    This helper uses branch A only. It is mainly intended for scenarios in which
    both branches share the same physical parameters and timing.
    """
    return compute_slot_duration(scenario.branch_a_distance_km, scenario.timing)
