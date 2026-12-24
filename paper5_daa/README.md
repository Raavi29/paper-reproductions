# Paper 5: spotting ransomware from the first 256 bytes of a file

Davies, Macfarlane and Buchanan, "Differential Area Analysis for Ransomware Attack Detection within Mixed File Datasets", Computers & Security, 2021. Full claims table: [claims.md](claims.md).

## The idea

Encrypted data looks random. So does a zip or a JPG, which is why a plain randomness check raises false alarms all day. The authors noticed that ordinary files still begin with something regular, a header, and encrypted files do not. Their method, Differential Area Analysis (DAA), reads only the start of a file:

1. Measure the entropy (how mixed the bytes are) of the first 8, 16, 24, up to 256 bytes.
2. Do the same for truly random bytes.
3. Draw both as curves. The area between them is the score, and a small area means "encrypted".

There is no training and no model. It is one number and one threshold.

## What we got

We used the paper's best setting, 256 bytes and a threshold of 56, on 61,491 ordinary files and 8,000 files encrypted by the paper's 8 ransomware families.

| | Paper | Ours |
|---|---|---|
| Accuracy | 99.96% | 99.87% |
| Precision | 99.69% | 99.69% |
| Recall | 99.94% | 99.15% |
| Ordinary files called encrypted | 27 | 25 |
| Encrypted files missed | 5 | 68 |

The false alarms match almost file for file: 12 PostScript, 12 Flash and 1 PDF here, 14, 12 and 1 in the paper. The misses do not. 34 are big files hit by Phobos, which writes zeros at the start and leaves readable content right after them. 32 are Word and Excel files in the NotPetya set that still have their normal header. We do not know why.

![Entropy of the first bytes for several kinds of file](results/curves.png)

## Extension: ransomware the paper never tested

The same research group publishes files encrypted by 30 real families (NapierOne). The paper used 8 of them. We ran the same setting on the other 22, with 1,000 files each and nothing tuned.

- **17 families are caught** at 96% to 100%, among them LockBit, Conti, BlackCat, Maze and Clop.
- **5 families get through.** Share of files caught: Cerber 0%, Cuba 0%, TeslaCrypt 0%, Black Basta 3%, RansomEXX 31%.

The chart shows why. Cerber leaves the original header alone. Cuba and TeslaCrypt put their own fixed header in front. In Black Basta files the first 64 bytes look random and the next 128 do not, and RansomEXX files stop looking random after about 64 bytes as well. DAA is a header check, so ransomware that writes or keeps a header beats it.

We also tried 21 kinds of ordinary file that the paper left out or did not have. 17 give no false alarms or almost none, including password-protected PDF, Word and Excel files. The bad ones are gzip (42% called encrypted), zlib (35%), WebP pictures (18%) and GIF pictures (14%).

Others have already shown that an attacker can fool DAA on purpose by adding a fake header ([Venturini et al. 2023](https://arxiv.org/abs/2303.17351)). Our result is different and simpler: real families were already doing it by accident.

## What to take from it

- 99.9% on 8 families did not carry over to 5 of the next 22. Test on families you did not use while building.
- Never look at one place in a file only. For RansomGuard this means reading some bytes from the middle too, and watching behaviour next to content.
- The list of file types you leave out is part of the result. The paper's rule drops JPG, GIF and PNG as too easy, but GIF is one of the worst types in our newer set.

## Limits of this reproduction

- The paper converted old Word and Excel files to the new format. We used 1,000 new files of each instead, so we have 69,491 files and the paper has 84,308.
- NapierOne comes from the authors' own group. It is real ransomware on real files, but one run per family on one set of originals.
- We counted what the ransomware left behind. In the Jigsaw set, 9 of the 10 missed files are identical to the originals, so there was nothing to detect.
- We never ran or downloaded any malware, only files it had already encrypted.

## Run it

`data.py` reads just the first bytes of each file inside zip files on the web, so it needs a few hundred MB instead of about 100 GB.

```
python -m paper5_daa.data         # about 20 minutes, continues if stopped
python -m paper5_daa.reproduce    # about 30 seconds
python -m paper5_daa.extension    # about 20 seconds
python -m paper5_daa.plot
```

Data: [govdocs1](https://digitalcorpora.org/corpora/file-corpora/files/) from Digital Corpora, and [NapierOne](http://napierone.com) from Edinburgh Napier University, which allows free use if the source is named.
