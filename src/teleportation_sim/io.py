"""Input and output helpers for simulation results."""

from __future__ import annotations

from datetime import UTC, datetime
import json
from pathlib import Path
from typing import Any

import numpy as np

from teleportation_sim.types import SimulationBatchResult


def _to_serializable(value: Any) -> Any:
    """Convert nested values to JSON-serializable Python types."""
    if isinstance(value, dict):
        return {str(key): _to_serializable(inner_value) for key, inner_value in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_serializable(inner_value) for inner_value in value]
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    return value



def save_batch_summary_json(batch_result: SimulationBatchResult, output_path: str | Path) -> None:
    """Save a human-readable JSON summary of a batch result."""
    output = {
        "reliability": batch_result.reliability,
        "total_runs": batch_result.total_runs,
        "successful_runs": batch_result.successful_runs,
        "completed_runs": batch_result.completed_runs,
        "metadata": batch_result.metadata,
    }
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(_to_serializable(output), indent=2), encoding="utf-8")



def save_batch_summary_npz(batch_result: SimulationBatchResult, output_path: str | Path) -> None:
    """Save a compact NPZ summary of a batch result."""
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        target,
        reliability=batch_result.reliability,
        total_runs=batch_result.total_runs,
        successful_runs=batch_result.successful_runs,
        completed_runs=batch_result.completed_runs,
    )



def save_experiment_summary_json(summary: dict[str, Any], output_path: str | Path) -> None:
    """Save one JSON file containing experiment-level metadata and summaries."""
    payload = {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        **summary,
    }
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(_to_serializable(payload), indent=2), encoding="utf-8")



def save_npz(output_path: str | Path, **arrays: Any) -> None:
    """Save one NPZ file, creating the parent directory when needed."""
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    np.savez(target, **arrays)
