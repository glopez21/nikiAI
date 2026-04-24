# NIKI AI - Neural Interactive Kinetic Intelligence

> Build, train, and deploy your own AI agents from scratch.

## Overview

NIKI AI is a project to train custom Large Language Models from scratch and deploy specialized AI agents for terminal assistance, homelab container management, and web chatbot interactions.

**Target**: Train 7B parameter model on cloud GPU, fine-tune for specific agents.

---

## Architecture

### Model Architecture

| Component | Choice | Rationale |
|-----------|--------|----------|
| Architecture | Decoder-only Transformer (LLaMA-style) | Most proven, best ecosystem |
| Context Length | 8K | Balance capability vs. VRAM |
| Vocab Size | 32K-64K | Efficient for English/code |
| Params | 7B (base) → 7B-Instruct (fine-tuned) | Run on single A100/H100 |

### Alternative Architectures to Consider

- **Mistral 7B** - Better code understanding, Apache 2.0
- **Qwen 2.5 7B** - Strong multilingual, large context variant available
- **Phi-4** - Microsoft research, efficiency-focused

---

## Training Pipeline

### Phase 1: Pre-training (Foundation Model)

#### Data Sources

| Dataset | Size | Purpose |
|---------|------|---------|
| The Stack v2 | 1T tokens | Code (Apache 2.0) |
| RedPajama | 1.3T tokens | General text |
| SlimPajama | 297B tokens | Deduplicated quality |
| CodeSlimPajama | 338B tokens | Code-focused |
| Your custom data | Variable | Domain-specific |

#### Tokenization

```
Tool: tiktoken (OpenAI) or HuggingFace tokenizer
Encoder: BPE
Vocab: 32,000 - 64,000 tokens
Special tokens: <|im_start|>, <|im_end|>, <|pad|>
```

#### Training Configuration

```yaml
optimization:
  optimizer: AdamW
  learning_rate: 1e-4 (warmup: 1B tokens)
  weight_decay: 0.1
  beta1: 0.9
  beta2: 0.95

batch: 1024 tokens/batch × 2048 gradient accumulation (2M tokens)
sequence_length: 2048 (packed)
precision: BF16 (FP16 backup)

scheduling:
  epochs: ~20 (based on token count)
  warmup_steps: 1000
  min_lr: 1e-5

hardware:
  gpu: A100 80GB x1 or H100 x1
  estimated_time: 3-7 days
  estimated_cost: $200-500 (cloud)
```

#### Training Framework

| Framework | Pros | Cons |
|-----------|------|------|
| **Nanogpt** | Minimal, educational, Rust | Less battle-tested |
| **Axolotl** | Full-featured, LoRA support | GUI-heavy |
| **Megatron-LM** | Scale to multi-GPU | Complex setup |
| **lit-gpt** | Clean, from scratch | Limited features |

**Recommendation**: Start with **lit-gpt** or **Nanogpt** for clarity, upgrade to Axolotl for fine-tuning.

---

### Phase 2: Fine-tuning (Instruction Tuning)

#### Dataset Format (Alpaca-style)

```json
[
  {
    "instruction": "Explain quantum computing",
    "input": "",
    "output": "Quantum computing uses..."
  }
]
```

#### Fine-tuning Data by Agent

| Agent | Dataset Size | Sources |
|-------|--------------|---------|
| Terminal Assistant | 10K-50K | Your shell history, docs, Stack Overflow |
| Homelab Manager | 5K-20K | Docker docs, your infra configs |
| Web Chatbot | 20K-100K | Support docs, FAQ, company data |

#### Fine-tuning Method

| Method | VRAM | Quality | Notes |
|-------|------|--------|-------|
| Full finetune | 28GB+ | Best | Full model training |
| LoRA | 14GB | Good | Rank 16-128, efficient |
| QLoRA | 8GB | Good | 4-bit, most efficient |

**Recommendation**: QLoRA for initial experiments, full fine-tune for production.

---

### Phase 3: RAG Pipeline

#### Components

| Component | Choice |
|-----------|--------|
| Embedding Model | BGE-large-en-v1.5, E5 |
| Vector Database | Qdrant (self-hosted), Weaviate |
| Chunking | Sentence-based, 512-1024 tokens |
| Retrieval | Top-k (k=3-5), similarity threshold |

