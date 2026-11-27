"""Convert a LeWorldModel Hugging Face checkpoint to the current stable-worldmodel format.

The HF mirrors (e.g. quentinll/lewm-pusht) store the ViT encoder with older
transformers parameter names (encoder.encoder.layer.N.attention.attention.query...),
while the installed stable-worldmodel builds a ViT with newer names
(encoder.layers.N.attention.q_proj...). This script renames the keys, loads the
weights strictly, and writes:
  $STABLEWM_HOME/checkpoints/<env>_lewm/{weights.pt, config.json}  (for swm.wm.utils.load_pretrained)
  $STABLEWM_HOME/<env>/lewm_object.ckpt                            (for le-wm eval.py)

Usage:  python scripts/convert_lewm_hf.py pusht
"""

import json
import re
import shutil
import sys
from pathlib import Path

import torch
from hydra.utils import instantiate

RENAMES = [
    (r"^encoder\.encoder\.layer\.(\d+)\.attention\.attention\.query\.", r"encoder.layers.\1.attention.q_proj."),
    (r"^encoder\.encoder\.layer\.(\d+)\.attention\.attention\.key\.", r"encoder.layers.\1.attention.k_proj."),
    (r"^encoder\.encoder\.layer\.(\d+)\.attention\.attention\.value\.", r"encoder.layers.\1.attention.v_proj."),
    (r"^encoder\.encoder\.layer\.(\d+)\.attention\.output\.dense\.", r"encoder.layers.\1.attention.o_proj."),
    (r"^encoder\.encoder\.layer\.(\d+)\.intermediate\.dense\.", r"encoder.layers.\1.mlp.fc1."),
    (r"^encoder\.encoder\.layer\.(\d+)\.output\.dense\.", r"encoder.layers.\1.mlp.fc2."),
    (r"^encoder\.encoder\.layer\.(\d+)\.", r"encoder.layers.\1."),  # layernorm_before/after
]


def rename(key: str) -> str:
    for pattern, repl in RENAMES:
        new, n = re.subn(pattern, repl, key)
        if n:
            return new
    return key


def main(env: str) -> None:
    import stable_worldmodel as swm

    home = Path(swm.data.utils.get_cache_dir())
    src = home / f"hf_{env}"
    cfg = json.loads((src / "config.json").read_text())
    sd = torch.load(src / "weights.pt", map_location="cpu", weights_only=False)
    sd = {rename(k): v for k, v in sd.items()}

    model = instantiate(cfg)
    model.load_state_dict(sd, strict=True)  # fails loudly if anything is still off
    model.eval()

    ckpt_dir = home / "checkpoints" / f"{env}_lewm"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), ckpt_dir / "weights.pt")
    shutil.copy(src / "config.json", ckpt_dir / "config.json")

    obj = home / env / "lewm_object.ckpt"
    obj.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model, obj)

    n = sum(p.numel() for p in model.parameters())
    print(f"OK: {n / 1e6:.1f}M params -> {ckpt_dir} and {obj}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "pusht")
