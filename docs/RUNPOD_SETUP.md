# RunPod Signup Guide

## Steps

1. **Go to**: https://runpod.io
2. **Sign up**: Email + password OR GitHub OAuth
3. **Verify email**: Check inbox
4. **Add payment**: Credit card (required for GPU access)

---

## GPU Options (for NIKI training)

| GPU | VRAM | Price/hr | Good For |
|-----|-----|---------|---------|
| **A100 80GB** | 80GB | ~$1.89 | 7B full training |
| **A100 40GB** | 40GB | ~$1.29 | 7B QLoRA fine-tune |
| **L40S** | 48GB | ~$0.99 | Budget option |
| **RTX 4090** | 24GB | ~$0.50 | Small models |

**Recommended**: A100 80GB (for 7B training)

---

## Quick Deploy Template

When you deploy a pod:

1. **Template**: Search "PyTorch"
2. **GPU**: Choose A100 80GB
3. **Container size**: 50GB
4. **SSH Access**: Enable

---

## After Deploy

```bash
# Connect via SSH
ssh root@<pod-ip>

# Test GPU
nvidia-smi

# Clone training code
git clone https://github.com/Lightning-AI/lit-gpt.git
```