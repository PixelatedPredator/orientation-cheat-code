# Ablation 2: is QM9's alignment in the lines or the arrows?

**Short answer:-** almost all of it is in the lines. When I ignore which way the arrows point,
the KL only goes from 0.888 to 0.852 for about 100,000 molecules).

## What is meant by lines and arrows

PCA finds three directions in a molecule, from the most spread out to the least. But it only
finds **lines**: v and -v are both valid answers.

in the paper authors turn each line into an **arrow** with the  rule: point it towards the atom 
furthest along that line ,doing this for axes 1 and 2, and axis 3 then follows from them(dependent axis).

for the analogy i came up with is a seesaw or a a box of matchsticks , stick is the line, and the head is the furthest atom

<img src="../results/axis_signs_matchsticks.png" alt="Sticks that share lines and ends, share only lines, or share nothing" width="620"> (claude generated)

So two different things can agree: the sticks can lie the same way, and the heads can be at the
same end. The KL normally measures both together. In this ablation I rub the heads off and
measure it again.

## Why this maters

1. **The arrows are the shaky part.** If the two ends of a molecule are almost equally far from
   its centre, a tiny change flips the arrow and the pose jumps by 180°. If QM9's KL came mostly
   from the arrows, it would depend on these near ties It doesn't!!
2. **It tells us what can't fix the bias.** The bias is in how the molecules lie, so picking a
   different arrow rule won't remove it, still needs random rotations, or a model that
   ignores orientation
3. **It's easy to get wrong with the repo's code.**  authors' distance function ignores
   signs by default (consider_sign_flips=True), but their KL function always assumes that signs
   matter. Used together like that, completely random poses score 1.39 instead of 0, which looks
   like strong alignment. Their demo notebook switches the option off, so its KL is fine. which comes from the log(4) the factor to be associated with the sign not of importanc case as the orientation sample space fall from 8pi^2 to 2pi^2

## How I ignored the arrows

**Step 1: compare every version.** Axes 1 and 2 can each point two ways, so every pose has
2 × 2 = 4 versions. Axis 3 gets no choice, because the axes have to stay right-handed. If
a1,a2,a3 are how well each axis of one molecule agrees with same axis of
another, I keep the version with the smallest angle:

$$
\theta = \arccos\left(\frac{m - 1}{2}\right)
$$

$$
m = \max(a_1 + a_2 + a_3, \quad a_1 - a_2 - a_3, \quad -a_1 + a_2 - a_3, \quad -a_1 - a_2 + a_3)
$$

For example, the QM9 molecules `gdb_113771` and `gdb_46490` lie
along almost the same lines, but the rule pointed their arrows opposite ways, so they count as
178° apart. With the signs ignored they are 21° apart.

**Step 2: shrink the room.** The total room for poses is the sphere that axis 1 can point to,
times a full turn around it:

$$
4\pi \times 2\pi = 8\pi^2
$$

That counts the positive and negative ends as different. Without signs, axis 1 only needs half
the sphere, and axis 2 only needs half a turn:

$$
2\pi \times \pi = 2\pi^2
$$

So the KL has to use $\log(2\pi^2)$ instead of $\log(8\pi^2)$. Otherwise every KL comes out too
high by $\log 4 \approx 1.39$.

## What that does in a 2d rep 

40 made-up poses that can only turn like a clock hand. Here each pose has only
2 versions, directly opposite each other. Ignoring the signs moves everything in one half across
to the other half, and the room halves too.

<img src="../results/axis_signs_dial.png" alt="Three patterns of poses on a dial, with signs and with signs ignored" width="760">

- **Random:** the KL stays at 0, but only if the room is halved as well.
- **One crowd:** almost nobody is on the other side, so the crowd doesn't get any denser. But the
  room is now half, so being crowded is less special, and the KL drops.
- **Two opposite crowds:** they merge into one crowd that is twice as dense, in half the room. The
  two effects cancel, and the KL stays the same.

So **the size of the drop tells us how one-sided the arrows are.**

## Results

k = 5, seed 0. "Rotated" is the same molecules after a random rotation, so it should be 0.

| Molecules | Signs | Room | QM9 as stored | Rotated |
|---|---|---|---|---|
| 5,000 | matter | $8\pi^2$ | 0.688 | -0.007 |
| 5,000 | ignored | $8\pi^2$ (wrong) | 2.106 | 1.394 |
| 5,000 | ignored | $2\pi^2$ | 0.720 | 0.008 |
| **100,000** | **matter** | $8\pi^2$ | **0.888** | **-0.001** |
| **100,000** | **ignored** | $2\pi^2$ | **0.852** | **-0.001** |

**What I found**

1. **The alignment is in the lines.** Ignoring the arrows only removes about 0.04 of the KL. If all
   the arrows had agreed, it could have removed up to log 4 = 1.39.
2. **The room has to be corrected.** The rotated molecules only go back to 0 with $2\pi^2$.
3. **The arrows are close to a coin flip.** Of the 100,000 molecules, 12,146 lie within 30° of QM9's
   most common lines. Their four versions are split 29%, 22%, 27% and 23%, close to an even 25%
   each. This fits the paper's guess that its peak at 180° comes from flipped axes.

At 5,000 molecules the KL seems to go up when signs are ignored (0.688 to 0.720). I read that as a
small-sample effect. Throwing information away can't raise the true KL, and at 100,000 it goes down.

## Questions I had on the way

**If half the poses move over and the room halves too, doesn't it all cancel? Then why do this?**
It only cancels if half of them really were on the other side, and I didn't know that before
checking. For 1,000 molecules along one line, a 500/500 split changes nothing, 800/200 drops the
KL by 0.19, and 1,000/0 drops it by 0.69.

**If one pose has axes (i, j) and another has (-i, -j), aren't they the same orientation?**
They have the same lines but opposite ends. With signs they are 180° apart, so they don't count as
neighbours. If the molecule is clearly lopsided that's fair, because it really is turned round. If
its two ends are nearly equal, they are practically the same pose. That's why I measured both ways.



## Limits

This is one dataset, one random sample and one value of k. On another dataset the arrows could be
one-sided, and then the drop would matter.

Code: [`notebooks/02_ks_test_and_kl.ipynb`](../notebooks/02_ks_test_and_kl.ipynb) · Numbers:
[`results/axis_signs.csv`](../results/axis_signs.csv) · Pictures made with Claude.
