# Claims table: Prouff et al., 2018 (ASCAD)

"Study of Deep Learning Techniques for Side-Channel Analysis and Introduction to ASCAD Database", E. Prouff, R. Strullu, R. Benadjila, E. Cagli, C. Dumas. ePrint [2018/053](https://eprint.iacr.org/2018/053), later in the Journal of Cryptographic Engineering 10(2), DOI [10.1007/s13389-019-00220-8](https://doi.org/10.1007/s13389-019-00220-8). Data and code: [github.com/ANSSI-FR/ASCAD](https://github.com/ANSSI-FR/ASCAD).

Locations are sections of the ePrint version. Its results per model are drawn as curves, so most rows have no exact number to compare with. UNKNOWN means the paper does not say, or we could not find it.

"Rank" is how many wrong keys score above the right one: 0 means the attack found the key byte, about 128 is pure guessing. "Traces needed" is where the average rank over 100 random draws drops below 1 and stays there. We stop at 5,000 attack traces. "Shift" is the paper's desynchronization: each trace is moved left by a random amount, up to 50 or 100 samples.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | 50,000 profiling and 10,000 attack traces, 700 samples each | 2.5.2, 2.6.2 | Same counts, and all three files match ANSSI's SHA-256 values | Holds |
| 2 | The unmasked S-box output does not leak directly, the masked value and the mask do | 2.5.1, 2.5.2 | Signal-to-noise ratio 0.006 for the unmasked value, the same as for shuffled labels. 0.76 for the masked value and 0.33 for the mask | Holds |
| 3 | Template attack with PCA works with no shift and with shift 50, fails with shift 100 | 5 | 314 traces with no shift, 4,772 with shift 50, not found with shift 100 (rank 44) | Holds |
| 4 | MLP_best does well on traces with no shift | 3.2.2, 5 | The authors' trained network needs 715 traces. Ours needs 3,901 and 3,328 with two seeds and fails with a third (rank 7.6) | Holds for their network, only partly for ours |
| 5 | MLP_best is very sensitive to shifts, and more epochs do not fix it | 5 | Not found with shift 50 or 100, neither with their network (rank 161, 210) nor with ours (rank 114, 127) | Holds. We did not try more epochs |
| 6 | CNN_best beats every other model on shifted traces with 75 epochs | 5 | The authors' trained CNN: rank 4.8 with shift 50 and 15 with shift 100 after 5,000 traces. The template attack: 0.8 and 44 | Holds with shift 100. With shift 50 the template attack does slightly better |
| 7 | The kernel 11 CNN gets a mean rank below 10 with shift 100 | 4.2.4 | The authors' trained CNN has that kernel and gets rank 15 after 5,000 traces | Close. The number in the paper is from an earlier step of its search |
| 8 | CNNs are almost as good as MLPs on traces with no shift | 1.2, Conclusion | The authors' CNN needs 441 traces, their MLP 715 | Holds, the CNN is even a little better |
| 9 | About 50,000 training traces are needed to succeed in under 1,000 attack traces | 3.2.1 | Their MLP needs 715 (their code trains on all 50,000). Ours, trained on 45,000, needs over 3,000 | Fits, but one run each does not prove it |
| 10 | Exact number of traces each model needs | only in figures | A later review (Panoff et al. 2022, [arXiv 2402.02299](https://arxiv.org/abs/2402.02299), Table 1) lists 4,000 at shift 50 for both the template attack and CNN_best, and no success at shift 100 for either | UNKNOWN from the text |
| 11 | Is the key the same in the profiling and attack traces? | not stated | Yes, there is one key in the whole database | UNKNOWN in the paper, answered by the data |
| 12 | Are the traces scaled before training? | not stated | ANSSI's code feeds raw values, so we did too | UNKNOWN in the paper |
| 13 | What happens if the shifted traces are lined up first? | 2.5.2 only says lining up the original recordings "was not difficult" | Our extension: about 300 traces at both shifts | UNKNOWN |

Two details the paper and the code count differently: the paper's key byte 3 is index 2 in the files, and MLP_best's 6 layers are 5 hidden layers of 200 plus the output layer.
