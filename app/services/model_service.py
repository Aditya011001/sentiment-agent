from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def load_data() -> pd.DataFrame:
    frames = []
    for path in Path("data/features").glob("*.csv"):
        df = pd.read_csv(path, parse_dates=["time_utc", "target_time"])
        df["code"] = path.stem
        df["ret"] = df["close"].pct_change()  # the last bar's move
        df["log_posts"] = np.log1p(df["n_posts"])
        frames.append(df)
    return pd.concat(frames).dropna(subset=["ret", "next_return"])


def walk_forward(data: pd.DataFrame, columns: list[str]) -> dict:
    times = sorted(data["time_utc"].unique())
    actual, predicted = [], []
    for t in times[len(times) // 2:]:  # test on the second half
        train = data[data["target_time"] <= t]  # only answers already known
        test = data[data["time_utc"] == t]
        model = make_pipeline(StandardScaler(), Ridge(alpha=10))
        model.fit(train[columns], train["next_return"])
        predicted.extend(model.predict(test[columns]))
        actual.extend(test["next_return"])
    a, p = np.array(actual), np.array(predicted)
    moved = a != 0
    return {
        "tests": len(a),
        "error": np.abs(a - p).mean(),
        "no_change_error": np.abs(a).mean(),
        "direction_accuracy": (np.sign(a[moved]) == np.sign(p[moved])).mean(),
    }


def compare():
    data = load_data()
    print("price only:", walk_forward(data, ["ret"]))
    print("with sentiment:", walk_forward(data, ["ret", "sentiment", "log_posts"]))