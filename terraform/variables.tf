locals {
  data_lake_bucket = "global-temperature-data-lake"
}

variable "project" {
  description = "my-temp-etl-12345"
  type        = string
}

variable "data_lake_bucket_name" {
  description = "Optional explicit bucket name for the data lake. If empty, falls back to local.data_lake_bucket + '_' + var.project"
  type        = string
  default     = ""
}

variable "region" {
  description = "Region for GCP resources"
  type        = string
  default     = "us-central1"
}

variable "storage_class" {
  description = "Storage class type for your bucket"
  type        = string
  default     = "STANDARD"
}

variable "BQ_DATASET" {
  description = "BigQuery Dataset that raw data (from GCS) will be written to"
  type        = string
  default     = "global_temperature"
}