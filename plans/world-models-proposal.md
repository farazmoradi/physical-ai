# World models for robotics: landscape, research proposal, and 1:1 course plan

*Drafted 2026-11-23. Landscape facts come from web search; several sources disagree on dates. Check the primary papers and announcements before citing.*

---

## Part 1. Where world models are now (late 2026)

### What a world model is, in one line
A model that predicts **what happens next given the current state and an action**: `(observation_t, action_t) → observation_t+1`, sometimes with reward or success too. A robot or car can then "imagine" outcomes before acting, train inside it, or be tested inside it.

### The three architecture families

| Family | How it works | Examples (2025–2026) | Strengths / weaknesses |
|---|---|---|---|
| **1. Pixel / video generative** | Diffusion or autoregressive transformer generates future video frames, conditioned on actions, text, or layout | Genie 3 → **Genie 4** (DeepMind, announced Oct 27 2026), **NVIDIA Cosmos 3** (open weights, Jun 2026), **Wayve GAIA-3/GAIA-4**, **Waymo World Model** (built on Genie 3, camera + lidar, Feb 2026), RoboWorld (on Wan2.1), OSCAR | Photorealistic and human-checkable; very expensive; can drift, ignore the action, or "hallucinate success" |
| **2. Latent predictive (JEPA-style)** | Predict the *embedding* of the future, not the pixels. Plan or score in latent space | **V-JEPA 2 / 2-AC** (Meta; 2.1 reported Mar 2026), LeWorldModel, VLA-JEPA, StageWAM | Much cheaper and more robust; can't be inspected visually; needs a decoder or probe to check |
| **3. World-Action Models (WAMs)** | One network predicts both future frames/latents **and** the robot's actions. The world model becomes part of the policy | Cosmos Policy, Genie Envisioner, Motubrain, GreenWAM, Fast-WAM (world model only at training time), **π0.7** (Physical Intelligence, Apr 2026: generates images of intermediate steps) | The 2026 trend in manipulation. Open question: does the predicted future actually help the action, or is it decoration? ("Plausible Future, Wrong Choice", 2026) |

Also important, from RL: **Dreamer-style latent models** (DreamerV3, Dreamer 4) that train a policy entirely inside an imagined world. These are small enough to train on one GPU.

### Where people actually use them

1. **Evaluating policies without real robots or cars**. This is the most mature use today.
   - Wayve GAIA-3 is explicitly aimed at offline evaluation. GAIA-4 adds radar and runs Wayve's driver closed-loop inside the model for safety testing.
   - Waymo's World Model converts ordinary dashcam footage into scenarios its driver can be tested in.
   - Manipulation: RoboWorld, PiL-World, StressDream (generating stress tests), DreamTrue (making the model actually follow actions).
2. **Generating training data**: rare or dangerous scenarios (crashes, edge cases), and new visual variations of demos (lighting, textures).
3. **As part of the policy** (WAMs, π0.7): predict the future, then act toward it.
4. **Planning**: V-JEPA 2-AC style, search over actions in latent space to reach a goal image.

**Reality check:** MIT Technology Review (Oct 2026) argues these advances are still far from everyday deployment. The hard, unsolved parts are action faithfulness, long-horizon drift, and knowing *when* to trust the model.

### How this maps to the companies in `companies/`

| Company | World-model connection |
|---|---|
| **Veeda AI** | Pure world-model company: generative simulators for training and testing robots |
| **WorldEngine** | Data flywheel; world models are a way to multiply "physical experience" |
| **Kite ML** | Sim evals with pass/fail verdicts, dataset relighting (generative augmentation), real-to-sim twins. A learned world model is the natural next step for both evals and augmentation |
| **Shiraz AI** | One-demo learning; a world model could generate variations of the single demo, or check a plan before the robot executes it |
| **KavAI** | World model over industrial *sensor streams*, not video. Closest to your ECG/PPG time-series background |

**The common thread:** every one of them needs a way to **trust a robot policy before it ships**. That is the gap your evaluation background fits.

---

## Part 2. Research proposal

### Title
**When can a learned world model be trusted to evaluate a robot policy?**

### Motivation
Industry (Wayve, Waymo, Kite, 1X) is moving policy evaluation into learned world models because real-world testing is slow and costly. But a world model that looks realistic can still **rank policies wrongly**: it may ignore the action, drift over long horizons, or render success that would not happen. No cheap, reproducible setting exists where you can measure this against ground truth.

