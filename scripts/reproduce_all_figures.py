#!/usr/bin/env python3
"""Generate all predefined figures from previously stored experiment outputs."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from teleportation_sim.plotting import (
    plot_experiment_1_from_folder,
    plot_experiment_2_from_npz,
    plot_experiment_3_from_folder,
)

SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_ROOT = SCRIPT_DIR / "outputs"
FIGURES_DIR = OUTPUT_ROOT / "figures"


def main() -> None:
    """Create all figures from the NPZ results already available on disk."""
    experiment_1_dir = OUTPUT_ROOT / "experiment_1"
    experiment_2_file = OUTPUT_ROOT / "experiment_2" / "reliability_results.npz"
    experiment_3_dir = OUTPUT_ROOT / "experiment_3"

    if not experiment_1_dir.exists():
        raise FileNotFoundError(f"Missing experiment-1 directory: {experiment_1_dir}")
    if not experiment_2_file.exists():
        raise FileNotFoundError(f"Missing experiment-2 file: {experiment_2_file}")
    if not experiment_3_dir.exists():
        raise FileNotFoundError(f"Missing experiment-3 directory: {experiment_3_dir}")

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    generated_figures = []

    generated_figures.append(
        plot_experiment_1_from_folder(
            experiment_1_dir,
            output_path=FIGURES_DIR / "experiment_1_reliability_vs_fidelity.png",
            show=False,
        )
    )
    generated_figures.append(
        plot_experiment_2_from_npz(
            experiment_2_file,
            output_path=FIGURES_DIR / "experiment_2_reliability_vs_coherence.png",
            show=False,
        )
    )
    generated_figures.append(
        plot_experiment_3_from_folder(
            experiment_3_dir,
            output_path=FIGURES_DIR / "experiment_3_dmax_vs_target_reliability.png",
            show=False,
        )
    )

    print(f"Figures saved to: {FIGURES_DIR}")
    print("Opening Matplotlib viewer with all generated figures...")

    # Keep explicit references to the figures and open them in the viewer.
    plt.show(block=True)


if __name__ == "__main__":
    main()