#!/usr/bin/env bash
set -euo pipefail

# Setup development virtual environment and install pinned requirements
# Run from project root: ./scripts/setup-dev.sh

VENV_DIR=".venv"
REQ="requirements.txt"

echo "Creating virtualenv in $VENV_DIR..."
python -m venv "$VENV_DIR"

echo "Activating virtualenv and upgrading pip/wheel..."
# shellcheck disable=SC1090
source "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip setuptools wheel

if [ -f "$REQ" ]; then
  echo "Installing requirements from $REQ..."
  pip install -r "$REQ"
else
  echo "No $REQ found in project root. Skipping pip install."
fi

cat <<'EOT'

Dev environment is ready.
To activate the venv in your shell run:

  source .venv/bin/activate

Recommended environment variables to set before running ETL scripts:

  export GCS_BUCKET="your-bucket-name"
  export PREFECT_GCP_KEY_PATH="/path/to/your/service-account.json"
  export GCP_PROJECT="your-gcp-project-id"

Run the validator to check variables:
  python src/validate_vars.py

EOT