### Research questions
1. **Ranking fidelity:** Given N policies of known quality, how well does success *inside* the world model correlate (Spearman ρ, pairwise accuracy) with true success?
2. **Failure modes:** Which errors break ranking most: action-ignoring, long-horizon drift, or optimistic "hallucinated success"? How does that change with horizon length and policy quality?
3. **Fixes:** Which cheap interventions improve ranking? Candidates:
   - training on *off-policy and failure data*, not only expert demos
   - counterfactual action augmentation (same state, different actions)
   - re-anchoring every K steps to real observations
   - latent (JEPA/RSSM) vs pixel prediction at equal compute
   - an uncertainty score that flags "don't trust this rollout"

### Why this setting is feasible
Use a **simulator as ground truth**: train the world model on simulator data, then compare world-model verdicts with the simulator's real verdicts. No robot needed, everything is measurable, and it scales down to small compute.

### Method
1. **Environment** (pick one first):
   - *Manipulation:* MuJoCo pick-and-place, reusing the harness planned in `plans/one-shot-benchmark.md` (runs on the M1).
   - *Driving:* MetaDrive or Duckietown gym (lightweight, CPU-friendly). A driving version connects directly to self-driving and to Paull's Duckietown and driving-simulation work.
2. **Policy zoo:** 10–20 policies of varied quality: scripted, BC at different data sizes or checkpoints, noisy versions, RL at different steps. Ground-truth success comes from the simulator over many seeds.
3. **World models:** start with (a) a DreamerV3-style RSSM at 64×64, then (b) a small latent-diffusion or transformer video model, and optionally (c) a JEPA-style latent predictor. Fine-tuning an open video model (Cosmos) comes later, once GPU credits arrive.
4. **Judge:** a success classifier or VLM that reads the imagined rollout. Calibrate it on real rollouts so judge error is separated from world-model error.
5. **Metrics:** rank correlation, pairwise accuracy, success-rate bias, an action-faithfulness score (does changing the action change the outcome?), and compute cost per evaluation compared with the simulator.

### Expected contributions
- A small open benchmark: "world model as evaluator", with ground truth, a policy zoo, and metrics.
- An empirical map of which world-model errors actually break policy ranking.
- One or two cheap interventions that measurably improve ranking fidelity.
- It extends cleanly to real robots (SO-101 via LeRobot) or real driving logs later.

### Compute
- Weeks 1–6: M1 + CPU (MuJoCo/MetaDrive, small RSSM at low resolution).
- Weeks 7+: one NVIDIA GPU (Modal, Lambda Research Grant, or a used RTX 3090) for video models.

### Risks
- A tiny world model is too poor to rank anything. *Mitigation:* that is itself a data point; scale resolution and capacity step by step and plot fidelity vs compute.
- Judge noise dominates. *Mitigation:* calibrate the judge separately, and also report scores from the simulator-state oracle.

---

## Part 3. Other project options (shortlist)

| # | Project | Fits | Company link |
|---|---|---|---|
| **A** | **World model as policy evaluator** (above). *Recommended flagship* | Eval-framework experience, harness work already planned | Wayve, Kite, Veeda |
| B | **Demo multiplication for one-shot imitation**: use a world model or video model to generate variations of one demo, and measure the gain in success | Extends `one-shot-benchmark.md` | Shiraz, Kite (relighting) |
| C | **Small-scale self-driving with a world model**: Duckietown/MetaDrive, a learned world model for scenario generation and closed-loop testing, the policy deployed on an edge board (Jetson / RPi) | Embedded C / on-device background, self-driving interest | Wayve; Paull's lab (Duckietown) |
| D | **World model over sensor time series**: predict industrial or physiological signals under interventions, with anomaly detection as the "evaluation" | ECG/PPG and neuroscience background | KavAI |
| E | **Fine-tune a small VLA with GRPO, using world-model rollouts as the reward environment** | GRPO / LoRA production experience | WorldEngine (post-training) |

A and C combine well: run A in the driving environment from C, and you have a self-driving project with an industry-relevant question.

---

## Part 4. 1:1 course plan (12 weeks, ~10–12 h/week)

Format: each week has **read** (2–3 papers), **build** (one runnable milestone), and **report** (a one-page note: what I did, results, next questions). The reports are what a supervisor would review.

