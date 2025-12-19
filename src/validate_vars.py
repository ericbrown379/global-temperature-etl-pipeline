import os
import sys
from pathlib import Path
import json

BASE_DIR = Path(__file__).resolve().parents[1]
TERRAFORM_TFVARS = BASE_DIR / "terraform" / "terraform.tfvars"


def read_tfvars(path: Path):
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' in line:
            k, v = line.split('=', 1)
            out[k.strip()] = v.strip().strip('"')
    return out


def main():
    env_bucket = os.environ.get("GCS_BUCKET")
    env_prefect_key = os.environ.get("PREFECT_GCP_KEY_PATH")
    tfvars = read_tfvars(TERRAFORM_TFVARS)
    tf_project = tfvars.get('project')

    print("Variable check report:\n")
    print("Environment GCS_BUCKET:", env_bucket)
    # Ensure repo root is on sys.path so `src` package can be imported when
    # the script is run from the repository root.
    repo_root = Path(__file__).resolve().parents[1]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))

    try:
        from src.prefect_blocks import GCS_BUCKET_NAME, KEY_PATH
        print("prefect_blocks.GCS_BUCKET_NAME:", GCS_BUCKET_NAME)
        print("prefect_blocks.KEY_PATH:", KEY_PATH)
    except Exception as e:
        print("Could not import src.prefect_blocks:", e)
        GCS_BUCKET_NAME = None
        KEY_PATH = None

    print("terraform.tfvars project:", tf_project)

    # Simple consistency checks
    if env_bucket and GCS_BUCKET_NAME and env_bucket != GCS_BUCKET_NAME:
        print("WARNING: Environment GCS_BUCKET and prefect_blocks.GCS_BUCKET_NAME differ.")

    if not env_bucket and GCS_BUCKET_NAME and (not GCS_BUCKET_NAME.startswith("YOUR_")):
        print("Note: No env GCS_BUCKET set; using prefect_blocks.GCS_BUCKET_NAME by default.")

    if KEY_PATH and env_prefect_key and str(KEY_PATH) != env_prefect_key:
        print("WARNING: Prefect key path in module and PREFECT_GCP_KEY_PATH env var differ.")

    if not KEY_PATH and not env_prefect_key:
        print("No Prefect GCP key configured. Set PREFECT_GCP_KEY_PATH or update src/prefect_blocks.py")

    print("\nDone.")


if __name__ == '__main__':
    main()
