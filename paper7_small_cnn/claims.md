# Claims table: Zaid et al., 2020 (small CNNs for side-channel attacks)

"Methodology for Efficient CNN Architectures in Profiling Attacks", G. Zaid, L. Bossuet, A. Habrard, A. Venelli, IACR Transactions on Cryptographic Hardware and Embedded Systems (TCHES) 2020(1), 1-36. DOI [10.13154/tches.v2020.i1.1-36](https://doi.org/10.13154/tches.v2020.i1.1-36), also [ePrint 2019/803](https://eprint.iacr.org/2019/803). Code and trained networks: [github.com/gabzai](https://github.com/gabzai/Methodology-for-efficient-CNN-architectures-in-SCA).

We could open the abstract and the code, not the full text. So some of the paper's numbers come from later papers that quote it, and the table says which. UNKNOWN means we could not find it.

The data is ASCAD, the same three files as in [Paper 3](../paper3_ascad/README.md). "Traces needed" is where the average rank of the right key over 1,000 random draws drops below 1 and stays there. Papers count this in slightly different ways, so compare the size of the numbers and not the last digit.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | The ASCAD network without a shift has 16,960 weights | authors' code | 16,960. For shift 50 and 100 it is 87,279 and 142,044 | Holds |
| 2 | Up to 31,810 times less complex than earlier networks | Abstract | ASCAD's own CNN has 66.7 million weights, 3,900 times more than the smallest one here. The 31,810 is over all of the paper's datasets | Plausible, not checked |
| 3 | About 191 traces without a shift | quoted in [arXiv 2309.13170](https://arxiv.org/abs/2309.13170) | 94 with the authors' trained network | Holds, even better by our count |
| 4 | About 200 traces at shift 50 and 270 at shift 100 | quoted in [arXiv 2402.02299](https://arxiv.org/abs/2402.02299), Table 1 | 147 and 139 with the authors' trained networks | Holds |
| 5 | These networks beat the earlier ones | Abstract | ASCAD's CNN needs 441 traces without a shift and never gets there with one | Holds |
| 6 | The networks can be trained quickly | authors' code: 50 rounds | The smallest takes about 4 minutes on a laptop-size CPU | Holds |
| 7 | Training with the settings in the code gives a working network | authors' code | 0 of 4 runs with their learning rate, 3 of 5 with a rate 5 times lower | Does not hold for us, see the README |
| 8 | Bigger shifts need wider filters (25 and 50 samples) | authors' code | We did not test this. Wouters et al. 2020 did, and say that filter size and shift are not strictly linked | Disputed in [TCHES 2020(3)](https://doi.org/10.13154/tches.v2020.i3.147-168) |
| 9 | Input scaling: every sample point to 0..1 without a shift, raw values with one | authors' code | We did the same | UNKNOWN if the paper explains it |
| 10 | Does the network for shifted traces beat lining the traces up first? | not found | No. See the extension | UNKNOWN in the paper |
