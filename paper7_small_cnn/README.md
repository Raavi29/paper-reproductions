# Paper 7: the same attack with a network 3,900 times smaller

Zaid et al., "Methodology for Efficient CNN Architectures in Profiling Attacks", TCHES 2020. Full claims table: [claims.md](claims.md).

## The idea

[Paper 3](../paper3_ascad/README.md) reads an AES key byte from the electromagnetic radiation of a chip, and its best network has 66.7 million weights. Zaid et al. ask which part of such a network does what, and build one only as big as the job needs. For the same data that gives 16,960 weights, and up to 142,044 when the recordings are randomly shifted.

## What we got

The numbers are recordings ("traces") needed to find the key byte. Lower is better.

| Attack | No shift | Shift up to 50 | Shift up to 100 |
|---|---|---|---|
| ASCAD's big CNN, from Paper 3 | 441 | not found | not found |
| The small networks, trained by the authors | 94 | 147 | 139 |
| What later papers quote from this one | 191 | 200 | 270 |
| **Extension:** the smallest network, traces lined up first | | **107** | **115** |

The claim holds, and clearly. A network thousands of times smaller needs far fewer traces, and it handles the shifts that stop the big one.

Training it ourselves was harder. With the learning rate in the authors' code, 4 of 4 runs of the smallest network never got better than guessing. With a rate 5 times lower, 3 of 5 runs worked (217, 316 and 331 traces). The layers, data, scaling, batch size and learning rate schedule are the same as theirs, and their published network works in our code. The library is not the same: they used Keras 2.2.4 from 2018, we used Keras 3.16. We do not know if that is the reason.

## Extension: does a shift need its own network?

The authors build a bigger network for each shift. In Paper 3 we found that lining the traces up first is quick and makes the classic template attack work again. So we lined up the shifted attack traces, gave them to the **smallest** network, and did not train anything.

![Rank of the right key against the number of traces](results/ranks.png)

It needs 107 and 115 traces. The networks made for these shifts need 147 and 139, with 5 and 8 times as many weights. It never saw a shifted trace in training.

The samples that the shift pushed out of a trace are gone. We fill those places with the average training trace. When we first repeated the last known value instead, the attack failed at both shifts (rank 55 and 30 after 5,000 traces). Small networks need clean input.

## What to take from it

- Bigger is not better. The job never needed the 66.7 million weights in Paper 3.
- Clean the data first. Across Papers 3 and 7, lining the traces up helped every attack we tried it on.
- Report how many training runs failed. One published network looks like a sure thing, and here most of our runs with the published settings were not.

## Limits of this reproduction

- We could not open the full paper, only its abstract, its code and papers that quote it.
- We did not train the two bigger networks ourselves. Each would take hours on our CPU.
- The shifts are artificial and move the whole trace in one piece. Lining up is harder when a chip adds random delays in the middle.
- One key byte, one chip, one key, as in Paper 3.

## Run it

```
python -m paper7_small_cnn.pretrained                         # about 1 minute, with the extension
python -m paper7_small_cnn.networks 0                         # train the smallest one, about 4 minutes
python -m paper7_small_cnn.networks 0 --rate 0.001 --seed 43  # the lower learning rate
python -m paper7_small_cnn.plot
```
