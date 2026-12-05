import random
from collections.abc import Sequence
from datetime import timedelta

import numpy as np
import polars as pl
from sklearn.pipeline import Pipeline


def add_week_calendar_cols(df_agg: pl.DataFrame):
    wd_names = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
    df_cal = df_agg.select(
        date=df_agg["date"],
        year=df_agg["date"].dt.year(),
        week=df_agg["date"].dt.week(),
        wd=df_agg["date"].dt.weekday(),
    ).with_columns(
        wd_name=(pl.col("wd") - 1).map_elements(
            lambda i: wd_names[i], return_dtype=pl.String
        ),
        day_num=pl.col("date").dt.day(),
    )
    return df_cal


class DailyEvtAggDataset:
    def __init__(
        self,
        df: pl.DataFrame,
        features: list[str],
        train_ratio: float = 0.7,
        shuffle_init: bool = True,
        seed: int | None = None,
    ) -> None:
        # validation
        assert "date" in df.columns
        assert set(features).issubset(df.columns)

        self.features = features

        # optionally shuffle
        if shuffle_init:
            df = df.sample(len(df), shuffle=True, seed=seed)
        self.shuffle_init = shuffle_init
        self.df = df

        self.ntrain = int(train_ratio * len(df))

    def __len__(self):
        return len(self.df)

    def __str__(self) -> str:
        nval = len(self) - self.ntrain
        s = f"dataset: {len(self)} records ({self.ntrain} train, {nval} val)"

        if self.shuffle_init:
            s += " (shuffled)"
        return s

    def prepare_target(self, target: str):
        df = self.df
        # Get target
        if target == "weekday":
            df = df.with_columns(label=pl.col("date").dt.weekday())
        elif target == "noise":  # noise target for comparison
            df = df.with_columns(
                pl.Series("label", random.choices(list(range(10)), k=len(df)))
            )

        elif target in df.columns:
            if target in self.features:
                raise ValueError(f"dont pretict feature? {target}")
            df = df.with_columns(label=pl.col(target))
        else:
            raise ValueError(f"unknown target: {target}")

        uni = df["label"].unique().sort().to_list()
        uniform_acc = 1 / len(uni)
        null_acc = (df["label"] == df["label"].mode()[0]).mean()

        print(
            f"{target}, null acc 1/{len(uni)} = {uniform_acc:.1%}. mode acc = {null_acc:.1%}"
        )
        label2idx = {k: i for i, k in enumerate(uni)}

        return df, label2idx

    def splitted(self, target: str):
        df, label2idx = self.prepare_target(target)

        # Split
        dfs = {
            "train": df.slice(0, self.ntrain),
            "val": df.slice(self.ntrain),
        }
        Xs = {k: dfs[k].select(self.features).to_numpy() for k in dfs}
        Ys = {k: np.array([label2idx[la] for la in dfs[k]["label"]]) for k in dfs}
        return Xs, Ys

    def preprocessed_splits(self, pipe: Pipeline, target: str):
        """Split and preprocess X with sklearn pipeline."""
        Xs, Ys = self.splitted(target)

        pipe.fit(Xs["train"])

        Xp = {k: pipe.transform(Xs[k]) for k in Xs.keys()}

        return {k: (Xp[k], Ys[k]) for k in Xs.keys()}
