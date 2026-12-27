#!/bin/bash
# Builds the environment used for the notebooks in this repo (MacBook Air M4, CPU only).
# Run it from the folder where you want the authors' repo to go.
set -e

git clone https://github.com/sciai-lab/are-my-molecules-aligned.git
cd are-my-molecules-aligned
uv python pin 3.11
uv sync --extra cpu

# The authors leave torch-geometric unpinned, so uv installs 2.8.1.
# That version needs pyg-lib for radius_graph, and the repo does not install pyg-lib.
# 2.7.0 still uses torch-cluster, which the repo does install.
uv pip install "torch-geometric==2.7.0"

# Afterwards use "source .venv/bin/activate". Do not use "uv run": it can undo the pin.
