"""Run Kitsune on the Mirai capture and save one alarm level per packet.

The first 5,000 packets decide the groups, the next 50,000 train the
autoencoders, as in the authors' example. All of them come before the attack.

    python -m paper6_kitsune.detect     # about 1 minute
"""
import numpy as np

from paper6_kitsune import kitnet
from paper6_kitsune.data import DATA_DIR, fetch
from paper6_kitsune.features import extract, read_pcap

GROUPING, TRAINED = 5001, 55001  # the authors' code also starts counting at 0
GROUP_SIZES = (10, 1)  # the paper's m: at most this many features per autoencoder


def run():
    times, x = extract(read_pcap(fetch()))
    np.save(DATA_DIR / "times.npy", times)
    print("features", x.shape, flush=True)
    for m in GROUP_SIZES:
        model = kitnet.fit(x[:GROUPING], x[GROUPING:TRAINED], m)
        np.save(DATA_DIR / f"scores_m{m}.npy", kitnet.score(model, x[TRAINED:]))
        print(f"m={m}: {len(model[0])} autoencoders", flush=True)


if __name__ == "__main__":
    run()
