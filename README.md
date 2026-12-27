# Orientation, the cheat code

My reproduction of **Take Note: Your Molecular Dataset Is Probably Aligned**
(Lippmann, Remme, Klockow & Hamprecht, ICLR 2026). This is for the BYOP
reproducibility track at DSG, IIT Roorkee.

**Utkarsh Jain** · B.Tech 2nd year, Biosciences and Bioengineering, IIT Roorkee · 25124045

- This repo: https://github.com/PixelatedPredator/orientation-cheat-code
- Paper: https://openreview.net/forum?id=zrCGvLOrTL
- Authors' code: https://github.com/sciai-lab/are-my-molecules-aligned
- Slides: https://claude.ai/artifact/87PE2QDE6E9mm5NbNXRYDh (PDF copy in `presentation/`)

## The idea in one paragraph

3D molecular datasets like QM9, QMugs and OMol25 aren't randomly oriented,
because the chemistry software that generated them never randomised the pose.
Chemically similar molecules end up posed alike, so a model can learn the
orientation instead of the chemistry. That inflates benchmark scores, and the
usual held-out test set can't catch it because it comes from the same pipeline.

## What's in this repo

| Folder | What |
|---|---|
| `setup/` | Script that builds the environment, and a check that it works |
| `notebooks/` | `01_pca_by_hand` and `02_ks_test_and_kl`: my own versions of the PCA, KS test and KL steps. `demo_qm9_my_run`: my executed copy of the authors' QM9 demo notebook, with my edits and extra cells (see below). Their MIT licence is next to it. |
| `ablations/` | One page per ablation: [1. changing k in the KL estimate](ablations/01_k_sweep.md), [2. lines or arrows: ignoring the axis signs](ablations/02_axis_signs.md) |
| `results/` | My KL-vs-sample-size plot and the raw numbers as CSV |
| `notes/` | My handwritten rough notes from reading the paper, and my annotated copy of the paper |
| `proposal/` | My BYOP proposal |
| `presentation/` | The slides from my video |

## Results so far (QM9, MacBook Air M4, CPU only)

| Check | My result | Paper |
|---|---|---|
| KS test vs uniform rotations | statistic 0.099, p ≈ 1.1 × 10⁻⁴ (1,000 molecules) | non-uniform |
| Most common orientation frame | (−0.28, −0.96, −0.01), (0.95, −0.28, 0.11), (−0.11, 0.02, 0.99) | (−0.34, −0.94, 0), (0.94, −0.34, 0), (0, 0, 1) |
| KL divergence to uniform on SO(3) | 0.41 at 500 molecules, rising to 0.80 at 25,000 | 0.90 |
| Randomly rotated control (10,000) | KL 0.009 | — |

![KL vs sample size](results/kl_vs_n.png)

My KL comes out lower than the paper's because I used subsets. It rises steadily
with sample size, which is the same behaviour the paper shows in its own robustness
study (Appendix C.3, Fig. 9). The rotated control falls to roughly zero, so the
signal is coming from the data and not from the method. The whole sweep took under a
minute of compute.

## How to rerun it

1. Run `setup/setup.sh`. It clones the authors' repo, installs it and pins `torch-geometric` to 2.7.0 (see the bug below)
2. In the authors' repo: `source .venv/bin/activate`, `mkdir -p data`, then `jupyter lab`. Don't use `uv run`, because it can undo the pin
3. Open `notebooks/demo_qm9_my_run.ipynb` from this repo. My changes from their demo are:
   - `NUM_WORKERS = 2` (8 hangs in Jupyter on macOS)
   - `N_MOLS = 1000` (the pairwise matrix at 50,000 molecules is about 10 GB of RAM)
   - `radial_cutoff=False` in `build_qm9_module` (needed with torch_geometric 2.8.1, see below)
   - classifier and regressor training switched off
   - two extra cells at the end: the sample-size sweep, and the rotated control

## A bug I hit: a fresh install can't build the graphs

The authors don't pin `torch-geometric`, so a fresh install picks up 2.8.1. That version
builds `radius_graph` on `pyg-lib`, which isn't in the repo's dependencies, so loading data
with a radius cutoff fails with:

```
ImportError: 'radius_graph' requires 'pyg-lib>=0.6.0'
```

I first thought this was only a macOS problem, but the same call gives the same error on Linux.

The fix is to pin `torch-geometric==2.7.0`, which still uses `torch-cluster`, and the repo
does install that. `setup/setup.sh` does this and `setup/check_env.py` checks it. My first
run (`demo_qm9_my_run.ipynb`) got around it with `radial_cutoff=False` instead, which works
for the orientation analysis because that only uses atom positions.

## What's next

1. **Finish the reproduction.** The authors only released QM9 code, so I need to
   write data modules for QMugs and OMol25.
2. **A cheap audit.** Combine the paper's scattered pieces into one check someone
   can run before training. Also test two settings the paper never varies: the
   KL estimator's k (fixed at 5), and treating sign-flipped axes as the same orientation.
3. **Proteins.** Does the measurement even work for proteins? Principal axes become
   unstable for large, flexible, roughly globular molecules.

## Credit

The notebook and the code it calls are by the paper's authors, under the MIT
licence in `notebooks/LICENSE-upstream-MIT`.

The paper is by Peter Lippmann, Roman Remme, Manuel V. Klockow and Fred A. Hamprecht,
published on OpenReview under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
`notes/annotated-paper.pdf` is that paper with my own annotations added; the
annotations are my only change.

The handwritten notes, results and notebook changes are mine.
