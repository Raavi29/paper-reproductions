"""Answer the basic questions about the data before training anything."""
from pathlib import Path

from common import save_json
from paper1_malmem.data import SHA256, features, load

OUT = Path(__file__).parent / "results" / "data_check.json"


def check():
    df = load()
    cols = features(df)
    mal = df[df["label"] == "Malware"]
    dumps = mal.groupby("sample_id").size()
    return {
        "sha256": SHA256,
        "rows": len(df),
        "numeric_features": len(cols),
        "constant_features": [c for c in cols if df[c].nunique() == 1],
        "missing_values": int(df[cols].isna().sum().sum()),
        "rows_per_class": df["label"].value_counts().to_dict(),
        "malware_files": int(dumps.size),
        "median_dumps_per_malware_file": int(dumps.median()),
        "files_per_family": mal.groupby("family")["sample_id"].nunique().to_dict(),
        "rows_per_family": mal["family"].value_counts().to_dict(),
        "rows_with_consistent_averages": df.groupby("label")["intact"].sum().to_dict(),
        "duplicate_feature_rows": int(df.duplicated(cols).sum()),
    }


if __name__ == "__main__":
    result = check()
    save_json(OUT, result)
    for k, v in result.items():
        print(f"{k}: {v}")
