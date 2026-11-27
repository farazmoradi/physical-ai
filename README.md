# Physical AI company tracker

Notes on companies working in physical AI (robotics, world models, embodied AI).
One file per company in [`companies/`](companies/). Visual side-by-side comparison: [`comparison.html`](comparison.html). Build plan for a Shiraz-style system: [`plans/one-shot-robot-learning.md`](plans/one-shot-robot-learning.md). Robot harness landscape: [`plans/robot-harness-landscape.md`](plans/robot-harness-landscape.md). One-shot benchmark v0: [`plans/one-shot-benchmark.md`](plans/one-shot-benchmark.md). World-models proposal + course plan: [`plans/world-models-proposal.md`](plans/world-models-proposal.md). Saved job postings: [`jobs/`](jobs/) ([AMI](jobs/ami.md), [Veeda AI](jobs/veeda-ai.md)).

| Company | Site | Category | One-liner | Stage / funding |
|---|---|---|---|---|
| [Kite ML](companies/kite-ml.md) | kiteml.com | Cloud robot-learning platform (agent-native) | "The IDE for autonomous robots": plain-English → RL-trained policy with auto pass/fail verdict; LeRobot dataset relighting; real-to-sim MuJoCo twins; sim evals. CLI + MCP server | 2 founders, SF; no disclosed funding |
| [KavAI](companies/kavai.md) | kavai.com | Industrial physical-world foundation model | Adaptive AI model to monitor/predict conditions in industrial settings (robotics, manufacturing, energy) | ~$7.2M reported (PitchBook, incl. a16z); sources conflict |
| [WorldEngine](companies/worldengine.md) | worldengine.ai | Physical AI data infrastructure | "Physical AGI, starting with scaling physical experience 10,000x": capture → structure → train → eval → deploy loop | Seed, Santa Clara, founded 2025 |
| [Veeda AI](companies/veeda.md) | veeda.ai | World models | Foundation models that simulate physical reality so robots can train in virtual environments | $90M+ seed (Aug 2026), Radical + Khosla |
| [Shiraz AI](companies/shiraz.md) | shiraz.ai | Full-stack manufacturing robots | "Robots that learn on the job": robot + foundation model that learns a factory task from one human demo, delivered working on the line | YC S26, 2 founders (ex-Boston Dynamics, Amazon Robotics) |

## Method / caveats

- Last updated: 2026-11-06.
- The company websites could not be fetched directly from the research environment (network policy blocked them), so these notes are built from web search results: company docs/profiles where indexed, press, PitchBook, Crunchbase, Tracxn, etc.
- Data aggregators often disagree; conflicts are called out in each file. Verify before relying on funding/HQ figures.

## Running LeWorldModel (Push-T) on the Mac

LeWorldModel (LeWM, arXiv 2603.19312) reaches **92% (46/50) on Push-T** on the M1 through MPS (the paper reports 96%), at about 3 s per CEM plan.

- Code: `external/le-wm/`, a gitignored clone of lucas-maes/le-wm with its own `.venv`. Local patches: `eval.py` picks cuda → mps → cpu; `config/eval/solver/cem.yaml` sets the device to `mps`.
- Rebuild the venv whenever the repo moves (venvs hardcode their paths):
  `cd external/le-wm && uv venv --python=3.10 && uv pip install "stable-worldmodel[train,env]==0.1.0" h5py hdf5plugin`
- Pin **stable-worldmodel==0.1.0**: 0.1.1 removed `HDF5Dataset`, which le-wm needs.
- `scripts/convert_lewm_hf.py` renames the old HF ViT keys (quentinll/lewm-pusht) to the current names; the output loads strictly (18M params).
- Data lives outside the repo in `~/.stable-wm` (dataset 43 GB, `checkpoints/pusht_lewm/`, episode videos). Always set `STABLEWM_HOME=$HOME/.stable-wm`.
- Run: `cd external/le-wm && source .venv/bin/activate && STABLEWM_HOME=$HOME/.stable-wm python eval.py --config-name=pusht.yaml policy=pusht_lewm` (add `eval.num_eval=2` for a smoke test).