#### RAG Architecture

```
User Query → Embed → Vector DB Search → Top-k Chunks 
         → Inject into prompt → LLM Generation
```

**Prompt Template**:
```
Context information:
{context}

Question: {question}

Answer based only on the context above.
```

---

## Agent Deployment

### Agent 1: Terminal Assistant (niki-term)

**Purpose**: Code assistance, shell command help, debugging

**Fine-tune Data**:
- Your shell history
- Git documentation
- CLI tool docs (man pages)
- Your code projects

**Interface**: CLI/Terminal

**Capabilities**:
- Explain code snippets
- Generate shell commands
- Debug error messages
- Git workflow assistance

**Deployment**:
```yaml
service: FastAPI + vLLM
endpoint: localhost:8000
interface: zsh plugin / fzf integration
```

---

### Agent 2: Homelab Manager (niki-lab)

**Purpose**: Container management, infrastructure automation

**Fine-tune Data**:
- Docker/Kubernetes docs
- Your docker-compose files
- Ansible playbooks
- Service configs

**Interface**: REST API, CLI

**Capabilities**:
- Container status queries
- Log retrieval
- Service restarts
- Resource monitoring

**Deployment**:
```yaml
service: FastAPI + vLLM
endpoint: localhost:8001
interface: kubectl plugin / custom CLI
tools: Docker API, kubectl
```

---

### Agent 3: Web Chatbot (niki-web)

**Purpose**: User support, FAQ answering

**Fine-tune Data**:
- Support documentation
- FAQ pages
- Product docs
- Knowledge base

**Interface**: Web Widget

**Capabilities**:
- Answer FAQs
- Product guidance
- Troubleshooting steps
- Escalation判断

**Deployment**:
```yaml
service: FastAPI + vLLM
endpoint: localhost:8002
interface: React/Vue widget
tools: Chat history, user context
```

---

## Infrastructure

### Development Environment

```yaml
containers:
  - jupyter: train.ipynb
  - tensorboard: localhost:6006
  - wandb: weights & biases

storage:
  - datasets: /data
  - models: /models
  - checkpoints: /checkpoints
```

### Production Environment

```yaml
serving:
  - vLLM for inference
  - FastAPI for endpoints
  - Redis for chat history
  - Qdrant for RAG

orchestration:
  - Docker Compose (development)
  - Kubernetes (production)
```

---

## Cost Estimation

| Phase | Cloud GPU | Time | Cost |
|-------|----------|------|------|
| Pre-training | A100 80GB | 3-7 days | $200-500 |
| Fine-tuning (×3) | A100 80GB | 1-2 days each | $100-200 each |
| Inference (hosted) | T4/Inferentia | Ongoing | $50-100/mo |
| **Total (dev)** | - | 2-3 weeks | $500-1000 |

---

## Milestones

| Week | Milestone |
|------|-----------|
| 1 | Environment setup, data collection |
| 2 | Tokenization, data processing |
| 3-4 | Pre-training run |
| 5-6 | Instruction dataset creation |
| 7-8 | Fine-tuning, RAG integration |
| 9-10 | Agent deployment & testing |

---

## Resources

### Learning
- [Neural Network from Scratch](https://github.com/karpathy/nanogpt)
- [LLM University](https://huggingface.co/learn)
- [WandB LLM Course](https://wandb.me/llm-course)

### Tools
- [lit-gpt](https://github.com/Lightning-AI/lit-gpt)
- [Axolotl](https://github.com/axolotl-ai/axolotl)
- [vLLM](https://github.com/vllm-project/vllm)
- [Qdrant](https://qdrant.tech/)

### Datasets
- [The Stack](https://huggingface.co/datasets/bigcode/the-stack)
- [RedPajama](https://huggingface.co/datasets/togethercomputer/RedPajamaData)
- [SlimPajama](https://huggingface.co/datasets/cerebras/SlimPajama-627B)

---

## Next Steps

1. Confirm model architecture choice
2. Set up cloud GPU account (RunPod/TensorDock)
3. Begin data collection for fine-tuning
4. Choose training framework

---

*NIKI AI - Build Intelligence from First Principles*