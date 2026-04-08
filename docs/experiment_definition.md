# Experiment definition

This repository includes three predefined scenario groups aligned with the current paper workflow.

## Experiment 1

Purpose:

- evaluate reliability as a function of the target fidelity threshold.

Typical sweep dimensions:

- `num_qubits in {2, 4, 8}`
- `num_parallel in {1, 4}`
- `distance_km in {0.25, 0.50, 0.75, 1.00, 1.25}`
- `fidelity_threshold` sweep
- fixed memory coherence time

## Experiment 2

Purpose:

- evaluate reliability as a function of memory coherence time.

Typical sweep dimensions:

- fixed `distance_km`
- coherence-time sweep
- `num_qubits in {2, 4, 8}`
- `num_parallel in {1, 4}`
- selected fidelity-threshold values

## Experiment 3

Purpose:

- identify feasibility regions and summarize the maximum number of teleportable qubits under reliability and fidelity constraints.

Typical sweep dimensions:

- distance sweep
- multiple memory regimes
- fiber and FSO links
- `num_parallel in {1, 2, 4}`
- selected fidelity-threshold values

The current package exposes grid builders for these scenario groups so that the simulation core remains independent from paper-specific orchestration.
