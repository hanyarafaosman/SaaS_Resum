terraform {
  required_version = ">= 1.0"
  
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }

  # Remote backend for state storage (optional but recommended)
  backend "gcs" {
    bucket = "resume-saas-gen-terraform-state"
    prefix = "terraform/state"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Enable required APIs
resource "google_project_service" "required_apis" {
  for_each = toset([
    "run.googleapis.com",
    "containerregistry.googleapis.com",
    "cloudbuild.googleapis.com",
    "storage-api.googleapis.com",
    "firestore.googleapis.com"
  ])

  service            = each.key
  disable_on_destroy = false
}

# Cloud Storage bucket for resumes
resource "google_storage_bucket" "resumes" {
  name          = "${var.project_id}-resumes"
  location      = var.region
  force_destroy = false

  uniform_bucket_level_access = true

  lifecycle_rule {
    condition {
      age = 30  # Delete files after 30 days
    }
    action {
      type = "Delete"
    }
  }

  cors {
    origin          = ["*"]
    method          = ["GET", "HEAD"]
    response_header = ["*"]
    max_age_seconds = 3600
  }
}

# Cloud Run service for backend
resource "google_cloud_run_service" "backend" {
  name     = "resume-generator-backend"
  location = var.region

  template {
    spec {
      containers {
        image = "gcr.io/${var.project_id}/resume-backend:latest"
        
        ports {
          container_port = 8080
        }

        env {
          name  = "OLLAMA_URL"
          value = var.ollama_url
        }

        env {
          name  = "USE_OLLAMA"
          value = "false"  # Use HuggingFace API for cost optimization
        }

        env {
          name  = "HUGGINGFACE_API_KEY"
          value = var.huggingface_api_key
        }

        env {
          name  = "GCS_BUCKET"
          value = google_storage_bucket.resumes.name
        }

        resources {
          limits = {
            cpu    = "1000m"
            memory = "512Mi"
          }
        }
      }

      container_concurrency = 80
      timeout_seconds       = 300
    }

    metadata {
      annotations = {
        "autoscaling.knative.dev/minScale" = "0"  # Scale to zero for cost saving
        "autoscaling.knative.dev/maxScale" = "10"
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }

  depends_on = [google_project_service.required_apis]
}

# Cloud Run service for frontend
resource "google_cloud_run_service" "frontend" {
  name     = "resume-generator-frontend"
  location = var.region

  template {
    spec {
      containers {
        image = "gcr.io/${var.project_id}/resume-frontend:latest"
        
        ports {
          container_port = 80
        }

        env {
          name  = "API_URL"
          value = google_cloud_run_service.backend.status[0].url
        }

        resources {
          limits = {
            cpu    = "1000m"
            memory = "256Mi"
          }
        }
      }

      container_concurrency = 80
    }

    metadata {
      annotations = {
        "autoscaling.knative.dev/minScale" = "0"
        "autoscaling.knative.dev/maxScale" = "5"
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }

  depends_on = [google_project_service.required_apis]
}

# Allow unauthenticated access to backend API
resource "google_cloud_run_service_iam_member" "backend_public" {
  service  = google_cloud_run_service.backend.name
  location = google_cloud_run_service.backend.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# Allow unauthenticated access to frontend
resource "google_cloud_run_service_iam_member" "frontend_public" {
  service  = google_cloud_run_service.frontend.name
  location = google_cloud_run_service.frontend.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# Service account for Cloud Run services
resource "google_service_account" "cloud_run" {
  account_id   = "resume-generator-sa"
  display_name = "Resume Generator Service Account"
}

# Grant service account access to storage bucket
resource "google_storage_bucket_iam_member" "cloud_run_storage" {
  bucket = google_storage_bucket.resumes.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.cloud_run.email}"
}

# Firestore database for user data (optional)
resource "google_firestore_database" "database" {
  name        = "(default)"
  location_id = var.region
  type        = "FIRESTORE_NATIVE"

  depends_on = [google_project_service.required_apis]
}
