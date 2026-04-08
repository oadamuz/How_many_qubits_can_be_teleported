# Simulator assumptions

This document summarizes the main assumptions of the current simulation baseline.

## Topology

The simulator currently models:

- Alice as the source endpoint;
- Bob as the destination endpoint;
- one intermediate repeater;
- one teleportation stage requiring a fixed number of end-to-end Bell pairs.

## Time model

The execution is slotted. One slot includes:

- classical round-trip communication;
- one entanglement-generation attempt interval;
- Bell-state measurement processing time;
- Pauli-correction time.

## Channel model

The current implementation supports:

- optical fiber links;
- terrestrial free-space optical links.

A scenario uses one link technology for both branches. The repeater can be centered or displaced through the `repeater_position_fraction` parameter.

## Scheduler

Within one branch and one slot, the scheduler can attempt up to `num_parallel` qubits.

When the number of pending qubits is smaller than `num_parallel`, the current baseline can optionally refill the slot by repeating pending qubit identifiers. This behavior is controlled through `allow_slot_refill`. The setting is kept explicit because it affects the interpretation of the parallel-attempt policy.

## Fidelity evaluation

The simulator evaluates the fidelity of every end-to-end Bell pair at the slot in which the last required pair becomes available.

A run is marked as successful only if all qubits satisfy the configured fidelity threshold at that completion time.

## Out of scope

The current baseline does not include:

- purification or distillation;
- multiple repeaters;
- dynamic routing;
- contention among multiple simultaneous applications.
