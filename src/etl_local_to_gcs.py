from pathlib import Path
import os
import pandas as pd
try:
    from prefect import flow, task
except Exception:
    # Allow importing this module even when Prefect (or one of its deps) fails to import
    # by providing no-op decorators. This makes it easy to run transform locally without
    # needing the full Prefect runtime during development.
    def flow(fn=None, **kwargs):
        if fn is None:
            return lambda f: f
        return fn

    def task(*t_args, **t_kwargs):
        def _decorator(fn):
            return fn
        return _decorator
from google.cloud import storage

# Use project root (repo) as base so paths work regardless of working directory
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = BASE_DIR / "data" / "raw" / "city_temperature.csv"
LOCAL_PARQUET = BASE_DIR / "data" / "processed" / "city_temperature_clean.parquet"

# Read GCS bucket from environment for safety / CI friendliness. Set
# the environment variable GCS_BUCKET or Terraform output to avoid committing secrets.
GCS_BUCKET = os.environ.get("GCS_BUCKET")
# If the env var isn't set, try to read the bucket name from `src.prefect_blocks` if available
if not GCS_BUCKET:
    try:
        from src.prefect_blocks import GCS_BUCKET_NAME as PREFECT_BUCKET
        if PREFECT_BUCKET and not PREFECT_BUCKET.startswith("YOUR_"):
            GCS_BUCKET = PREFECT_BUCKET
    except Exception:
        GCS_BUCKET = None
GCS_OBJECT = "processed/city_temperature_clean.parquet"


@task(retries=3)
def extract_local() -> pd.DataFrame:
    # Read with low_memory=False so pandas infers dtypes from the full file and
    # avoids the mixed-type DtypeWarning. Also coerce the State column to string
    # where present to normalize NaNs vs text.
    try:
        df = pd.read_csv(RAW_PATH, low_memory=False, dtype={"State": "string"})
    except Exception:
        # Fallback if the file doesn't have a 'State' column or dtype mapping fails
        df = pd.read_csv(RAW_PATH, low_memory=False)
    return df


@task(log_prints=True)
def transform(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Ensure numeric types
    for c in ["year", "month", "day"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df["avgtemperature"] = pd.to_numeric(df["avgtemperature"], errors="coerce")

    # Common missing-temp marker in this dataset
    df.loc[df["avgtemperature"] == -99, "avgtemperature"] = pd.NA

    # Build a real date
    df["date"] = pd.to_datetime(
        dict(year=df["year"], month=df["month"], day=df["day"]),
        errors="coerce"
    )

    # Keep valid rows
    df = df.dropna(subset=["date", "avgtemperature"])
    df = df.drop_duplicates()

    print(df.head(3))
    print(df.dtypes)
    print("rows:", len(df))
    return df


@task
def write_parquet(df: pd.DataFrame) -> Path:
    LOCAL_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(LOCAL_PARQUET, index=False)
    return LOCAL_PARQUET


@task(retries=3)
def upload_to_gcs(path: Path) -> None:
    # If the GCS_BUCKET hasn't been configured (placeholder), skip upload and warn.
    if not GCS_BUCKET or GCS_BUCKET.startswith("YOUR_"):
        print("GCS_BUCKET is not configured (placeholder). Skipping upload.\n" \
              "Set the GCS_BUCKET env var to your real bucket to enable uploads.")
        return

    # Allow passing a specific project via env var; otherwise rely on ADC
    gcp_project = os.environ.get("GCP_PROJECT") or os.environ.get("GOOGLE_CLOUD_PROJECT")
    try:
        client = storage.Client(project=gcp_project)  # uses ADC automatically
        bucket = client.bucket(GCS_BUCKET)
        blob = bucket.blob(GCS_OBJECT)
        blob.upload_from_filename(str(path))
        print(f"Uploaded to gs://{GCS_BUCKET}/{GCS_OBJECT}")
    except Exception as e:
        print("Failed to upload to GCS:", type(e).__name__, e)
        print("Make sure GOOGLE_APPLICATION_CREDENTIALS is set or you have ADC configured,"
              " and that a project is available (set GCP_PROJECT or GOOGLE_CLOUD_PROJECT).")
        raise


@flow(name="etl_local_to_gcs_temperature")
def etl_local_to_gcs():
    df = extract_local()
    df_clean = transform(df)
    path = write_parquet(df_clean)
    upload_to_gcs(path)


if __name__ == "__main__":
    etl_local_to_gcs()