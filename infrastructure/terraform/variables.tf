variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

variable "huggingface_api_key" {
  description = "HuggingFace API Key for LLM"
  type        = string
  sensitive   = true
}

variable "ollama_url" {
  description = "Ollama URL (if using Ollama)"
  type        = string
  default     = ""
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}
