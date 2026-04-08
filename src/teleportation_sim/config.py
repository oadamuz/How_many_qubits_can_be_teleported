"""Configuration objects for simulation scenarios and execution settings."""

from __future__ import annotations

from dataclasses import dataclass

from teleportation_sim.constants import (
    DEFAULT_INITIAL_PAIR_FIDELITY,
    DEFAULT_MAX_SLOTS_MULTIPLIER,
    DEFAULT_REPEATER_POSITION_FRACTION,
)


@dataclass(slots=True)
class LinkConfig:
    """Store physical parameters of one link technology.

    Parameters
    ----------
    link_type:
        Either `"fiber"` or `"fso"`.
    emission_probability:
        Probability that the matter qubit emits a photon into the intended mode.
    detection_probability:
        Probability that an arriving photon is detected.
    coupling_efficiency:
        Effective coupling efficiency associated with the selected medium.
    attenuation_length_km:
        Attenuation length of the medium in kilometers.
    theta_rad:
        Matter-photon entanglement angle in radians.
    receiver_aperture_m:
        Receiver aperture diameter in meters. This field is only used for FSO links.
    beam_waist_m:
        Beam waist at the transmitter in meters. This field is only used for FSO links.
    wavelength_m:
        Optical wavelength in meters. This field is only used for FSO links.
    """

    link_type: str
    emission_probability: float
    detection_probability: float
    coupling_efficiency: float
    attenuation_length_km: float
    theta_rad: float
    receiver_aperture_m: float | None = None
    beam_waist_m: float | None = None
    wavelength_m: float | None = None

    def __post_init__(self) -> None:
        """Validate the link configuration."""
        normalized = self.link_type.lower()
        if normalized not in {"fiber", "fso"}:
            raise ValueError("link_type must be either 'fiber' or 'fso'")
        self.link_type = normalized

        for value_name, value in (
            ("emission_probability", self.emission_probability),
            ("detection_probability", self.detection_probability),
            ("coupling_efficiency", self.coupling_efficiency),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{value_name} must lie in the interval [0, 1]")

        if self.attenuation_length_km <= 0.0:
            raise ValueError("attenuation_length_km must be strictly positive")

        if self.link_type == "fso":
            if self.receiver_aperture_m is None or self.receiver_aperture_m <= 0.0:
                raise ValueError("receiver_aperture_m must be provided for FSO links")
            if self.beam_waist_m is None or self.beam_waist_m <= 0.0:
                raise ValueError("beam_waist_m must be provided for FSO links")
            if self.wavelength_m is None or self.wavelength_m <= 0.0:
                raise ValueError("wavelength_m must be provided for FSO links")


@dataclass(slots=True)
class TimingConfig:
    """Store timing parameters of one simulation scenario.

    Parameters
    ----------
    attempt_duration_s:
        Duration of one entanglement-generation attempt.
    bsm_duration_s:
        Bell-state measurement duration.
    pauli_correction_duration_s:
        Time associated with the conditional Pauli correction stage.
    propagation_speed_km_s:
        Effective propagation speed used in the classical round-trip term.
    """

    attempt_duration_s: float
    bsm_duration_s: float
    pauli_correction_duration_s: float
    propagation_speed_km_s: float

    def __post_init__(self) -> None:
        """Validate timing values."""
        for value_name, value in (
            ("attempt_duration_s", self.attempt_duration_s),
            ("bsm_duration_s", self.bsm_duration_s),
            ("pauli_correction_duration_s", self.pauli_correction_duration_s),
            ("propagation_speed_km_s", self.propagation_speed_km_s),
        ):
            if value <= 0.0:
                raise ValueError(f"{value_name} must be strictly positive")


@dataclass(slots=True)
class MemoryConfig:
    """Store coherence times of the quantum memories.

    Parameters
    ----------
    tau_a_s:
        Coherence time of Alice's memory.
    tau_b_s:
        Coherence time of Bob's memory.
    tau_repeater_s:
        Coherence time of the repeater memory.
    """

    tau_a_s: float
    tau_b_s: float
    tau_repeater_s: float

    def __post_init__(self) -> None:
        """Validate the memory parameters."""
        for value_name, value in (
            ("tau_a_s", self.tau_a_s),
            ("tau_b_s", self.tau_b_s),
            ("tau_repeater_s", self.tau_repeater_s),
        ):
            if value <= 0.0:
                raise ValueError(f"{value_name} must be strictly positive")


@dataclass(slots=True)
class ScenarioConfig:
    """Store all physical and logical parameters of one simulation scenario.

    Parameters
    ----------
    num_qubits:
        Number of end-to-end Bell pairs required by the teleportation stage.
    num_parallel:
        Maximum number of entanglement-generation attempts per branch and per slot.
    distance_km:
        End-to-end Alice-Bob distance in kilometers.
    fidelity_threshold:
        Minimum allowed fidelity at completion time.
    link:
        Link-level physical configuration.
    timing:
        Timing configuration.
    memory:
        Memory coherence times.
    initial_pair_fidelity:
        Initial fidelity used at the beginning of the modeled storage stage.
    repeater_position_fraction:
        Position of the repeater measured as a fraction of the Alice-Bob distance.
        A value of `0.5` means centered placement.
    allow_slot_refill:
        Whether the scheduler is allowed to refill a slot by repeating pending qubit
        identifiers when fewer than `num_parallel` qubits remain pending.
    """

    num_qubits: int
    num_parallel: int
    distance_km: float
    fidelity_threshold: float
    link: LinkConfig
    timing: TimingConfig
    memory: MemoryConfig
    initial_pair_fidelity: float = DEFAULT_INITIAL_PAIR_FIDELITY
    repeater_position_fraction: float = DEFAULT_REPEATER_POSITION_FRACTION
    allow_slot_refill: bool = True

    def __post_init__(self) -> None:
        """Validate the scenario configuration."""
        if self.num_qubits <= 0:
            raise ValueError("num_qubits must be strictly positive")
        if self.num_parallel <= 0:
            raise ValueError("num_parallel must be strictly positive")
        if self.distance_km < 0.0:
            raise ValueError("distance_km must be non-negative")
        if not 0.25 <= self.fidelity_threshold <= 1.0:
            raise ValueError("fidelity_threshold must lie in the interval [0.25, 1.0]")
        if not 0.25 <= self.initial_pair_fidelity <= 1.0:
            raise ValueError("initial_pair_fidelity must lie in the interval [0.25, 1.0]")
        if not 0.0 < self.repeater_position_fraction < 1.0:
            raise ValueError("repeater_position_fraction must lie in the open interval (0, 1)")

    @property
    def branch_a_distance_km(self) -> float:
        """Return the repeater-to-Alice distance in kilometers."""
        return self.distance_km * self.repeater_position_fraction

    @property
    def branch_b_distance_km(self) -> float:
        """Return the repeater-to-Bob distance in kilometers."""
        return self.distance_km * (1.0 - self.repeater_position_fraction)


@dataclass(slots=True)
class SimulationConfig:
    """Store simulation execution parameters.

    Parameters
    ----------
    num_runs:
        Number of independent Monte Carlo runs.
    random_seed:
        Optional seed for the pseudo-random number generator.
    max_slots:
        Maximum number of slots evaluated in each run. If `None`, a default horizon
        proportional to `num_qubits` is used.
    store_run_details:
        Whether per-run outputs should be stored in the batch result.
    """

    num_runs: int
    random_seed: int | None = None
    max_slots: int | None = None
    store_run_details: bool = True

    def __post_init__(self) -> None:
        """Validate execution settings."""
        if self.num_runs <= 0:
            raise ValueError("num_runs must be strictly positive")
        if self.max_slots is not None and self.max_slots <= 0:
            raise ValueError("max_slots must be strictly positive when provided")

    def resolve_max_slots(self, num_qubits: int) -> int:
        """Resolve the effective simulation horizon for a scenario."""
        if self.max_slots is not None:
            return self.max_slots
        return DEFAULT_MAX_SLOTS_MULTIPLIER * num_qubits
