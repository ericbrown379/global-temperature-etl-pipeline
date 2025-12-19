# Terraform for global-temperature-etl-pipeline

This folder contains Terraform configuration to create:
- a GCS bucket for the data lake
- a BigQuery dataset for processed data

Quick commands (run from the `terraform/` directory):

1) Initialize Terraform plugins

```bash
terraform init
```

2) Plan (recommended)

```bash
terraform plan -out=tfplan -var="project=my-temp-etl-12345"
```

3) Apply (create resources)

```bash
terraform apply -auto-approve tfplan
```

4) Get the bucket name (output provided by the module)

```bash
terraform output -raw data_lake_bucket_name
```

Notes
- Make sure `GOOGLE_APPLICATION_CREDENTIALS` points to a service account JSON that has permission to create resources in the target project, or run `gcloud auth login` with an account that has the necessary permissions.
- If Terraform fails with permission errors, ask a project owner to grant the service account `roles/storage.admin` (or grant it via console/IAM) so it can create buckets.
- Do not commit Terraform state files to the repo. The `.gitignore` already excludes `terraform.tfstate`.
