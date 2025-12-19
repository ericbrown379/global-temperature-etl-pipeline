from pathlib import Path
import os
import pandas as pd
try:
    from prefect import flow, task
except Exception:
    # Provide no-op decorators when Prefect is not importable so this module can be
    # imported and run locally for development without installing the full Prefect stack.
    def flow(fn=None, **kwargs):
        if fn is None:
            return lambda f: f
        return fn

    def task(*t_args, **t_kwargs):
        def _decorator(fn):
            return fn
        return _decorator
try:
    from prefect_gcp.cloud_storage import GcsBucket
except Exception:
    # Allow module import without prefect_gcp installed; GcsBucket will be None
    GcsBucket = None
import pyarrow as pa
from random import randint

# Base project directory so file writes are stable
BASE_DIR = Path(__file__).resolve().parents[1]

@task(retries=3)
def fetch(dataset_url: str) -> pd.DataFrame:
    """Fetch data from web into pandas DataFrame"""
    df = pd.read_csv(dataset_url)
    return df

@task(log_prints=True)
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the raw city temperature DataFrame.

    Steps copied from notebooks/01_explore_temperature.ipynb:
    1) standardize column names to snake_case
    2) coerce year/month/day to numeric
    3) coerce avgtemperature to numeric
    4) replace sentinel -99 with pd.NA
    5) build a `date` column from year/month/day
    6) drop rows with invalid dates
    7) drop rows with missing temperatures (optional for analytics)
    8) drop duplicates

    Returns the cleaned DataFrame.
    """
    df_real = df.copy()

    # 1) standardize column names
    df_real.columns = (
        df_real.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )

    # 2) enforce numeric types for date parts + temperature
    for c in ["year", "month", "day"]:
        if c in df_real.columns:
            df_real[c] = pd.to_numeric(df_real[c], errors="coerce")

    if "avgtemperature" in df_real.columns:
        df_real["avgtemperature"] = pd.to_numeric(df_real["avgtemperature"], errors="coerce")

        # 3) replace sentinel missing temperature
        df_real.loc[df_real["avgtemperature"] == -99, "avgtemperature"] = pd.NA

    # 4) create date (only if columns exist)
    if set(["year", "month", "day"]).issubset(df_real.columns):
        df_real["date"] = pd.to_datetime(
            dict(year=df_real["year"], month=df_real["month"], day=df_real["day"]),
            errors="coerce",
        )

        # 5) drop invalid date rows
        df_real = df_real.dropna(subset=["date"])

    # 6) optional: drop missing temps (recommended for basic analytics)
    if "avgtemperature" in df_real.columns:
        df_real = df_real.dropna(subset=["avgtemperature"])

    # 7) remove duplicates
    df_real = df_real.drop_duplicates()

    return df_real

@task()
def write_local(df: pd.DataFrame, dataset_file: str) -> Path:
    """Write DataFrame out locally as parquet file"""
    path = BASE_DIR / "data" / f"{dataset_file}.parquet"
    df.to_parquet(path, compression="gzip")
    return path