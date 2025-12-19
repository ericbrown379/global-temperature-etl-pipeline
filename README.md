# global-temperature-etl-pipeline

This repository contains an ETL pipeline (local -> GCS -> BigQuery) and Terraform infra for a GCS data lake.

Before pushing to GitHub
- Remove any secrets and sensitive files from the repo (do NOT commit service account JSON keys or Terraform state).
- Make sure `.gitignore` contains entries for virtualenvs, `.env`, Terraform state, and other local files. This repo includes a starter `.gitignore` and `.env.example`.

Quick checklist to prepare the repo for GitHub

1) Verify no secret files in the working tree

```bash
# show untracked files that might be secret
git status --porcelain
```

2) If you have local credentials or state files tracked, remove them from the index but keep them locally

```bash
# example: if terraform.tfstate was committed
git rm --cached terraform/terraform.tfstate || true
# if you accidentally committed a key file, remove it similarly
git rm --cached path/to/your-key.json || true
git commit -m "remove sensitive files from index"
```

3) If secrets were committed in the past and you need to purge them from history (careful):

- Recommended: use the BFG Repo Cleaner or git filter-repo. This rewrites history and requires force-push.

Example (BFG):
```bash
# remove files named service-account-*.json from history
bfg --delete-files 'service-account-*.json' 
# then follow BFG instructions: git reflog expire --expire=now --all; git gc --prune=now --aggressive
git push --force
```

4) Use env vars for credentials

- This repo expects you to set `GOOGLE_APPLICATION_CREDENTIALS` or `PREFECT_GCP_KEY_PATH`. See `.env.example` for names. Create a local `.env` (do not commit `.env`).

5) Add pre-push checks (recommended)

- Install and configure `pre-commit` and a secrets scanner like `detect-secrets` to prevent accidental commits of secrets.

Example:
```bash
pip install pre-commit
pre-commit install
# run scan locally
pre-commit run --all-files
```

6) Final sanity / push

```bash
git add .
git commit -m "Prepare repo for public GitHub - remove secrets, add .gitignore and docs"
git remote add origin git@github.com:yourusername/global-temperature-etl-pipeline.git
git push -u origin main
```

If you want, I can:
- add a `terraform/README.md` with the exact commands you used to create the bucket and export the output, or
- add a `pre-commit` config that includes `detect-secrets` and a few basic linters.
