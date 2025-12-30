output "backend_url" {
  description = "URL of the backend Cloud Run service"
  value       = google_cloud_run_service.backend.status[0].url
}

output "frontend_url" {
  description = "URL of the frontend Cloud Run service"
  value       = google_cloud_run_service.frontend.status[0].url
}

output "bucket_name" {
  description = "Name of the storage bucket for resumes"
  value       = google_storage_bucket.resumes.name
}

output "service_account_email" {
  description = "Service account email"
  value       = google_service_account.cloud_run.email
}
