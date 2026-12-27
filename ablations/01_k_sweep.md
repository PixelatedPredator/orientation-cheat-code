# Ablation 1: does the KL depend on k?

**Question.** The paper measures how aligned a dataset is with a nearest-neighbour KL
estimate, using k = 5. Does the answer change if k changes?

**Setup.** QM9, 5,000 molecules (seed 0), k = 1, 3, 5, 10, 20. As a control, I ran the same
molecules after giving each one a random rotation from `rand_matrix` in e3nn.

<img src="../results/k_sweep.png" alt="KL against k" width="520">

| k | QM9 as stored | Randomly rotated |
|---|---|---|
| 1 | 0.861 | 0.021 |
| 3 | 0.731 | 0.005 |
| **5 (paper)** | **0.688** | **-0.007** |
| 10 | 0.627 | -0.008 |
| 20 | 0.571 | -0.002 |

**Why it drops.** The prob density for the orientation has been set as share of molecules / total / volume:

$$
p \approx \frac{k/n}{V(\theta_k)}, \qquad V(\theta_k) = 8\pi(\theta_k - \sin\theta_k)
$$

Here $n$ is the total number of molecules and $\theta_k$ is the angle to the $k$-th nearest neighbour.

As k increases, the ball around each molecule covers a larger area, so
there's a higher chance of it crossing out of a dense cluster. The volume then grows more than
the bigger k can compensate for in the probability, so the density looks lower and the KL drops.
The rotated molecules have no dense clusters, so their KL stays near 0 for every k.

**A picture of this.** This is a made-up example, not QM9: 24 poses drawn as dots on a dial, so
the "volume" is just the shaded part of the circle. The purple dot is the same in both.
(Picture made with Claude.)

| k = 5 | k = 10 |
|---|---|
| ![Dial with k = 5](../results/dial_k5.png) | ![Dial with k = 10](../results/dial_k10.png) |

Going from k = 5 to k = 10 doubles the neighbours, but the shaded part grows from 24° to 78°,
which is 3.25 times. So this dot goes from 2.9 to 1.9 times as crowded as random, and the KL of
the whole dial falls from 0.66 to 0.47.

**Takeaway.** QM9 comes out aligned for every k I tried, but the size of the KL falls by about
a third from k = 1 to k = 20. So a KL value should always be quoted with its k and sample size.

**Limits.** This is one random sample at one sample size.

Code: [`notebooks/02_ks_test_and_kl.ipynb`](../notebooks/02_ks_test_and_kl.ipynb) · Numbers: [`results/k_sweep.csv`](../results/k_sweep.csv)
