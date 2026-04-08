"""Plotting helpers for experiment outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter


DEFAULT_SAVE_DPI = 300


def _configure_matplotlib() -> None:
    """Apply a consistent plotting style without requiring LaTeX."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "axes.labelsize": 16,
            "axes.labelweight": "bold",
            "axes.titlesize": 16,
            "axes.titleweight": "bold",
            "xtick.labelsize": 13,
            "ytick.labelsize": 13,
            "legend.fontsize": 11,
        }
    )


def _save_or_show(
    fig: plt.Figure,
    output_path: str | Path | None,
    show: bool,
) -> plt.Figure:
    """Save a figure when requested and optionally show it.

    Important:
    - The figure is NOT closed here.
    - This allows a caller to generate multiple figures with show=False and
      later call plt.show() once to open all of them in the viewer.
    """
    if output_path is not None:
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(target, dpi=DEFAULT_SAVE_DPI, bbox_inches="tight")

    if show:
        plt.show()

    return fig


def plot_experiment_1_from_folder(
    input_dir: str | Path,
    output_path: str | Path | None = None,
    show: bool = False,
) -> plt.Figure:
    """Create the reliability-versus-fidelity figure for experiment 1."""
    _configure_matplotlib()

    folder = Path(input_dir)
    files = sorted(folder.glob("reliability_Nqubits*_Npar*.npz"))
    if not files:
        raise FileNotFoundError(f"No experiment-1 NPZ files were found in {folder}")

    num_parallel_values = sorted(
        {
            int(file.stem.split("_")[2].replace("Npar", ""))
            for file in files
        }
    )
    num_qubits_values = sorted(
        {
            int(file.stem.split("_")[1].replace("Nqubits", ""))
            for file in files
        }
    )

    fig, axes = plt.subplots(
        len(num_parallel_values),
        len(num_qubits_values),
        figsize=(18, 10),
    )
    axes = np.atleast_2d(axes)
    plt.subplots_adjust(
        left=0.06,
        right=0.97,
        top=0.93,
        bottom=0.10,
        hspace=0.45,
        wspace=0.35,
    )

    colors = plt.cm.viridis
    markers = ["o", "s", "P", "X", "^", "v", "<", ">", "D", "*"]
    xticks = np.arange(0.75, 1.01, 0.05)
    yticks = [0.00, 0.25, 0.50, 0.75, 1.00]

    for file in files:
        data = np.load(file)
        distances = data["distances"]
        fidelities = data["fidelities"]
        reliabilities = data["reliabilities"]

        num_qubits = int(file.stem.split("_")[1].replace("Nqubits", ""))
        num_parallel = int(file.stem.split("_")[2].replace("Npar", ""))

        axis = axes[
            num_parallel_values.index(num_parallel),
            num_qubits_values.index(num_qubits),
        ]

        for index, distance_km in enumerate(distances):
            axis.plot(
                fidelities,
                reliabilities[index],
                color=colors(index / max(1, len(distances) - 1)),
                marker=markers[index % len(markers)],
                linestyle="-",
                label=rf"$d={distance_km:.2f}$ km",
            )

        axis.set_xlabel(r"Target fidelity ($F_{th}$)")
        axis.set_ylabel(r"Reliability ($R$)")
        axis.set_xlim(0.75, 1.0)
        axis.set_xticks(xticks)
        axis.set_ylim(0.0, 1.0)
        axis.set_yticks(yticks)
        axis.grid(True)

        rect_height = 0.14
        rect = Rectangle(
            (0.0, 1.0),
            1.0,
            rect_height,
            transform=axis.transAxes,
            facecolor="0.92",
            edgecolor="black",
            linewidth=1.2,
            clip_on=False,
        )
        axis.add_patch(rect)
        axis.text(
            0.5,
            1.0 + rect_height / 2,
            rf"$N_{{qubits}}={num_qubits},\ N_{{par}}={num_parallel}$",
            ha="center",
            va="center",
            fontsize=16,
            fontweight="bold",
            transform=axis.transAxes,
            clip_on=False,
        )

    legend_axis = axes[
        num_parallel_values.index(num_parallel_values[0]),
        num_qubits_values.index(num_qubits_values[-1]),
    ]
    legend_axis.legend(loc="center right", bbox_to_anchor=(0.98, 0.5), frameon=True)

    fig.tight_layout()
    return _save_or_show(fig, output_path, show)


