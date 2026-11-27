# World models for robotics: landscape, gap-closing plan, and research proposal

*v1 drafted 2026-11-23. **v2 revised 2026-11-24**: reorganized around closing the gaps for the roles in [`../jobs/`](../jobs/) through open-source contributions and public projects. Landscape facts come from web search; several sources disagree on dates. Check primary papers, repos and release notes before citing.*

---

## Part 1. Where world models are now (late 2026)

A world model predicts **what happens next given the current state and an action**: `(observation_t, action_t) → observation_t+1`, sometimes with reward or success too. Robots and cars use it to imagine outcomes, train inside it, or be tested inside it.

### Three architecture families

| Family | How it works | Examples (2025–2026) | Trade-offs |
|---|---|---|---|
| **Pixel / video generative** | Diffusion or autoregressive transformer generates future frames, conditioned on actions, text or layout | Genie 4 (DeepMind, Oct 2026), NVIDIA Cosmos 3 (open weights, Jun 2026), Wayve GAIA-3/4, Waymo World Model, LingBot-World (open), RoboWorld, OSCAR | Realistic, human-checkable; expensive; drift, action-ignoring, "hallucinated success" |
| **Latent predictive (JEPA-style)** | Predict the embedding of the future, not pixels; plan in latent space | V-JEPA 2 / 2-AC (Meta, open weights), LeWorldModel, VLA-JEPA | Cheap, robust; hard to inspect |
| **World-Action Models (WAMs)** | One network predicts future frames/latents **and** actions | Cosmos Policy, Genie Envisioner, Motubrain, Fast-WAM, OpenWAM, π0.7 | 2026 trend in manipulation; unclear how much the imagined future helps the action |

Plus **Dreamer-style latent models** (DreamerV3, Dreamer 4): train a policy entirely in imagination; small enough for one GPU.

### Where they're used
1. **Policy evaluation without real robots or cars.** The most mature use (Wayve GAIA-3/4, Waymo, WorldEval, RoboWorld, PiL-World).
2. **Training data generation**: rare scenarios, visual variations of demos.
3. **Inside the policy** (WAMs).
4. **Planning** in latent space (V-JEPA 2-AC).

**The open-source ecosystem has arrived:** LeRobot v0.6.0 (Jul 2026) added world-model policies (VLA-JEPA, FastWAM, LingBot-VA), a reward-models API, and a way to save what the robot *imagined* next to what actually happened. v0.7.0 shipped Nov 2026. Benchmarks such as **WorldArena** and **WorldEval** and the paper *"From Generation to Simulation: How Far Are World Models from Being True Simulators?"* (2026) show that "can we trust world models?" is now an active question.

### Company map (see `companies/`)
Veeda (world models for robot training/testing), WorldEngine (experience-data flywheel), Kite ML (sim evals, relighting, twins), Shiraz (one-demo learning), KavAI (sensor-stream world models). Common need: **trusting a policy before it ships**.

---

## Part 2. The gaps to close

From the resume vs the AMI and Veeda postings (`jobs/`):

| # | Gap | Asked for by |
|---|---|---|
| G1 | Video / vision / 3D modeling | All five roles |
| G2 | World models, generative models (diffusion, flow), self-supervised learning | AMI ×2, Veeda World Models |
| G3 | Distributed multi-GPU training (DDP/FSDP) | All five |
| G4 | Open-source releases and contributions | AMI ×2, Veeda World Models, Veeda Sim |
| G5 | ML publications in vision / robotics / world models | AMI SWE, Veeda World Models, Veeda ML Data |
| G6 | Vision data labeling + data pipelines at scale | Veeda ML Data |
| G7 | Simulation (MuJoCo / Isaac), C++ / CUDA | Veeda Simulation (largest gap; lowest priority) |

**Already strong:** evaluation frameworks, post-training (SFT/GRPO/distillation), efficient inference, production ML, continuous signal processing, embedded C.

