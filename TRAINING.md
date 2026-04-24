# NIKI AI - Training Configuration

## Phase 1: Training Setup

### Cloud GPU Providers

| Provider | GPU | Price | URL |
|----------|-----|-------|-----|
| RunPod | A100 80GB | $1.89/hr | runpod.io |
| Vast.ai | A100 80GB | ~$1.10/hr | vast.ai |
| TensorDock | A100 80GB | ~$1.65/hr | tensordock.com |

**Start with**: RunPod (easier UX), then Vast.ai (cheaper)

---

### Training Frameworks

| Framework | URL | Notes |
|-----------|-----|-------|
| lit-gpt | github.com/Lightning-AI/lit-gpt | Clean, from-scratch |
| nanogpt | github.com/karpathy/nanogpt | Educational, Rust |
| axolotl | github.com/axolotl-ai/axolotl | Full-featured |

**Installed**: See `scripts/` for local training code

---

### Quick Start

```bash
# 1. Get cloud GPU (RunPod)
#    - Sign up at runpod.io
#    - Deploy pod with PyTorch image
#    - Connect via SSH

# 2. Clone training framework
git clone https://github.com/Lightning-AI/lit-gpt.git
cd lit-gpt

# 3. Download base model
python scripts/download.py --model_id mistralai/Mistral-7B-v0.1

# 4. Train with custom data
torchrun \
  --nproc_per_node=1 \
  lit_gpt/pretrain.py \
  --train_data_path /data/training \
  --eval_data_path /data/validation \
  --config config/7b.yaml
```

---

### Training Config (7B Model)

```yaml
# config/7b.yaml
model:
  name: 7b
  d_model: 4096
  n_heads: 32
  n_layers: 32
  d_ff: 14336
  vocab_size: 50304
  max_seq_len: 2048

training:
  batch_size: 1
  gradient_accumulation: 64
  max_steps: 10000
  learning_rate: 1e-4
  warmup_steps: 1000
  min_lr: 1e-5
  weight_decay: 0.1
  precision: bf16

data:
  train_tokens: 1000000000000  # 1T tokens
  eval_pct: 0.001  # 0.1% for validation
```

---

### Data Sources for Pre-training

| Dataset | Tokens | URL |
|---------|--------|-----|
| The Stack | 1T | huggingface.co/datasets/bigcode/the-stack |
| RedPajama | 1.3T | huggingface.co/datasets/togethercomputer/RedPajamaData |
| SlimPajama | 297B | huggingface.co/datasets/cerebras/SlimPajama-627B |

---

### Cost Estimates (Cloud GPU)

| Model | GPU | Time | Cost |
|------|-----|------|------|
| 1B | T4/RTX 4090 | ~2 hours | ~$1 |
| 7B | A100 80GB | ~3-7 days | $150-500 |
| 7B (LoRA) | A100 40GB | ~1 day | ~$50 |