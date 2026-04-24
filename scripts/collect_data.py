#!/usr/bin/env python3
"""
NIKI AI Data Collection Script
Collects data for fine-tuning from multiple sources.
"""

import os
import json
import subprocess
from pathlib import Path

PROJECT_ROOT = Path("/home/w01f/projects")
DATA_DIR = PROJECT_ROOT / "data"

def collect_shell_history():
    """Collect shell history."""
    history_file = Path.home() / ".zsh_history"
    if not history_file.exists():
        history_file = Path.home() / ".bash_history"
    
    if history_file.exists():
        with open(history_file) as f:
            lines = f.readlines()
        
        commands = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith("#"):
                commands.append({
                    "instruction": f"Explain what this command does: {line}",
                    "input": "",
                    "output": ""
                })
        
        print(f"Collected {len(commands)} shell commands")
        return commands[:1000]  # Limit to 1000
    return []

def collect_git_repos():
    """Collect code from Git repositories."""
    repos_dir = PROJECT_ROOT
    code_samples = []
    
    # Extensions to collect
    code_exts = {".py", ".js", ".ts", ".sh", ".yaml", ".yml", ".json", ".md", ".txt"}
    
    for repo in repos_dir.iterdir():
        if not repo.is_dir():
            continue
        if repo.name.startswith("."):
            continue
        
        # Get readme and code files
        for ext in code_exts:
            readme = repo / "README.md"
            if readme.exists():
                with open(readme) as f:
                    content = f.read()[:2000]
                    code_samples.append({
                        "instruction": f"What is {repo.name}?",
                        "input": "",
                        "output": content
                    })
        
        # Sample code files
        for code_file in repo.rglob("*.py"):
            if "/node_modules/" in str(code_file) or "/.venv/" in str(code_file):
                continue
            try:
                with open(code_file) as f:
                    content = f.read()[:500]
                    code_samples.append({
                        "instruction": f"Explain this code from {code_file.name}",
                        "input": content[:200],
                        "output": ""
                    })
            except:
                pass
    
    print(f"Collected {len(code_samples)} code samples")
    return code_samples[:500]

def collect_homelab_configs():
    """Collect docker/k8s configs."""
    configs = []
    
    # Look for docker-compose files
    for compose in PROJECT_ROOT.rglob("docker-compose*.yml"):
        try:
            with open(compose) as f:
                configs.append({
                    "instruction": f"Explain this docker-compose: {compose.name}",
                    "input": f.read()[:500],
                    "output": ""
                })
        except:
            pass
    
    # Look for k8s manifests
    for manifest in PROJECT_ROOT.rglob("*.yaml"):
        if "k8s" in str(manifest) or "kube" in str(manifest):
            try:
                with open(manifest) as f:
                    configs.append({
                        "instruction": f"Explain this k8s config: {manifest.name}",
                        "input": f.read()[:300],
                        "output": ""
                    })
            except:
                pass
    
    print(f"Collected {len(configs)} homelab configs")
    return configs[:100]

def main():
    """Main collection function."""
    print("NIKI AI Data Collection")
    print("=" * 40)
    
    DATA_DIR.mkdir(exist_ok=True)
    
    all_data = {
        "shell_history": collect_shell_history(),
        "code_samples": collect_git_repos(),
        "homelab_configs": collect_homelab_configs(),
    }
    
    # Save combined data
    combined = all_data["shell_history"] + all_data["code_samples"] + all_data["homelab_configs"]
    
    output_file = DATA_DIR / "raw_data.json"
    with open(output_file, "w") as f:
        json.dump(all_data, f, indent=2)
    
    print(f"\nTotal samples: {len(combined)}")
    print(f"Saved to: {output_file}")
    
    return all_data

if __name__ == "__main__":
    main()