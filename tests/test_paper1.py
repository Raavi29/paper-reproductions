import pandas as pd

from paper1_malmem.baseline import sample_split
from paper1_malmem.data import intact_rows


def test_intact_rows_spots_a_blended_row():
    a = {"dlllist.ndlls": 1600, "dlllist.avg_dlls_per_proc": 40.0,
         "handles.nhandles": 8000, "handles.avg_handles_per_proc": 200.0}
    b = {"dlllist.ndlls": 2100, "dlllist.avg_dlls_per_proc": 50.0,
         "handles.nhandles": 9660, "handles.avg_handles_per_proc": 230.0}
    blend = {k: a[k] + 0.37 * (b[k] - a[k]) for k in a}  # what SMOTE does
    assert intact_rows(pd.DataFrame([a, b, blend])).tolist() == [True, True, False]


def test_sample_split_keeps_dumps_of_one_file_together():
    df = pd.DataFrame({"sample_id": [f"file-{i // 10}" for i in range(200)]})
    train, test = sample_split(df)
    assert not set(train["sample_id"]) & set(test["sample_id"])
    assert len(train) + len(test) == 200
