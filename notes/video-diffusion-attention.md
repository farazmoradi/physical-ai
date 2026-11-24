# Notes: video diffusion attention (watching together)

Video: https://www.youtube.com/watch?v=hORDMRY_bZ0 (section "Bidirectional Diffusion", ~20:00)

## Spacetime patches → tokens
- A video is T × H × W × 3 (frames × height × width × RGB).
- A **spacetime patch** is a small cube cut from the video: the same 16×16 pixel square across 4 consecutive frames → 16×16×3×4 = 3,072 numbers.
- A learned linear layer turns each patch into one **token** (one vector).
- In this example: 48 frames at 480×832 → 12 × 30 × 52 = **18,720 tokens** (1,560 per 4-frame slice).

## Attention map
- An 18,720 × 18,720 matrix per head per layer. Row = asking token (query), column = token being looked at (key).
- "Attends to" = pulls information from. Bright = takes a lot from that token.
- Taking one row and reshaping its 18,720 values to 12 × 30 × 52 gives a heatmap over the frames.
- Heads specialize on their own during training (nobody assigns roles):
  - Layer 9 head 26: same spatial location over time (diagonal stripes); a floor patch attends to the floor.
  - Layer 3 head 2: a ball patch attends to the ball in all 12 frames → object tracking across time.
  - Neuroscience analogy: like neurons developing tuning curves.

## Bidirectional vs causal
- **Bidirectional:** the full matrix is filled; every slice sees past and future slices. Whole clip denoised at once → high quality, but fixed-length, not interactive.
- **Causal:** the upper-right triangle is masked out (dark); a slice sees only itself and earlier slices. It is **block-causal** (a staircase): tokens inside the same slice still see each other fully.
- **Causal mask vs teacher forcing** (two different ideas that work together):
  - Causal mask = a token can't look at future tokens.
  - Teacher forcing = during training, the past is the *real* data, not the model's own predictions. Combined with the mask, every position is trained in parallel in one pass (LLMs do exactly this).
  - At generation time the model must use its *own* past outputs, which it never saw in training → errors compound ("exposure bias"). Self-Forcing trains on its own rollouts to fix this.
- **Why it matters for world models / robots:** an interactive model must generate frame t+1 from the past plus an action, without seeing the future. So world models (Genie-style, Dreamer 4, CausVid / Self-Forcing) use causal attention. Generating from your own earlier predictions → errors accumulate → **drift** over long rollouts.
