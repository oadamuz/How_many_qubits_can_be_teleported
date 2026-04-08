"""Fidelity calculations used at simulation completion time."""

from __future__ import annotations

import math


def _compute_decay_prefactor(initial_fidelity: float) -> float:
    """Map the initial fidelity to the multiplicative decay prefactor."""
    if not 0.25 <= initial_fidelity <= 1.0:
        raise ValueError("initial_fidelity must lie in the interval [0.25, 1.0]")
    return (4.0 * initial_fidelity - 1.0) / 3.0


def compute_direct_pair_fidelity(
    completion_slot: int,
    success_slot: int,
    slot_duration_s: float,
    tau_a_s: float,
    tau_b_s: float,
    initial_fidelity: float = 1.0,
) -> float:
    """Compute the fidelity of a direct end-to-end Bell pair at completion time.

    Parameters
    ----------
    completion_slot:
        Slot in which the teleportation stage completes.
    success_slot:
        Slot in which the Bell pair became available.
    slot_duration_s:
        Duration of one simulation slot.
    tau_a_s:
        Coherence time at Alice.
    tau_b_s:
        Coherence time at Bob.
    initial_fidelity:
        Fidelity at the start of the modeled storage stage.

    Returns
    -------
    float
        Bell-pair fidelity at completion time.
    """
    if completion_slot < success_slot:
        raise ValueError("completion_slot must be greater than or equal to success_slot")

    storage_time_s = (completion_slot - success_slot) * slot_duration_s
    decay = math.exp(-storage_time_s / tau_a_s) * math.exp(-storage_time_s / tau_b_s)
    fidelity = 0.75 * _compute_decay_prefactor(initial_fidelity) * decay + 0.25
    return min(max(fidelity, 0.25), 1.0)


def compute_repeater_pair_fidelity(
    completion_slot: int,
    branch_a_slot: int,
    branch_b_slot: int,
    slot_duration_s: float,
    tau_a_s: float,
    tau_b_s: float,
    tau_repeater_s: float,
    initial_fidelity: float = 1.0,
) -> float:
    """Compute the fidelity of a repeater-assisted Bell pair at completion time.

    Parameters
    ----------
    completion_slot:
        Slot in which the teleportation stage completes.
    branch_a_slot:
        Slot in which the repeater-to-Alice branch succeeds for the given qubit.
    branch_b_slot:
        Slot in which the repeater-to-Bob branch succeeds for the given qubit.
    slot_duration_s:
        Duration of one simulation slot.
    tau_a_s:
        Coherence time at Alice.
    tau_b_s:
        Coherence time at Bob.
    tau_repeater_s:
        Coherence time at the repeater.
    initial_fidelity:
        Fidelity at the beginning of the modeled storage stage.

    Returns
    -------
    float
        Bell-pair fidelity at completion time.
    """
    if branch_a_slot <= 0 or branch_b_slot <= 0:
        raise ValueError("branch success slots must be positive integers")
    if completion_slot < max(branch_a_slot, branch_b_slot):
        raise ValueError("completion_slot must be greater than or equal to both branch slots")

    first_slot = min(branch_a_slot, branch_b_slot)
    second_slot = max(branch_a_slot, branch_b_slot)

    if branch_a_slot <= branch_b_slot:
        tau_first_endpoint_s = tau_a_s
    else:
        tau_first_endpoint_s = tau_b_s

    asynchronous_storage_s = (second_slot - first_slot) * slot_duration_s
    end_to_end_storage_s = (completion_slot - second_slot) * slot_duration_s

    decay = math.exp(
        -asynchronous_storage_s * (1.0 / tau_repeater_s + 1.0 / tau_first_endpoint_s)
        -end_to_end_storage_s * (1.0 / tau_a_s + 1.0 / tau_b_s)
    )
    fidelity = 0.75 * _compute_decay_prefactor(initial_fidelity) * decay + 0.25
    return min(max(fidelity, 0.25), 1.0)


def meets_fidelity_threshold(fidelity: float, threshold: float) -> bool:
    """Check whether a fidelity value satisfies the target threshold."""
    return fidelity >= threshold
