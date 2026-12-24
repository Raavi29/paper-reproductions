# Paper 3: reading an AES key from a chip's radiation

Prouff et al., "Study of Deep Learning Techniques for Side-Channel Analysis and Introduction to ASCAD Database", 2018. Full claims table: [claims.md](claims.md).

## The idea

A chip gives off a little electromagnetic radiation, and it changes with the data the chip is working on. The authors recorded an 8-bit chip (ATMega8515) while it encrypted with AES. Each recording is a **trace** of 700 measurements. A model learns, from traces where the key is known, which byte came out of the AES S-box. One trace says almost nothing, so the attack adds up its guesses over many traces until one key byte stands out.

Two things make it harder:

- **Masking.** The chip mixes every secret byte with a random number, so no single point in the trace gives the byte away.
- **Shifts.** Real recordings do not start at exactly the same moment. The authors copy this by moving each trace by a random 0 to 50 or 0 to 100 samples.

## What we got

The numbers are attack traces needed to find the key byte, so lower is better. We stop at 5,000. The template attack first squeezes each trace to 10 numbers with PCA, or 50 for the shifted traces, which are the paper's best settings.

| Attack | No shift | Shift up to 50 | Shift up to 100 |
|---|---|---|---|
| Template attack, the classic method | 314 | 4,772 | not found (rank 44) |
| MLP, the paper's simple network, trained by the authors | 715 | not found (rank 161) | not found (rank 210) |
| CNN, the paper's best network, trained by the authors | 441 | not found (rank 4.8) | not found (rank 15) |
| **Extension:** line the traces up, then template attack | 314 (nothing to line up) | **309** | **299** |

The rank is how many wrong keys still score above the right one after 5,000 traces. 0 means found, about 128 is pure guessing.

![Rank of the right key against the number of traces](results/ranks.png)

The dashed line in the chart is pure guessing. An attack has found the key byte when its line reaches 0.

- **The template attack behaves as the paper says:** it works with no shift, survives a shift of 50 and fails at 100. A later review ([Panoff et al. 2022](https://arxiv.org/abs/2402.02299), Table 1) lists the same pattern.
- **The paper's main claim mostly holds.** It says the CNN beats every other model on shifted traces. With shift 100 it does, clearly. With shift 50 it beats the MLP by far, but our template attack does slightly better than the CNN.
- **The MLP collapses with any shift,** also as the paper says.

We used the authors' published networks because their CNN has 66.7 million weights and needs a GPU to train. We did train the MLP ourselves, and it came out weaker than theirs: 3,901 and 3,328 traces with two random seeds, and not found with a third (rank 7.6). Their code trains on all 50,000 traces, and we trained on 45,000. We do not know if that explains the gap. A CNN with every layer 4 times narrower never got past guessing.

## Extension: is a neural network needed for shifted traces?

The shifted files are the same recordings moved left, so we tried moving them back before attacking. Slide a piece of an average trace along each trace, keep the place where the two look most alike, and cut there. It takes about 20 seconds and never looks at the key or the true shift.

- 72% to 74% of traces land on exactly the right sample, and all of them within 2 samples.
- The template attack then needs 309 traces (shift 50) and 299 (shift 100). With no shift at all it needs 314, so the shift stops mattering.
- Our own MLP recovers to where it was without a shift. At shift 100 it goes from not found to 1,604 and 1,227 traces with two seeds, and the third seed still fails (rank 3.9 after 5,000).

Lining up traces is an old step in this field, not a new idea. The point is the comparison: on these files, 20 seconds of preparation makes the classic attack far better than the paper's best network at both shifts. We did not find this comparison in the paper.

This does not show that CNNs are useless. The shift here is artificial and moves the whole trace in one piece. Real chips can add random delays in the middle of a trace, and then one move per trace is not enough.

## What to take from it

- Try the simple attack first, with its best preparation, before training a network.
- Check for a leak before attacking. Here the signal-to-noise ratio shows no direct leak of the S-box output (0.006, the same as shuffled labels) but a clear one for the masked value (0.76) and the mask (0.33). The attack works because a trace contains both.
- Run a network with more than one seed. One lucky seed would have hidden that this MLP sometimes fails.

## Limits of this reproduction

- There is one key in the whole database, the same for training and attack. A real attacker trains on another chip with another key, which is harder.
- We tested one published network per shift. Another training run could come out better or worse, as our three MLP runs show.
- Only one key byte is attacked, as in the paper.
- The paper draws its results as curves without printing the numbers, so we compare patterns and not exact trace counts.

## Run it

The scripts download the three trace files (about 140 MB unpacked) and check them against ANSSI's SHA-256 values.

```
python -m paper3_ascad.check_data
python -m paper3_ascad.template          # about 10 seconds
python -m paper3_ascad.extension         # about 1 minute
python -m paper3_ascad.pretrained        # the authors' networks, downloads 1.4 GB
python -m paper3_ascad.networks mlp 0    # train the MLP, about 9 minutes, then 50 and 100
python -m paper3_ascad.networks cnn 100  # the narrow CNN, about 30 minutes
python -m paper3_ascad.networks cnn 100 --shrink 1   # the full CNN, use a GPU
python -m paper3_ascad.plot
```
