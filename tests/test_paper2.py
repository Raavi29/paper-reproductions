import zipfile

import pandas as pd
import pytest

from paper2_ransap.baseline import first_seconds
from paper2_ransap.data import READ_COLS, add_labels, read_start, run_features


def write_run(folder, writes_as_zip=False):
    """A made-up run: one 4096-byte read and one write every second for 20 s."""
    folder.mkdir(parents=True)
    reads = "".join(f"{100 + s},0,{s},4096\n" for s in range(20))
    writes = "".join(f"{100 + s},500000000,{s * 2},4096,0.5,0.4\n" for s in range(20))
    (folder / "ata_read.csv").write_text(reads)
    if writes_as_zip:
        with zipfile.ZipFile(folder / "ata_write.zip", "w") as z:
            z.writestr("original/x/ata_write.csv", writes)
    else:
        (folder / "ata_write.csv").write_text(writes)
    return folder


@pytest.mark.parametrize("zipped", [False, True])
def test_features_of_a_known_run(tmp_path, zipped):
    folder = write_run(tmp_path / "Ryuk-w10dirs" / "run1", zipped)
    rows = run_features(folder, seconds=20, window=10)
    first = rows.iloc[0]
    assert len(rows) == 11  # 0-10 s up to 10-20 s
    assert first["write_speed"] == 4096
    assert first["read_speed"] == 4096
    assert first["write_entropy"] == 0.5
    assert first["read_lba_var"] == pytest.approx(pd.Series(range(10)).var())
    assert first["write_lba_var"] == pytest.approx(pd.Series(range(0, 20, 2)).var())


def test_empty_log_is_allowed(tmp_path):
    (tmp_path / "ata_read.csv").write_text("")
    assert read_start(tmp_path, "ata_read", READ_COLS, 10).empty


def test_labels_and_detection_time():
    t = add_labels(pd.DataFrame({"condition": ["Ryuk-w10dirs", "Zip"], "start": [20, 21]}))
    assert t["class12"].tolist() == ["Ryuk", "Zip"]
    assert t["class2"].tolist() == ["ransomware", "benign"]
    assert first_seconds(t, 30)["start"].tolist() == [20]
