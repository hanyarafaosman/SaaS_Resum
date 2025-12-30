#!/bin/bash

# Setup script for GCP infrastructure
# This script helps initialize the project

set -e

echo "🚀 Resume Generator - GCP Setup Script"
echo "========================================"

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI not found. Please install it first:"
    echo "https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if terraform is installed
if ! command -v terraform &> /dev/null; then
    echo "❌ Terraform not found. Please install it first:"
    echo "https://www.terraform.io/downloads"
    exit 1
fi

# Prompt for project ID
read -p "Enter your GCP Project ID: " PROJECT_ID

# Prompt for region
read -p "Enter your preferred region (default: us-central1): " REGION
REGION=${REGION:-us-central1}

# Set the project
echo "📝 Setting GCP project to $PROJECT_ID..."
gcloud config set project $PROJECT_ID

# Enable billing (user must do this manually)
echo ""
echo "⚠️  Make sure billing is enabled for your project:"
echo "https://console.cloud.google.com/billing/linkedaccount?project=$PROJECT_ID"
read -p "Press enter when billing is enabled..."

# Enable required APIs
echo "🔧 Enabling required APIs..."
gcloud services enable \
    run.googleapis.com \
    containerregistry.googleapis.com \
    cloudbuild.googleapis.com \
    storage-api.googleapis.com \
    firestore.googleapis.com

# Create terraform state bucket
STATE_BUCKET="${PROJECT_ID}-terraform-state"
echo "📦 Creating Terraform state bucket: $STATE_BUCKET..."
gsutil mb -p $PROJECT_ID -l $REGION gs://$STATE_BUCKET/ || echo "Bucket may already exist"
gsutil versioning set on gs://$STATE_BUCKET/

# Create terraform.tfvars
echo "📝 Creating terraform.tfvars..."
cat > ../terraform/terraform.tfvars <<EOF
project_id           = "$PROJECT_ID"
region              = "$REGION"
huggingface_api_key = ""  # Add your HuggingFace API key here
environment         = "production"
EOF

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Add your HuggingFace API key to infrastructure/terraform/terraform.tfvars"
echo "2. Update backend bucket in infrastructure/terraform/main.tf"
echo "3. Run: cd infrastructure/terraform && terraform init"
echo "4. Run: terraform plan"
echo "5. Run: terraform apply"
echo ""
echo "📚 See README.md for complete deployment instructions"