**Strategy:** every activity must leave a **public artifact** (merged PR, repo release, dataset, blog post or paper) that can go on the resume. Depth in one ecosystem beats many drive-by PRs.

---

## Part 3. Open-source contributions

### Primary: Hugging Face **LeRobot** (~3–5 h/week, ongoing)
Why: it's the hub of open robot learning, it now has world-model policies and an imagined-vs-actual comparison, it runs on MuJoCo sims and the SO-101 arm, and it's Python/PyTorch, so you can contribute from day one. Veeda and Kite both build on this stack.

Contribution ladder (check `CONTRIBUTING.md`, open issues and the v0.7.0 release notes first):
1. **Weeks 1–2: get in.** Run the world-model policy examples on a sim env; fix doc or example breakages you hit; answer issues. *Artifact: 1–2 merged small PRs.*
2. **Weeks 3–6: evaluation for world-model policies.** LeRobot can save imagined vs actual futures, but turning that into **metrics** (prediction error over horizon, action faithfulness, drift) is a natural evaluation contribution that plays to your strength. Propose it in an issue first. *Artifact: a merged feature PR.* (G2, G4)
3. **Weeks 7–12: bring your project in.** Upstream the policy-ranking evaluation from Part 4 as a LeRobot example or plug-in. *Artifact: a feature or example PR.* (G4)

### Secondary (pick at most one at a time)
| Repo | What to contribute | Gaps |
|---|---|---|
| **MuJoCo / mjlab / MuJoCo Playground** | Small env or task additions, deterministic-replay tests, MJCF asset fixes | G7, G4 |
| **V-JEPA 2 (Meta)** | Reproduce V-JEPA 2-AC planning at small scale; fix examples; add a small-env fine-tuning recipe | G1, G2 |
| **MetaDrive** (driving) | Scenario or metric additions; useful if going the self-driving route | G7, G4 |
| **NVIDIA Cosmos** (cookbooks) | A post-training recipe on a small robot dataset, once GPU credits arrive | G1, G2, G3 |

---

## Part 4. Flagship project (revised research proposal)

### Title
**WM-Rank: when can a learned world model be trusted to evaluate a robot policy?**

### What changed from v1
- It is now an **open-source library + benchmark** first and a paper second, built to plug into LeRobot and Gymnasium envs.
- It includes a **JEPA-style latent model**, not only RSSM and diffusion, to cover AMI's SSL focus.
- It has an explicit **multi-GPU scaling step** (G3) and a **labeling side project** (G6).
- **Related work to position against:** WorldEval, WorldArena, *From Generation to Simulation* (2026). Our angle: a **cheap, controlled setting with simulator ground truth**, a **policy set of known quality**, **ranking fidelity** as the core metric, and **interventions** that improve it.

### Research questions
1. **Ranking fidelity:** does success inside the world model rank N policies the same way the simulator does (Spearman ρ, pairwise accuracy)?
2. **Failure modes:** which errors break ranking: action-ignoring, long-horizon drift, or optimistic hallucinated success? How does that vary with horizon and policy quality?
3. **Fixes:** failure and off-policy training data, counterfactual actions, re-anchoring every K steps, latent vs pixel at matched compute, an uncertainty flag for untrusted rollouts.

### Setup
- **Environment:** MuJoCo pick-and-place (SO-101 model, LeRobot-compatible) first; MetaDrive as the driving variant.
- **Policy set:** 10–20 policies (scripted, BC at varied data sizes and checkpoints, noisy versions, RL checkpoints) with simulator ground-truth success.
- **World models:** (a) RSSM, (b) JEPA-style latent predictor, (c) small action-conditioned video diffusion or flow model, (d) optionally a LeRobot world-model policy or Cosmos fine-tune.
- **Judge:** a success classifier or VLM on imagined rollouts, calibrated separately from world-model error.
- **Metrics:** rank correlation, pairwise accuracy, success bias, action faithfulness, horizon-wise drift, cost per eval vs the simulator.

