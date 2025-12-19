#!/usr/bin/env bash
set -euo pipefail

# Attempt to extract a GCS bucket name from terraform outputs (json),
# falling back to reading src/prefect_blocks.GCS_BUCKET_NAME via Python.
# Usage: ./scripts/set-gcs-from-terraform.sh

# Try terraform output -json first
if command -v terraform >/dev/null 2>&1; then
  if terraform output -json >/dev/null 2>&1; then
    echo "Reading terraform outputs..."
    TF_JSON=$(terraform output -json)
    # Look for keys that contain 'bucket' or 'gcs' and have a string value
    BUCKET=$(echo "$TF_JSON" | python3 - <<'PY'
import sys, json
j = json.load(sys.stdin)
for k,v in j.items():
    name = k.lower()
    if ('bucket' in name or 'gcs' in name) and isinstance(v.get('value'), str):
        print(v.get('value'))
        sys.exit(0)
# no suitable output
sys.exit(1)
PY
) || true
  fi
fi

if [ -n "${BUCKET-}" ]; then
  echo "Found bucket in terraform outputs: $BUCKET"
  echo "export GCS_BUCKET=\"$BUCKET\"" > .env
  echo "Wrote .env with GCS_BUCKET. Run: source .env"
  exit 0
fi

# Fallback: read from src/prefect_blocks
echo "Falling back to src/prefect_blocks.GCS_BUCKET_NAME..."
PY_BUCKET=$(python3 - <<'PY'
import sys
sys.path.insert(0, '.')
try:
    from src.prefect_blocks import GCS_BUCKET_NAME
    print(GCS_BUCKET_NAME)
except Exception as e:
    sys.exit(1)
PY
) || true

if [ -n "${PY_BUCKET-}" ]; then
  echo "Found bucket in src/prefect_blocks: $PY_BUCKET"
  echo "export GCS_BUCKET=\"$PY_BUCKET\"" > .env
  echo "Wrote .env with GCS_BUCKET. Run: source .env"
  exit 0
fi

echo "Could not determine a GCS bucket from Terraform outputs or src/prefect_blocks."
exit 1
