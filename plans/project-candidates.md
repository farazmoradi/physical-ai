# Project candidates

Running list of project ideas that come out of reading papers. Each entry: the gap, the plan, compute, and fit. Add new candidates as more papers are explored; pick one (or merge some) later.

| # | Candidate | Source | Compute | Status |
|---|---|---|---|---|
| 1 | Fine-tuned small model vs frontier models on GlyphBench | [GlyphBench](../papers/glyphbench.md) | API (Mac) + NVIDIA GPU for RL | Idea |

---

## 1. Fine-tuned small model vs frontier models on GlyphBench

**Source:** GlyphBench (arXiv 2609.34214), notes in `papers/glyphbench.md`. Code: https://github.com/VmaxAI/glyphbench

### The gap
The paper never compares a fine-tuned model with closed models on the same tasks:
- Closed models (GPT-5.6 Luna/Terra/Sol, GPT-6-Astra, Opus 5) were only tested **zero-shot**, and only on full Craftax and BALROG. They were never run on the 303-task standard benchmark.
- RL training was only on **Qwen3.5-4B**, compared against its own base and math/code-RL versions (multitask: held-out return 0.012 → 0.319; Reasoning Gym: 56.0% → 63.5%).
- So it is unknown whether RL on games closes the gap with frontier models, and at what cost per episode.

### Plan
1. **Harness** (on the Mac, no GPU): build my own LLM harness over GlyphBench's `make_env` / `reset` / `step` API.
   - v0 Basic: rules + last N frames, one action per turn (should roughly match the paper's Basic).
   - v1 Memory: tools that touch only the model's own notes (`write_note`, `read_notes`, `mark_landmark`, `update_plan`). These keep results comparable with the paper.
   - v2 Reflection: lessons carried across episodes of the same task (report separately).
   - v3 Code/macro track: multi-action macros and code-as-policy, reported separately, because the paper's agents could not run scripts.
   - Off limits: reading environment state that isn't in the text observation.
2. **Frontier models, zero-shot:** Claude (and others) with v0/v1 on a subset of the paper's 100-task training mixture, held-out seeds.
3. **Fine-tuned open model:** Qwen3.5-4B using their published Prime-RL recipe (`configs/rl/qwen35-4b-glyphbench`), or LoRA + GRPO on a smaller mixture.
4. **Compare on the same tasks, seeds and harness:** return with confidence intervals, tokens per episode, turns per episode, parser failure rate, cost per episode.

### Start small
The paper's episodes used 600k to 2M tokens each, and the full benchmark is 7,575 episodes. Begin with 1 suite (MiniGrid or Classics), about 10 tasks, 5 seeds, harness A vs B. Scale up only to the parts that are interesting.

### Compute
- Steps 1–2: Mac + API calls. The standard games are pure Python/NumPy.
- Step 3: NVIDIA GPUs. Their recipe targets Linux and multiple GPUs, so it depends on Modal / Lambda credits or Lor beta access (see `plans/one-shot-benchmark.md` compute section).

### Expected result
A small RL-trained model may match or beat a frontier model on some suites at a fraction of the cost, and lose badly on others. That gives a map of where specialization pays off.

### Fit
- Matches my background: GRPO/LoRA post-training and eval frameworks.
- Connects to the robot direction: "small specialized policy vs large general model + harness" is the same question robot learning faces. Harness memory and tool design carries over to the VLM-agent + tools baseline in the one-shot imitation benchmark, and the `reset / act / judge / repeat over seeds` loop is the same.
