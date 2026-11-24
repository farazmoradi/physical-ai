# Veeda AI: job postings

*Saved 2026-11-24 from the public Ashby job-board API (`api.ashbyhq.com/posting-api/job-board/veeda-ai`). Most lists are **paraphrased**, not verbatim; the exact wording is in the API's `descriptionPlain` field. Company notes: [`../companies/veeda.md`](../companies/veeda.md).*

**Company (as described in the postings):** "Veeda AI is building the next generation of multimodal foundation world models for Physical AI." A small, fast-moving team from leading AI labs working on AI, robotics and embodied intelligence.

All three roles: **Member of Technical Staff**, Technical Staff department, **Toronto (primary)**, hybrid and remote-eligible, full-time, no compensation listed.

---

## 1. MTS – Simulation

- **Link:** https://jobs.ashbyhq.com/veeda-ai/36412e0a-cc60-497a-8244-c475b4616aa6
- **Locations:** Toronto; also Zürich, California · **Published:** 2026-08-19

**Responsibilities**
- Simulator integration: connect the world models to simulator APIs customers already use (Isaac Lab, CARLA)
- Harness engineering: build a physical-AI counterpart to an LLM coding harness
- Synthetic data generation: own the point where world model and policy close the loop, collecting success and failure cases from both
- Scene and asset pipelines: procedural scene generation and articulated assets in OpenUSD / URDF / MJCF, with automated convex decomposition, inertial properties and QA
- Throughput and determinism: rollouts replayable under a fixed seed and configuration so regressions can be bisected
- Environment API and fidelity: own the interface policy training runs against (Gymnasium-style, Isaac Lab managers) and regression benchmarks scoring task success and divergence from real-hardware traces

**Required**
- Bachelor's or equivalent hands-on experience in CS, graphics, robotics or related
- Built or substantially extended a physics engine or simulation framework (Newton, MuJoCo, PhysX, or proprietary)
- Strong C++ and Python; GPU programming in CUDA, NVIDIA Warp or equivalent
- Fluency in 3D content pipelines (OpenUSD, glTF, meshes, materials, frames, units, inertias)
- Measuring simulation fidelity and closing quantified gaps between simulation and hardware

**Nice to have**
- OpenUSD tooling / Omniverse Kit extensions
- Procedural content generation (Infinigen, Houdini, Blender Geometry Nodes)
- Differentiable simulation or gradient-based system identification
- 3D Gaussian splatting / NeRF pipelines with simulatable outputs
- Sensor modeling from device characterization (lidar, radar, event cameras, tactile)
- Open-source simulation contributions (Newton, MuJoCo Warp, Isaac Lab, mjlab)

---

## 2. MTS – World Models

- **Link:** https://jobs.ashbyhq.com/veeda-ai/9c6dea15-79bf-475c-9629-037f5e9eb4c8
- **Locations:** Toronto; also Zürich, Seattle · **Published:** 2026-09-07

**Responsibilities**
- Model R&D: design, train and scale generative and predictive models across visual and spatial modalities
- Multimodal learning and control: learn from diverse data; incorporate conditioning signals
- Sequence modeling: consistency, robustness and generalization over temporal and spatial structure
- Post-training and efficiency: quality, controllability, compute efficiency
- Evaluation and experimentation: rigorous evaluations and controlled experiments that guide modeling and data decisions
- Research collaboration with data, systems and robotics engineers

**Required**
- PhD in CS, engineering or related, or equivalent experience
- Training foundation models end to end; strong PyTorch; hands-on distributed training
- Designing, running and analyzing experiments from hypothesis through ablation to conclusion
- Building evaluations that reveal model limitations and inform research decisions

**Nice to have**
- Publications or substantial contributions on image, video, 3D or multimodal models
- Learned representations, compression or tokenization for high-dimensional data
- Conditional generation, temporal consistency, long-context modeling
- RL, model-based learning, or embodied AI
- Post-training, distillation, or efficient inference for generative models
- Large-scale heterogeneous visual or sensor datasets
- Open-source ML / research infrastructure

---

## 3. MTS – ML Data

- **Link:** https://jobs.ashbyhq.com/veeda-ai/cff4c53f-b4b6-43c8-9437-40d66cefa263
- **Locations:** Toronto; also Zürich, Seattle, California · **Published:** 2026-09-08

**Responsibilities**
- ML methods for data selection, enrichment, annotation and quality assessment
- End-to-end ownership from problem formulation through deployment and continuous improvement
- Reliable workflows over large real-world datasets; scalable synthetic-data pipelines
- Measuring data quality and its effect on model performance
- Failure analysis and feedback to improve data processing
- Producing and evaluating labels: captions, camera poses, depth maps, segmentation masks
- Research collaboration

**Required**
- Master's or PhD in CS, engineering or related, or equivalent hands-on experience
- Original ML methods shown through peer-reviewed publications or substantial research with rigorous validation
- Owning the full lifecycle of an ML method, including at large scale
- Strong Python and PyTorch; training, adapting and evaluating models
- Controlled experiments, metrics, error analysis
- Strong software engineering: reproducibility, reliability, maintainable code

**Nice to have**
- Publications in computer vision, robotics or related ML with substantial personal contribution
- Scaling ML inference and data processing with distributed tools
- Optimizing large-scale inference / data-processing workflows
- Distributed data pipelines over hundreds of TB (idempotency, backfills, schema evolution)

---

## Fit notes (Faraz)

| Role | Fit | Why |
|---|---|---|
| World Models | Medium to strong | Post-training, distillation, efficient inference and evaluation design match the Qlik work. Gaps: video/3D pretraining, distributed multi-GPU training; publications are in other fields |
| ML Data | Medium to strong | MSc + two peer-reviewed papers; evaluation and data pipelines; synthetic data (RLHF distillation). Gap: vision labeling (depth, pose, segmentation) |
| Simulation | Weaker for now | Needs physics-engine, C++, CUDA and OpenUSD depth. Exception: the "harness for physical AI" line matches the agent-harness work and the robot harness planned in this repo |

The world-model ↔ policy loop Veeda describes matches the project in `plans/world-models-proposal.md`.
