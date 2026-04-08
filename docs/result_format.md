# Result format

The package distinguishes between per-run and per-batch outputs.

## Per-run result

A `SimulationRunResult` contains:

- `success`
- `completion_slot`
- `completion_time_s`
- `branch_a_success_slots`
- `branch_b_success_slots`
- `final_fidelities`
- `failure_reason`

## Batch result

A `SimulationBatchResult` contains:

- `reliability`
- `total_runs`
- `successful_runs`
- `completed_runs`
- `run_results`
- `metadata`

## JSON export

The JSON export produced by `save_batch_summary_json` stores:

- scalar reliability summary;
- free-form scenario metadata;
- full per-run details when available.

## NPZ export

The NPZ export produced by `save_batch_summary_npz` stores a compact scalar summary and metadata. It is intended for quick post-processing pipelines.