def plot_experiment_2_from_npz(
    input_path: str | Path,
    output_path: str | Path | None = None,
    show: bool = False,
) -> plt.Figure:
    """Create the reliability-versus-coherence-time figure for experiment 2."""
    _configure_matplotlib()

    data = np.load(input_path, allow_pickle=True)
    coherence_times_values = data["coherence_times_values"]
    fidelities = data["fidelities"].tolist()
    num_qubits_values = data["N_qubits_list"].tolist()
    num_parallel_values = data["N_parallel_list"].tolist()
    reliabilities = data["reliabilities"]

    fig, axes = plt.subplots(
        len(num_parallel_values),
        len(num_qubits_values),
        figsize=(18, 10),
    )
    axes = np.atleast_2d(axes)
    plt.subplots_adjust(
        left=0.06,
        right=0.97,
        top=0.93,
        bottom=0.10,
        hspace=0.45,
        wspace=0.35,
    )

    colors = plt.cm.viridis(np.linspace(0.0, 1.0, len(fidelities)))
    markers = ["o", "s", "^", "D", "P", "X"]

    for row_index, num_parallel in enumerate(num_parallel_values):
        for col_index, num_qubits in enumerate(num_qubits_values):
            axis = axes[row_index, col_index]

            for fidelity_index, fidelity_threshold in enumerate(fidelities):
                axis.plot(
                    coherence_times_values * 1e6,
                    reliabilities[row_index, col_index, fidelity_index, :],
                    color=colors[fidelity_index],
                    marker=markers[fidelity_index % len(markers)],
                    label=rf"$F_{{th}}={fidelity_threshold:.2f}$",
                )

            axis.set_xlabel(r"Coherence time ($\tau$) [$\mu$s]")
            axis.set_ylabel(r"Reliability ($R$)")
            axis.set_ylim(0.0, 1.0)
            axis.grid(True)

            rect_height = 0.14
            rect = Rectangle(
                (0.0, 1.0),
                1.0,
                rect_height,
                transform=axis.transAxes,
                facecolor="0.92",
                edgecolor="black",
                linewidth=1.2,
                clip_on=False,
            )
            axis.add_patch(rect)
            axis.text(
                0.5,
                1.0 + rect_height / 2,
                rf"$N_{{qubits}}={num_qubits},\ N_{{par}}={num_parallel}$",
                ha="center",
                va="center",
                fontsize=16,
                fontweight="bold",
                transform=axis.transAxes,
                clip_on=False,
            )

            if row_index == 0 and col_index == len(num_qubits_values) - 1:
                axis.legend(loc="center left", bbox_to_anchor=(0.02, 0.5), frameon=True)

    fig.tight_layout()
    return _save_or_show(fig, output_path, show)


