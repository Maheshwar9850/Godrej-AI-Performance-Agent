from __future__ import annotations

import re

import numpy as np
import pandas as pd


def canonical_column(name: str) -> str:
    name = re.sub(r"[^0-9a-zA-Z]+", "_", str(name).strip().lower())
    return re.sub(r"_+", "_", name).strip("_")


def normalize_text(value: object) -> object:
    if pd.isna(value):
        return np.nan
    if isinstance(value, str):
        return " ".join(value.strip().split())
    return value


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    clean = df.copy()
    clean.columns = [canonical_column(column) for column in clean.columns]
    for column in clean.select_dtypes(include=["object"]).columns:
        clean[column] = clean[column].map(normalize_text)
    clean = clean.drop_duplicates()
    return clean


def month_start(series: pd.Series) -> pd.Series:
    dates = pd.to_datetime(series, errors="coerce")
    return dates.dt.to_period("M").dt.to_timestamp()


def to_cr(series: pd.Series) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce").fillna(0)
    if values.abs().max() > 10_000:
        return values / 10_000_000
    return values

