# ADR 0001 — Synthetic perimeter event processing

Status: accepted for the public portfolio demonstration.

## Context

A public repository should let reviewers inspect the engineering design and reproduce behavior without access to company systems, cameras or customer data.

## Decision

Caller-provided track metadata exercises dwell thresholds, per-camera cooldown, deduplication and freshness. The SVG endpoint is a synthetic illustration; there is no live camera stream or detector in this repository. ROI is configuration, not spatial filtering.

## Consequences and limits

Real integration would require an authorized detector, spatial validation, authentication, bounded track state and data retention. Events require human review; presence alone does not imply wrongdoing.

## Verification

Run `python -m unittest discover -s tests -v` after installing `requirements-dev.txt`. The suite validates deterministic behavior; it is not a production performance, security or accuracy benchmark.
