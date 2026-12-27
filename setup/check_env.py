"""Checks that the environment works. Run after activating the .venv made by setup.sh."""
import torch
import torch_geometric
import torch_cluster  # noqa: F401
from torch_geometric.nn import radius_graph

# 1. versions
print("torch", torch.__version__, "| torch_geometric", torch_geometric.__version__)

# 2. the call that fails on torch_geometric 2.8.1 without pyg-lib
torch.manual_seed(0)
edges = radius_graph(torch.rand(20, 3), r=0.5)
print("radius_graph edges:", tuple(edges.shape))

# 3. the authors' code and its main dependencies load
import lightning  # noqa: E402,F401
import mol_aligned  # noqa: E402,F401
import tensor_frames  # noqa: E402,F401
print("mol_aligned, tensor_frames, lightning: ok")