def plot_experiment_3_from_folder(
    input_dir: str | Path,
    output_path: str | Path | None = None,
    show: bool = False,
) -> plt.Figure:
    """Create the maximum-distance figure for experiment 3."""
    _configure_matplotlib()

    folder = Path(input_dir)
    files = list(folder.glob("*_Npar*_Fth*.npz"))
    if not files:
        raise FileNotFoundError(f"No experiment-3 NPZ files were found in {folder}")

    num_parallel_values = sorted(
        {
            int(file.stem.split("_Npar")[1].split("_Fth")[0])
            for file in files
        }
    )
    fidelity_values = sorted(
        {
            float(file.stem.split("_Fth")[1])
            for file in files
        }
    )

    fig, axes = plt.subplots(
        len(num_parallel_values),
        len(fidelity_values),
        figsize=(18, 9),
        sharex=True,
        sharey=True,
    )
    axes = np.atleast_2d(axes)

    line_styles = {"fiber_nv": "-", "fiber_ion": ":", "fso_nv": "--"}
    colors = {"fiber_nv": "tab:green", "fiber_ion": "tab:red", "fso_nv": "tab:orange"}
    labels = {
        "fiber_nv": "Fiber + NV center",
        "fiber_ion": "Fiber + trapped ion",
        "fso_nv": "FSO + NV center",
    }
    markers = ["o", "s", "^", "D", "v", "P", "X"]

    for row_index, num_parallel in enumerate(num_parallel_values):
        for col_index, fidelity_threshold in enumerate(fidelity_values):
            axis = axes[row_index, col_index]
            matching_files = sorted(folder.glob(f"*_Npar{num_parallel}_Fth{fidelity_threshold:.2f}.npz"))

            for file in matching_files:
                case_name = file.stem.split("_Npar")[0]
                data = np.load(file)
                d_max_matrix = data["d_max_matrix"]
                target_reliability_values = data["R_th_values"]
                num_qubits_values = data["Nqubit_list"]

                for qubit_index in range(len(num_qubits_values)):
                    valid_mask = np.isfinite(d_max_matrix[qubit_index]) & (d_max_matrix[qubit_index] > 0.0)
                    if not np.any(valid_mask):
                        continue

                    axis.plot(
                        d_max_matrix[qubit_index][valid_mask],
                        target_reliability_values[valid_mask],
                        linestyle=line_styles.get(case_name, "-"),
                        color=colors.get(case_name, "tab:blue"),
                        marker=markers[qubit_index % len(markers)],
                        markevery=max(1, np.count_nonzero(valid_mask) // 8),
                        markersize=5,
                        linewidth=1.1,
                    )

            axis.set_xscale("log")
            axis.grid(True, which="both", linestyle="--", alpha=0.6)

            rect = Rectangle(
                (0.0, 1.01),
                1.0,
                0.09,
                transform=axis.transAxes,
                facecolor="0.92",
                edgecolor="0.6",
                linewidth=0.8,
                clip_on=False,
            )
            axis.add_patch(rect)
            axis.text(
                0.5,
                1.01 + 0.09 / 2,
                rf"$N_{{par}}={num_parallel},\ F_{{th}}={fidelity_threshold}$",
                transform=axis.transAxes,
                ha="center",
                va="center",
                fontsize=13,
                clip_on=False,
            )

    def _decimal_formatter(value: float, _: object) -> str:
        return f"{int(round(value))}"

    for axis in axes.flat:
        axis.xaxis.set_major_formatter(FuncFormatter(_decimal_formatter))
        axis.set_ylim(0.50, 0.96)
        axis.set_yticks(np.arange(0.50, 0.97, 0.05))

    for col_index in range(len(fidelity_values)):
        axes[-1, col_index].set_xlabel(r"Maximum distance $d_{\max}$ [km]")

    axes[0, 0].set_ylabel(r"Target reliability $R_{\mathrm{th}}$")
    axes[-1, 0].set_ylabel(r"Target reliability $R_{\mathrm{th}}$")

    sample_file = next(iter(sorted(folder.glob("*_Npar*_Fth*.npz"))))
    sample_data = np.load(sample_file)
    num_qubits_values = sample_data["Nqubit_list"]

    qubit_handles = [
        plt.Line2D([0], [0], color="k", marker=markers[index], linestyle="None", markersize=7)
        for index in range(len(num_qubits_values))
    ]
    qubit_labels = [rf"$N_{{\mathrm{{qubit}}}}={value}$" for value in num_qubits_values]
    legend_qubits = axes[0, 0].legend(qubit_handles, qubit_labels, loc="upper left", framealpha=0.8)
    axes[0, 0].add_artist(legend_qubits)

    medium_handles = [
        plt.Line2D([0], [0], color=colors[case_name], linestyle=line_styles[case_name])
        for case_name in ["fiber_nv", "fiber_ion", "fso_nv"]
    ]
    medium_labels = [labels[case_name] for case_name in ["fiber_nv", "fiber_ion", "fso_nv"]]
    axes[-1, 0].legend(medium_handles, medium_labels, loc="lower left", framealpha=0.8)

    fig.tight_layout()
    return _save_or_show(fig, output_path, show)