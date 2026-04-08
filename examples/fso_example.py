"""Example scenario that estimates reliability for an FSO-based deployment."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from teleportation_sim.channels import compute_fso_geometric_coupling, compute_success_probability
from teleportation_sim.config import LinkConfig, MemoryConfig, ScenarioConfig, SimulationConfig, TimingConfig
from teleportation_sim.core import run_multiple_simulations



def main() -> None:
    """Run an FSO scenario and print the estimated reliability."""
    link = LinkConfig(
        link_type="fso",
        emission_probability=0.6,
        detection_probability=0.85,
        coupling_efficiency=0.8,
        attenuation_length_km=8.7,
        theta_rad=3.141592653589793 / 4.0,
        receiver_aperture_m=0.20,
        beam_waist_m=0.015,
        wavelength_m=1550e-9,
    )

    timing = TimingConfig(
        attempt_duration_s=5.5e-6,
        bsm_duration_s=50e-9,
        pauli_correction_duration_s=10e-9,
        propagation_speed_km_s=299792.458,
    )

    memory = MemoryConfig(
        tau_a_s=500e-6,
        tau_b_s=500e-6,
        tau_repeater_s=500e-6,
    )

    scenario = ScenarioConfig(
        num_qubits=4,
        num_parallel=2,
        distance_km=1.0,
        fidelity_threshold=0.85,
        link=link,
        timing=timing,
        memory=memory,
    )

    simulation = SimulationConfig(
        num_runs=2000,
        random_seed=123,
        max_slots=120,
    )

    coupling_a = compute_fso_geometric_coupling(
        distance_km=scenario.branch_a_distance_km,
        receiver_aperture_m=link.receiver_aperture_m,
        beam_waist_m=link.beam_waist_m,
        wavelength_m=link.wavelength_m,
    )
    coupling_b = compute_fso_geometric_coupling(
        distance_km=scenario.branch_b_distance_km,
        receiver_aperture_m=link.receiver_aperture_m,
        beam_waist_m=link.beam_waist_m,
        wavelength_m=link.wavelength_m,
    )

    success_probability_a = compute_success_probability(link=link, distance_km=scenario.branch_a_distance_km)
    success_probability_b = compute_success_probability(link=link, distance_km=scenario.branch_b_distance_km)

    batch_result = run_multiple_simulations(scenario, simulation)

    print("FSO scenario")
    print(f"  End-to-end distance [km]: {scenario.distance_km}")
    print(f"  Branch A distance [km]:   {scenario.branch_a_distance_km}")
    print(f"  Branch B distance [km]:   {scenario.branch_b_distance_km}")
    print(f"  Number of qubits:         {scenario.num_qubits}")
    print(f"  Parallel attempts:        {scenario.num_parallel}")
    print(f"  Fidelity threshold:       {scenario.fidelity_threshold:.2f}")
    print(f"  Runs:                     {simulation.num_runs}")
    print(f"  Branch A coupling:        {coupling_a:.6f}")
    print(f"  Branch B coupling:        {coupling_b:.6f}")
    print(f"  Branch A success prob.:   {success_probability_a:.6f}")
    print(f"  Branch B success prob.:   {success_probability_b:.6f}")
    print(f"  Estimated reliability:    {batch_result.reliability:.6f}")
    print(f"  Successful runs:          {batch_result.successful_runs}")
    print(f"  Completed runs:           {batch_result.completed_runs}")


if __name__ == "__main__":
    main()
