# Paper 6: catching a botnet by its odd traffic

Mirsky et al., "Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection", NDSS 2018. Full claims table: [claims.md](claims.md).

## The idea

Kitsune learns what normal traffic looks like on one network and raises an alarm when something looks different. It needs no examples of attacks.

1. **AfterImage** describes every packet with 100 numbers about the recent past: how much this sender sends, how big the packets are, how the two sides of a conversation move together.
2. **KitNET** is a set of 16 tiny autoencoders. An autoencoder squeezes its input and tries to rebuild it. Trained on normal packets, it rebuilds normal ones well and strange ones badly. The rebuilding error is the alarm level.

The capture has 9 smart devices and 3 computers. After 74 minutes one camera is infected with real Mirai malware and starts looking for other devices.

## What we got

In 2022 Arp et al. tested Kitsune again on this capture and added a very simple rule: count the packets of the last 10 seconds, and raise an alarm if the count is unusual. The rule won, and their paper uses that as a warning about skipping simple baselines. We rebuilt both.

| Attack packets caught | Arp et al. | Ours |
|---|---|---|
| Kitsune, at 0.1% false alarms | 88.2% | 88.2% |
| Kitsune, at no false alarms | 87.3% | 87.5% |
| Counting packets, at no false alarms | 99.6% | 99.7% |

The numbers match. Then we asked why Kitsune misses 12%.

## Extension: what is in the 12%?

Mostly normal traffic with the wrong label.

![Packets per minute from the infected camera and from all other devices](results/traffic.png)

These results only come out if every packet after the infection counts as attack. But the other devices never stop. They send 1,403 packets a minute before the infection and 1,417 after it. Arp et al. write that "all benign activity seems to halt as the attack commences". In the capture it does not. It only halts in the labels.

So we split the packets by who sent them. The table shows how many packets of each kind raise an alarm, with limits set before the attack.

| Packets after the infection | Count | Kitsune | Counting packets | Addresses per sender |
|---|---|---|---|---|
| Other devices, normal traffic | 63,257 | **0.4%** | **97.5%** | **0.1%** |
| Infected camera: scan for new devices | 549,027 | 100.0% | 100.0% | 100.0% |
| Infected camera: Telnet, the break-in attempts | 17,896 | 54.0% | 97.9% | 53.3% |
| Infected camera: its usual traffic | 12,327 | 62.3% | 97.9% | 61.7% |

- **Kitsune looks better than its published score.** It leaves normal devices alone and catches the scan. Its AUC goes from 0.943 to 0.993 with better labels.
- **Counting packets looks much worse.** It knows that something is going on, but it blames every device in the house. Its AUC drops from 0.999 to 0.716.
- **A simple rule still keeps up.** Our own rule, in the last column, counts how many addresses a sender talks to in 10 seconds. That one number does what the 16 autoencoders do. So the advice from Arp et al. stands, but this capture needs a different simple rule to show it.

Both good detectors find only about half of the Telnet packets, and that is the actual attempt to spread.

## What to take from it

- Look at who sent a packet before trusting its label. "Everything after minute 74 is an attack" is a label for time and not for packets.
- When a very simple rule scores 99.7%, check whether the rule and the label share the same shortcut.
- 97% of the attack packets here, with the better labels, are one loud scan. A detector can score well on this capture and still miss the quiet part.

## Limits of this reproduction

- We could not download the official label file yet. The published numbers come out right with our reading of it, but we still have to compare the two.
- Our better labels are a rule, not the truth: the infected device takes part, and the conversation is new. The camera's usual traffic after the infection could be good or bad, so we left those 12,327 packets out of the AUC.
- Kitsune's loudest alarms are about 180 ordinary DNS packets. At 0.1% false alarms with better labels, those alone push its catch rate to zero. At 1% it catches 98.5%.
- This is one of the paper's nine captures, with one attack and one infected device.

## Run it

The authors' Python code needs hours for this file, so the feature code is a rewrite that gives the same numbers (a test checks that).

`features.py` and `kitnet.py` follow the authors' code, and `tests/kitsune_first_packets.npz` holds the first 300 packets of their capture. Both are used under their MIT licence, which is in [LICENSE-Kitsune.txt](LICENSE-Kitsune.txt).

```
python -m paper6_kitsune.data        # 9 MB zip from the authors' repository
python -m paper6_kitsune.detect      # about 1 minute
python -m paper6_kitsune.evaluate    # about 10 seconds
python -m paper6_kitsune.plot
```
