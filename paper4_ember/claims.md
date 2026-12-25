# Claims table: Anderson and Roth, 2018 (EMBER)

"EMBER: An Open Dataset for Training Static PE Malware Machine Learning Models", H. S. Anderson, P. Roth, [arXiv 1804.04637](https://arxiv.org/abs/1804.04637).

The data is the first release (files from 2017, feature version 1), the one the paper describes. Section numbers came from an automated read of the PDF. UNKNOWN means the paper does not say.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | 900,000 training files (300,000 malicious, 300,000 good, 300,000 without a label) and 200,000 test files, half and half | Section 3.1 | The same counts for the files with a label. We did not use the others | Holds |
| 2 | Test files are from November and December 2017, training files are older | Figure 4 | 112,085 and 87,915 test files from those months. The newest training file is from October 2017 | Holds |
| 3 | Every file becomes 2,351 numbers | Section 4 | 2,351. Our code gives exactly the same numbers as the authors' code on 500 files | Holds |
| 4 | LightGBM with default settings: AUC above 0.99911 | Section 4 | 0.99914 trained by us, 0.99911 with the model file the authors published | Holds |
| 5 | A limit of 0.871 gives under 0.1% false alarms and catches 92.99% | Section 4, Figure 5 | The authors' model: 0.099% and 92.99%. Ours: 0.116% and 92.90% with that limit, 92.64% at exactly 0.1% | Holds |
| 6 | Over 98.2% caught at under 1% false alarms | Section 4 | 98.25% ours, 98.17% with the authors' model | Holds |
| 7 | How the limit was picked | not stated | 0.871 is the exact point where the authors' model reaches 0.1% on the test files | UNKNOWN from the text, but it fits a limit picked on the test files |
| 8 | Turning the files into numbers takes 20 hours, training 3 hours (2015 laptop) | Section 4 | Under 2 minutes for each on 4 cores | Much faster today |
| 9 | MalConv, a neural network on the raw bytes: AUC 0.99821, 92.2% caught at 0.1% | Section 4 | Needs the programs themselves, which are not in the data set | Not tested |
| 10 | The data set is "relatively easy", because every malicious file was flagged by more than 40 scanners and no good file by any | Sections 3.1 and 4 | One yes/no question ("is it a library?") is right for 78.5% of the test files | Fits |
| 11 | Are files repeated between training and test? | not stated | 6 of 200,000 test files have the same numbers as a training file | UNKNOWN from the text, no problem in the data |
| 12 | Do older good files give the model a shortcut? | not stated | All 50,000 training files from before 2017 are good files. The test months do not reward that | UNKNOWN from the text |
