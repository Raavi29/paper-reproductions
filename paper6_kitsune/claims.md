# Claims table: Mirsky et al., NDSS 2018 (Kitsune)

"Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection", Y. Mirsky, T. Doitshman, Y. Elovici, A. Shabtai, NDSS 2018. Free copy at [arXiv 1802.09089](https://arxiv.org/abs/1802.09089). Code and the Mirai capture: [github.com/ymirsky/Kitsune-py](https://github.com/ymirsky/Kitsune-py), MIT licence.

We also check the re-test in "Dos and Don'ts of Machine Learning in Computer Security", D. Arp et al., USENIX Security 2022, Section 4.4, free copy at [arXiv 2010.09470](https://arxiv.org/abs/2010.09470).

Kitsune was tested on nine captures and the re-test uses one of them, Mirai. We use that one too. "Caught" is the share of attack packets with an alarm. UNKNOWN means the paper does not say, or we could not find it.

| # | What the paper says | Where | What we found | Status |
|---|---|---|---|---|
| 1 | The Mirai capture has 764,137 packets | Kitsune, Table III | 764,137 packets in 118.9 minutes | Holds |
| 2 | 9 smart devices and 3 computers on Wi-Fi, one security camera is infected | Kitsune, V-A | One address (192.168.2.110) starts scanning at minute 74.3 | Holds |
| 3 | Each packet gets 115 features | Kitsune, IV | The public code makes 100. It drops 15 that repeat others. Our copy gives the same 100 numbers | Paper and code differ |
| 4 | Exact AUC and error rate on Mirai | Kitsune, Fig. 9, only drawn | AUC 0.943 with groups of 10 and 0.948 with groups of 1 | UNKNOWN from the text |
| 5 | Small autoencoders in groups are about as good as one per feature | Kitsune, Fig. 9 and V-D | 0.943 against 0.948 | Holds |
| 6 | How packets were labelled as attack | not stated | See rows 10 and 11 | UNKNOWN |
| 7 | Kitsune: AUC 0.968, 88.2% caught at 0.1% false alarms, 87.3% at none | Arp, Table 5 | 0.943, 88.2%, 87.5% | Holds, only the AUC is a bit lower |
| 8 | Counting packets in 10 seconds with a boxplot rule: AUC 0.998, 99.6% caught at 0.1% and at none | Arp, Table 5 | 0.999, 99.7%, 99.7% (99.6% with the boxplot limits as they are) | Holds |
| 9 | So a simple rule beats Kitsune here | Arp, 4.4 | Only with the usual labels. With better labels its AUC is 0.716 and Kitsune's is 0.993 | Does not hold with better labels |
| 10 | "All benign activity seems to halt as the attack commences" | Arp, 4.4 | The other devices send 1,403 packets a minute before the attack and 1,417 after it | Does not hold |
| 11 | Every packet after the attack starts is an attack packet | how both sets of numbers come out right | 63,257 of those 642,516 packets do not involve the infected device | This is our reading. We have not compared it with the official label file yet |