### Deliverables
1. `wm-rank` repo: envs, policy set, world models, metrics, one-command reproduction. Released with versions. (G4)
2. Policy-set and rollout datasets on the Hugging Face Hub. (G4, G6)
3. A workshop paper or arXiv tech report. (G5)
4. Upstream PR(s) to LeRobot. (G4)

---

## Part 5. Side projects (each small, each public)

| Project | Size | What | Gaps | Target role |
|---|---|---|---|---|
| **S1. Mini V-JEPA on sim video** | 2–3 wks | Train a small JEPA on MuJoCo/MetaDrive video; probe whether embeddings encode physical state (object positions, velocities). Reuse for planning in WM-Rank | G1, G2 | AMI ×2 |
| **S2. Scaling report** | 1–2 wks | Train the video world model with DDP then FSDP on 2–4 rented GPUs; measure throughput, memory, scaling efficiency; mixed precision, activation checkpointing; blog post | G3 | All |
| **S3. Auto-labeling pipeline for robot video** | 2–3 wks | Label LeRobot datasets with depth (Depth Anything), segmentation (SAM 2), camera pose and captions (VLM); measure label quality with sim ground truth; publish tool + labeled dataset | G1, G6 | Veeda ML Data |
| **S4. Efficient world-model inference** | 1–2 wks | Distill or quantize the video world model for faster rollouts; report evals/sec vs fidelity. Reuses the Fast Mode / distillation skill set | G2, G3 | Veeda World Models, AMI RE |
| **S5. (Optional) Sim fidelity** | ongoing | Deterministic-replay tests and MJCF asset pipeline in MuJoCo; a small CUDA/Warp kernel exercise | G7 | Veeda Sim |

---

## Part 6. Timeline (16 weeks, ~12–15 h/week)

Each week: **read** 2–3 papers · **build** one milestone · **ship** one public thing (PR, commit to a release, blog post) · **one-page report**.

| Weeks | Flagship (WM-Rank) | Open source | Side project | Public output |
|---|---|---|---|---|
| 1–2 | Env + scripted/BC/RL policy set; ground-truth success | LeRobot setup; first doc/bug PRs | — | First LeRobot PR; repo skeleton public |
| 3–4 | RSSM world model; first ranking numbers | Issue + design for world-model eval metrics | S1 Mini V-JEPA | Blog: "Does a tiny world model rank policies correctly?" |
| 5–6 | JEPA latent model in WM-Rank; failure-mode metrics | Eval-metrics PR to LeRobot | S1 wrap-up | **Checkpoint: v0 results** (share with potential supervisor) |
| 7–8 | Video diffusion/flow world model (GPU) | Address PR review | S2 scaling report | Blog: scaling report |
| 9–10 | Interventions: failure data, counterfactuals, re-anchoring, uncertainty | Secondary repo (V-JEPA 2 or MuJoCo) | S3 auto-labeling | Labeled dataset on HF Hub |
| 11–12 | MetaDrive variant; final experiments | Upstream WM-Rank example to LeRobot | S4 efficient inference | `wm-rank` v0.1 release |
| 13–14 | Write-up | — | — | arXiv / workshop submission |
| 15–16 | Buffer: reviews, polish, talk | Maintain PRs | — | 10-min talk + resume update |

### Reading list (by phase)
- **Foundations:** Ha & Schmidhuber 2018; LeCun "Path Towards AMI"; World Model for Robot Learning survey (arXiv 2605.00080)
- **Latent dynamics / planning:** PlaNet, DreamerV3, Dreamer 4, TD-MPC2, V-JEPA 2 / 2-AC
- **Generative:** DDPM, latent diffusion, DiT, flow matching; Genie / Genie 3, Cosmos, GAIA-2/3
- **Evaluation:** WorldEval, WorldArena, RoboWorld, PiL-World, *From Generation to Simulation*, Waymo World Model blog
- **Failure modes / WAMs:** DreamTrue, StressDream, *Plausible Future, Wrong Choice*, Cosmos Policy, Fast-WAM, OpenWAM
- **Uncertainty:** PETS, MOPO

