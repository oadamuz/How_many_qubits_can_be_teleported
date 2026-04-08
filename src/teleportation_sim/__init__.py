"""Public package interface for the teleportation simulator."""

from teleportation_sim.channels import (
    compute_fso_beam_radius,
    compute_fso_geometric_coupling,
    compute_link_efficiency,
    compute_slot_duration,
    compute_success_probability,
)
from teleportation_sim.config import (
    LinkConfig,
    MemoryConfig,
    ScenarioConfig,
    SimulationConfig,
    TimingConfig,
)
from teleportation_sim.core import run_multiple_simulations, run_single_simulation
from teleportation_sim.experiments import run_scenario_grid_parallel
from teleportation_sim.fidelity import (
    compute_direct_pair_fidelity,
    compute_repeater_pair_fidelity,
    meets_fidelity_threshold,
)
from teleportation_sim.metrics import (
    estimate_branch_success_pmf,
    estimate_completion_time_pmf,
    estimate_reliability,
)
from teleportation_sim.plotting import (
    plot_experiment_1_from_folder,
    plot_experiment_2_from_npz,
    plot_experiment_3_from_folder,
)
from teleportation_sim.types import (
    FailureReason,
    SimulationBatchResult,
    SimulationRunResult,
)

__all__ = [
    "LinkConfig",
    "MemoryConfig",
    "ScenarioConfig",
    "SimulationConfig",
    "TimingConfig",
    "FailureReason",
    "SimulationRunResult",
    "SimulationBatchResult",
    "compute_slot_duration",
    "compute_fso_beam_radius",
    "compute_fso_geometric_coupling",
    "compute_link_efficiency",
    "compute_success_probability",
    "compute_direct_pair_fidelity",
    "compute_repeater_pair_fidelity",
    "meets_fidelity_threshold",
    "run_single_simulation",
    "run_multiple_simulations",
    "run_scenario_grid_parallel",
    "estimate_reliability",
    "estimate_completion_time_pmf",
    "estimate_branch_success_pmf",
    "plot_experiment_1_from_folder",
    "plot_experiment_2_from_npz",
    "plot_experiment_3_from_folder",
]
