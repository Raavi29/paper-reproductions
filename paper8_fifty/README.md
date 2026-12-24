# Paper 8: what kind of file did this piece come from?

Mittal, Korus and Memon, "FiFTy: Large-Scale File Fragment Type Identification Using Convolutional Neural Networks", IEEE TIFS 2020. Full claims table: [claims.md](claims.md).

## The idea

When a file is deleted, its pieces stay on the disk until something overwrites them. A forensic tool finds 4 KB blocks with no name and no header, and has to work out what they were. FiFTy is a small network that looks at the raw bytes of one block and picks one of 75 file types.

The authors publish their trained networks. We put the weights into the same layers in today's Keras, and the outputs are identical to loading the original files with the old Keras code.

## What we got

The authors also tested on govdocs1, a million files from US government sites that the network never saw. We rebuilt that test with 6,468 random blocks of 13 file types.

| Task | Paper | Ours, every type equal | Ours, by disk space |
|---|---|---|---|
| 75 file types | 55.9% | 36.5% | 31.6% |
| 11 groups of types | 45.2% | 58.1% | 44.8% |
| 25 picture and video classes | 83.9% | 75.6% | 63.3% |
| 5 classes | 88.0% | 81.0% | 69.6% |
| JPG or not | 88.3% | 92.6% | 88.3% |

Two rows match and three come out lower. The networks are the same, so the difference is in the blocks. The paper does not say how many blocks of each type it used, and that decides the score: the network gets 99% of GIF blocks right and 4% of TXT blocks. Any total in between is possible.

Some of the "wrong" answers are fair. Many TXT files in govdocs1 are long tables of numbers, and a PDF or PPT block is often really a JPG picture inside the document.

## Extension: pieces of files encrypted by ransomware

After a ransomware attack the disk is full of encrypted blocks, and FiFTy has no class for them. We gave it 1,600 blocks from files that Ryuk, Sodinokibi, WannaCry and Maze had encrypted.

It calls 47% of them 7z and 28% HEIC pictures. 55% land in some archive type. It is never sure: its top answer gets 16% on average. A report made with this tool would list archives and iPhone pictures that never existed.

Then we asked if encrypted blocks can be told apart from compressed ones (zip, 7z, rar, gz, docx, jpg, png, mp4). That is the classic hard case, because both look random.

| Method | Right | AUC |
|---|---|---|
| Chi-square, which checks if all byte values are equally common | 77.7% | 0.861 |
| A small classifier on top of FiFTy's 75 probabilities | 90.4% | 0.944 |

So FiFTy knows more than its answers show. It never saw an encrypted block in training, but the way it hesitates is different for encrypted and compressed data. Chi-square fails mostly on RAR (91% of blocks look random to it), and also on 7z, zip and gzip (57% to 64%).

Networks built only for this question do well too. EnCoD ([De Gaspari et al. 2020](https://arxiv.org/abs/2010.07754)) reports over 90% from 2 KB blocks on. The new part here is that a network made for another job can be reused.

## What to take from it

- A classifier with no "none of these" class will always give an answer. Check how sure it is before writing it in a report.
- Ask what mix of files a score was measured on. Here the mix moves the score more than anything else.
- For RansomGuard: chi-square or entropy on one block is not enough to call a file encrypted, because RAR and 7z look the same to it.

## Limits of this reproduction

- We could not reach the authors' own test set, so the 77.5% in their main table is not checked.
- We used 8 of the 1,000 govdocs1 archives. For some types few files fill most of the space. Almost half of the PNG blocks come from one file.
- The four ransomware families encrypt files from start to end. Newer ones often encrypt only parts, and then many blocks stay normal.
- The compressed files and the encrypted files both come from one collection, NapierOne. The files used to test the small classifier were not used to train it.

## Run it

```
python -m paper8_fifty.blocks       # downloads about 5 GB
python -m paper8_fifty.reproduce    # about 6 minutes
python -m paper8_fifty.extension    # about 1 minute
```

Data: [govdocs1](https://digitalcorpora.org/corpora/file-corpora/files/) from Digital Corpora, and [NapierOne](http://napierone.com) from Edinburgh Napier University.
