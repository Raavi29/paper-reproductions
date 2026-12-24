# Claims table: Mittal et al., 2020 (FiFTy)

"FiFTy: Large-Scale File Fragment Type Identification Using Convolutional Neural Networks", G. Mittal, P. Korus, N. Memon, IEEE Transactions on Information Forensics and Security 16, 28-41, 2020. DOI [10.1109/TIFS.2020.3004266](https://doi.org/10.1109/TIFS.2020.3004266), free copy at [arXiv 1908.06148](https://arxiv.org/abs/1908.06148). Code and trained networks: [pypi.org/project/fifty](https://pypi.org/project/fifty/), MIT licence.

Locations are sections and tables of the arXiv version. UNKNOWN means the paper does not say, or we could not find it.

We test the authors' trained networks for 4,096-byte blocks. Their own test set (FFT-75) is on a site we could not reach, so we rebuilt their outside test on govdocs1. "Equal" gives every file type the same weight. "By space" weighs each type by how much of the corpus it fills.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | 77.5% right on 75 file types, on FFT-75 | Table III | Not tested, no access to the data | Not tested |
| 2 | 55.9% right on 75 types, on govdocs1 | Table VI, scenario 1 | 36.5% equal, 31.6% by space | Lower. See rows 8 and 9 |
| 3 | 45.2% on 11 groups of types | Table VI, scenario 2 | 58.1% equal, 44.8% by space | Holds by space |
| 4 | 83.9% on 25 classes of pictures and video | Table VI, scenario 3 | 75.6% equal, 63.3% by space | Lower |
| 5 | 88.0% on 5 classes | Table VI, scenario 4 | 81.0% equal, 69.6% by space | Lower |
| 6 | 88.3% on JPG or not | Table VI, scenario 5 | 92.6% equal, 88.3% by space | Holds |
| 7 | 82.3% on JPG or other pictures and video | Table VI, scenario 6 | 75.4% equal, 71.8% by space. 89.4% with only JPG, GIF and PNG, the types the scenario is about | UNKNOWN which types the paper used |
| 8 | How many blocks of each type were tested | not stated | Single types go from 4% (TXT) to 99% (GIF), so the mix decides the score | UNKNOWN |
| 9 | 14 types were tested, MP3 among them | Section IV-E | 13 types. There is no MP3 in the 8 archives we used | Close |
| 10 | JPG blocks are found inside PDF, PPT and DOC because pictures are embedded there | Section IV-E | Same. In scenario 4 it calls 20% of PDF blocks and 25% of PPT blocks JPG | Holds |
| 11 | Compressed archives are hard to tell apart, about 39% on average | Section IV-D | 7% of gzip blocks get the right type, 51% the right group | Same direction |
| 12 | What it says about encrypted data | not found | Our extension | UNKNOWN |

One odd thing in the paper's Table VI: the score for 11 groups (45.2%) is lower than the score for 75 types (55.9%). Naming the exact type should be the harder job.
