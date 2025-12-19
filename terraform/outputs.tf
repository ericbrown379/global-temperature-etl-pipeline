output "data_lake_bucket_name" {
  description = "The name of the data lake GCS bucket"
  value       = google_storage_bucket.data-lake-bucket.name
}
