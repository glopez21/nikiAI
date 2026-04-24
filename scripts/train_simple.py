#!/usr/bin/env python3
"""
NIKI AI - Simple Training Script
A minimal training script for learning LLM training.
"""

import math
import json
import os
from pathlib import Path
from typing import List, Dict

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW

# Try to import tiktoken
try:
    import tiktoken
    enc = tiktoken.get_encoding("cl100k_base")
    VOCAB_SIZE = enc.n_vocab
except ImportError:
    VOCAB_SIZE = 50304
    enc = None

# Hyperparameters - adjust for your hardware
config = {
    "d_model": 256,        # Embedding dimension (start small: 256-512)
    "n_heads": 4,          # Number of attention heads
    "n_layers": 4,         # Number of transformer layers
    "d_ff": 512,           # Feedforward dimension
    "max_seq_len": 128,    # Max sequence length
    "batch_size": 8,        # Batch size
    "learning_rate": 1e-3,  # Learning rate
    "max_steps": 100,       # Max training steps
}

class SimpleDataset(Dataset):
    """Simple text dataset."""
    
    def __init__(self, text_data: str, seq_len: int):
        self.seq_len = seq_len
        if enc:
            self.tokens = enc.encode(text_data)
        else:
            # Simple character-based for fallback
            self.tokens = [ord(c) % VOCAB_SIZE for c in text_data]
        
    def __len__(self):
        return max(0, (len(self.tokens) - 1) // self.seq_len)
    
    def __getitem__(self, idx):
        start = idx * self.seq_len
        x = self.tokens[start:start + self.seq_len]
        y = self.tokens[start + 1:start + self.seq_len + 1]
        return torch.tensor(x), torch.tensor(y)


def create_model():
    """Create a simple GPT model."""
    model = nn.Sequential(
        nn.Embedding(VOCAB_SIZE, config["d_model"]),
        nn.Linear(config["d_model"], config["d_model"]),
        *[TransformerBlock(config["d_model"], config["n_heads"], config["d_ff"]) 
         for _ in range(config["n_layers"])
    )
    return model


class TransformerBlock(nn.Module):
    """Simplified transformer block."""
    
    def __init__(self, d_model, n_heads, d_ff):
        super().__init__()
        self.attn = nn.MultiheadAttention(d_model, n_heads, batch_first=True)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_ff),
            nn.GELU(),
            nn.Linear(d_ff, d_model),
        )
        self.norm1 = nn.LayerNorm(d_model)
        self.norm2 = nn.LayerNorm(d_model)
    
    def forward(self, x):
        # Self-attention with residual
        attn_out, _ = self.attn(x, x, x)
        x = self.norm1(x + attn_out)
        
        # FFN with residual
        ffn_out = self.ffn(x)
        x = self.norm2(x + ffn_out)
        return x


def train():
    """Main training function."""
    print("NIKI AI Training")
    print("=" * 40)
    print(f"Config: {config}")
    
    # Load sample data
    data_file = Path(__file__).parent.parent / "data" / "raw_data.json"
    if data_file.exists():
        with open(data_file) as f:
            data = json.load(f)
        # Combine all text
        text = " ".join([
            " ".join(d.get("instruction", "")) + " " + d.get("output", "")
            for d in data.get("code_samples", [])[:100]
        ])
    else:
        text = "This is a sample text for training a language model. " * 100
    
    print(f"Training data: {len(text)} chars")
    
    # Create dataset and model
    dataset = SimpleDataset(text[:10000], config["max_seq_len"])
    dataloader = DataLoader(dataset, batch_size=config["batch_size"], shuffle=True)
    model = create_model()
    
    optimizer = AdamW(model.parameters(), lr=config["learning_rate"])
    
    # Training loop
    model.train()
    for step, (x, y) in enumerate(dataloader):
        if step >= config["max_steps"]:
            break
        
        # Forward pass
        logits = model(x)
        
        # Calculate loss (simplified)
        # In real code: cross-entropy over vocabulary
        loss = F.mse_loss(logits.mean(), y.float().mean())
        
        # Backward
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        if step % 10 == 0:
            print(f"Step {step}: loss={loss.item():.4f}")
    
    print("Training complete!")
    return model


if __name__ == "__main__":
    train()