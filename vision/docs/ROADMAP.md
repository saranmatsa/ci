# CVI Technical Roadmap — CREED Vision Intelligence

**Document:** CVI-ROADMAP-001  
**Version:** 0.1  
**Status:** Initial — foundation milestone  
**Repository:** saranmatsa/ci  
**Scope:** All CVI development lives under `vision/` at the repository root.

## 1. Context and constraints

- Primary implementation language: **Rust**.
- Remote compute via **Modal** only when necessary (GPU training/inference).
- Absolute Modal credit ceiling: **$30**. Benchmark before expensive workloads; never launch unattended jobs.
- Molmo3 weights are **not assumed available**. CVI builds its own neural architectures and pipeline; Molmo3 is an optional reference/baseline only.
- All downloaded weights and training checkpoints stay **outside Git** (`vision/data/`, `vision/checkpoints/` gitignored).
- Existing repository files are preserved; nothing is moved or overwritten without a technical reason.
- One file at a time: create/modify → commit → push → verify → next file.

## 2. Capability map (from CVI.md)

| # | Capability | Phase (CVI.md) | Dependencies | Compute class |
|---|---|---|---|---|
| 1 | Mathematical engine (linear algebra, geometry, transforms, units) | 7 | — | CPU (local) |
| 2 | Real-time visual runtime (ingestion, timestamps, buffering, scheduling) | 2 | 1 | CPU (local) |
| 3 | Camera & coordinate intelligence (calibration, localization, world frame) | 3 | 1, 2 | CPU (local) |
| 4 | Persistent 4D world-state model (entity registry, relationships, history) | 4 | 1, 2, 3 | CPU (local) |
| 5 | Continuous state estimation (Kalman/factor-graph filtering) | 4 | 1, 3, 4 | CPU (local) |
| 6 | Articulated & mechanical-state intelligence | 5 | 1, 3, 4 | CPU (local) |
| 7 | Physical parameter estimation | 6 | 1, 4, 5 | CPU (local) |
| 8 | Hybrid physical dynamics (numerical solvers, physics interface) | 7 | 1, 3, 4 | CPU (local) |
| 9 | Predictive world model (multi-horizon, uncertainty) | 8 | 1, 4, 5, 8 | CPU + GPU (Modal) |
| 10 | Causal & counterfactual intelligence | 9 | 1, 4, 8 | CPU + GPU (Modal) |
| 11 | Neural architectures (CVI-owned vision encoders/heads) | 7/9 | 1 | GPU (Modal) |
| 12 | Visual experience layer | 12 | 1–11 | CPU + GPU |
| 13 | Integrated continuous operation & benchmarks | 13 | all | CPU + GPU |

## 3. Prioritised milestones

**M1 (foundational, this session):** Rust workspace + `vision-math` crate — validated linear algebra, 3D geometry, coordinate frames, pose types, timestamped state. Zero external compute cost. Blocks nothing downstream; required by every later crate.

**M2:** `vision-stream` crate — camera/video ingestion, frame timestamps, buffering, duplicate/loss detection, frame-drop metrics. CPU-only, local.

**M3:** `vision-geometry` crate — camera intrinsics/extrinsics, calibration, world-coordinate transforms, reprojection. Local.

**M4:** `vision-world` crate — persistent entity registry, 4D world state, relationship graph, temporal history. Local.

**M5:** `vision-estimator` crate — continuous state estimation (Kalman/EKF/UKF), uncertainty propagation. Local.

**M6:** `vision-dynamics` crate — numerical solvers, physics-simulation interface, analytical dynamics. Local + optional Modal for benchmarks.

**M7:** `vision-predict` crate — multi-horizon prediction with uncertainty. Modal for training benchmarks only.

**M8:** Neural architecture + training pipeline (CVI-owned). Modal, strictly budgeted.

**M9:** Integration + full-system benchmarks + visual experience. Modal for eval runs.

Each milestone has defined acceptance criteria, baseline measurements, and held-out test requirements before it is declared complete.

## 4. Repository layout (vision/)

```
vision/
  docs/             ROADMAP.md, PROGRESS.md, acceptance criteria, experiment specs
  crates/           Rust workspace (vision-math, vision-stream, vision-geometry, vision-world, ...)
  modal/            Modal app definitions + cost guardrails
  data/             datasets (gitignored)
  checkpoints/      model weights (gitignored)
  targets/          build output (gitignored)
```

## 5. Success criteria (per milestone)

Quantitative metrics, baselines, and acceptance thresholds are defined per milestone before implementation is declared complete. Test on held-out real-world and simulated data. Never report an unimplemented capability as achieved.

## 6. Immediate next action

Create `vision/crates/Cargo.toml` workspace root and `vision-math` crate with core types + unit tests (M1, step 1).