| Week | Theme | Read | Build |
|---|---|---|---|
| 1 | Foundations | Ha & Schmidhuber "World Models" (2018); LeCun "A Path Towards Autonomous Machine Intelligence"; a 2026 survey ("World Model for Robot Learning", arXiv 2605.00080) | Set up env (MuJoCo or MetaDrive); random + scripted policy; log trajectories |
| 2 | Latent dynamics + RL | PlaNet, DreamerV3, Dreamer 4 | Train a small RSSM on logged data; visualize open-loop predictions |
| 3 | Planning in latent space | TD-MPC2, V-JEPA 2-AC | MPC/CEM planner on your RSSM; compare with the scripted policy |
| 4 | Video generation basics | DDPM, latent diffusion, DiT; flow matching | Tiny action-conditioned video diffusion model at 64×64 |
| 5 | Big generative world models | Genie / Genie 3, Cosmos tech report, GAIA-2/3 | Policy zoo: 10+ policies with ground-truth success |
| 6 | World models as evaluators | RoboWorld, PiL-World, 1X world-model eval posts, Waymo World Model blog | **v0 result:** rank correlation of RSSM-based eval vs simulator |
| 7 | Failure modes | DreamTrue (action faithfulness), StressDream, "Plausible Future, Wrong Choice" | Action-faithfulness and drift metrics; per-horizon analysis |
| 8 | World-action models | Cosmos Policy, π0.7 notes, Fast-WAM, StageWAM | Video model vs RSSM evaluator at matched compute (needs GPU) |
| 9 | Interventions I | Counterfactual / off-policy data papers | Train with failure data + counterfactual actions; re-measure ranking |
| 10 | Interventions II | Uncertainty and ensembles in model-based RL (PETS, MOPO) | Uncertainty flag; ranking on "trusted" rollouts only |
| 11 | Toward the real world | LeRobot / SO-101 papers, real-to-sim (Kite twins, Gaussian splats) | Optional: small real or log-replay test; write up limitations |
| 12 | Write-up | — | Short paper / tech report + open-source repo + 10-minute talk |

**Deliverables:** weekly one-pagers, a public repo (env + policy zoo + world models + metrics), and a final 6–8 page report. The week 6 result is a natural checkpoint to share with a potential supervisor.

---

## Sources
- [World Model for Robot Learning: A Comprehensive Survey (arXiv 2605.00080)](https://arxiv.org/html/2605.00080v1)
- [StageWAM](https://arxiv.org/pdf/2608.10780) · [Motubrain](https://arxiv.org/pdf/2604.27792) · [PRIME W0](https://arxiv.org/pdf/2610.39528) · [RoboCoach](https://arxiv.org/pdf/2609.39685) · [Plausible Future, Wrong Choice](https://arxiv.org/pdf/2610.28431)
- [MIT Technology Review, Oct 2026](https://www.technologyreview.com/2026/10/08/1145923/ai-breakthroughs-in-robotics-wont-change-your-life-any-time-soon/)
- [Genie (Wikipedia)](https://en.wikipedia.org/wiki/Genie_(world_model)) · [Google AI models Oct–Nov 2026](https://trevorheshka.com/blog/google-ai-models-oct-nov-2026/) · [V-JEPA 2 (Meta)](https://ai.meta.com/research/vjepa/) · [36kr: 32 world models](https://eu.36kr.com/en/p/4073451656992641)
- [Wayve GAIA-3](https://wayve.ai/thinking/gaia-3/) · [Wayve GAIA-4](https://wayve.ai/thinking/gaia-4/) · [Waymo World Model blog](https://waymo.com/blog/2026/02/the-waymo-world-model-a-new-frontier-for-autonomous-driving-simulation/)
- [RoboWorld](https://arxiv.org/pdf/2607.01060) · [OSCAR](https://arxiv.org/pdf/2606.04463) · [DreamTrue](https://arxiv.org/pdf/2610.12468) · [StressDream](https://arxiv.org/pdf/2606.00267) · [PiL-World](https://arxiv.org/pdf/2606.05773) · [GreenWAM](https://arxiv.org/pdf/2610.18774)
- [lerobot-lewam (SO-101 world action model)](https://github.com/lukehollis/lerobot-lewam) · [SO-101 VLA benchmarking](https://arxiv.org/pdf/2606.08881) · [SO-101 Bench](https://arxiv.org/pdf/2610.36420)