---

## Part 7. What the resume can say after 16 weeks

- *"Built and open-sourced WM-Rank, a benchmark measuring when learned world models can be trusted to evaluate robot policies (RSSM, JEPA and video diffusion models; N policies; simulator ground truth)."* (G1, G2, G4)
- *"Contributor to Hugging Face LeRobot: world-model evaluation metrics, …"* (G4)
- *"Trained video world models with FSDP across 4 GPUs; X× throughput at Y% scaling efficiency."* (G3)
- *"Auto-labeling pipeline (depth, segmentation, pose, captions) for robot video; released labeled dataset on HF Hub."* (G6)
- *"[Paper title], arXiv / workshop 2027."* (G5)

That covers G1–G6 for the AMI Research Engineer and the Veeda World Models and ML Data roles. G7 (Veeda Simulation) stays partial unless S5 grows.

---

## Part 8. Compute

| Phase | Hardware | Cost |
|---|---|---|
| Weeks 1–6 (env, policy set, RSSM, small JEPA, LeRobot PRs) | M1 + CPU | $0 |
| Weeks 7–12 (video world model, interventions, labeling) | 1 × 24 GB GPU (rented 4090/A10/L4, or used 3090) | ~150–300 GPU-h ≈ $100–250 rented |
| S2 scaling report | 2–4 GPUs for a few hours | ~$50–100 |
| Optional Cosmos fine-tune | A100/H100 80 GB | ~$100–300 |

Apply for free credits now (Modal, Lambda Research Grant, Kaggle; see `one-shot-benchmark.md`). Estimates are approximate; check current prices.

---

## Sources
- [World Model for Robot Learning survey (arXiv 2605.00080)](https://arxiv.org/html/2605.00080v1) · [OpenWAM](https://arxiv.org/pdf/2610.07922) · [Open-HumanWAM](https://arxiv.org/pdf/2611.06817) · [From Generation to Simulation](https://arxiv.org/pdf/2608.23070) · [LingBot-World](https://github.com/robbyant/lingbot-world)
- [LeRobot v0.6.0 release post](https://huggingface.co/blog/lerobot-release-v060) · [LeRobot on PyPI](https://pypi.org/project/lerobot/) · [LeRobot v0.6.0 world models (Substack)](https://topicqueue.substack.com/p/lerobot-v060-adds-world-models-reward)
- [StageWAM](https://arxiv.org/pdf/2608.10780) · [Motubrain](https://arxiv.org/pdf/2604.27792) · [Plausible Future, Wrong Choice](https://arxiv.org/pdf/2610.28431) · [MIT Technology Review, Oct 2026](https://www.technologyreview.com/2026/10/08/1145923/ai-breakthroughs-in-robotics-wont-change-your-life-any-time-soon/)
- [Genie (Wikipedia)](https://en.wikipedia.org/wiki/Genie_(world_model)) · [V-JEPA 2 (Meta)](https://ai.meta.com/research/vjepa/) · [Best world models 2026 (LTX)](https://ltx.io/blog/best-world-models)
- [Wayve GAIA-3](https://wayve.ai/thinking/gaia-3/) · [Wayve GAIA-4](https://wayve.ai/thinking/gaia-4/) · [Waymo World Model blog](https://waymo.com/blog/2026/02/the-waymo-world-model-a-new-frontier-for-autonomous-driving-simulation/)
- [RoboWorld](https://arxiv.org/pdf/2607.01060) · [OSCAR](https://arxiv.org/pdf/2606.04463) · [DreamTrue](https://arxiv.org/pdf/2610.12468) · [StressDream](https://arxiv.org/pdf/2606.00267) · [PiL-World](https://arxiv.org/pdf/2606.05773) · [lerobot-lewam](https://github.com/lukehollis/lerobot-lewam)
