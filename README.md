# AI Resume Generator SaaS

An AI-powered SaaS application that generates ATS-optimized resumes aligned with job descriptions using open-source LLMs. Built for Google Cloud Platform with minimal cost infrastructure.

## 🚀 Features

- **AI-Powered Optimization**: Uses open-source LLMs (Mistral, Llama) to align resumes with job descriptions
- **Multiple Output Formats**: Generate resumes in PDF and DOCX formats
- **ATS-Friendly**: Optimized for Applicant Tracking Systems
- **Cloud-Native**: Deployed on GCP Cloud Run with auto-scaling
- **Cost-Optimized**: Scales to zero when not in use, minimizing costs
- **CI/CD Pipeline**: Automated deployment with GitHub Actions
- **Infrastructure as Code**: Complete Terraform configuration for GCP

## 📋 Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Frontend  │─────▶│   Backend    │─────▶│  LLM Service│
│  (Nginx)    │      │  (FastAPI)   │      │  (Ollama/HF)│
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │ Cloud Storage│
                     │  (Resumes)   │
                     └──────────────┘
```

### Tech Stack

- **Backend**: Python FastAPI
- **Frontend**: HTML/CSS/JavaScript (Static)
- **LLM**: Ollama (self-hosted) or HuggingFace API
- **Document Generation**: ReportLab (PDF), python-docx (DOCX)
- **Infrastructure**: GCP Cloud Run, Cloud Storage, Terraform
- **CI/CD**: GitHub Actions
- **Containerization**: Docker

## 💰 Cost Estimation

For minimal usage (< 100 resumes/month):
- **Cloud Run**: ~$0-5/month (scales to zero)
- **Cloud Storage**: ~$0.50/month
- **Container Registry**: ~$0.50/month
- **Networking**: ~$1/month
- **Total**: ~$2-7/month

For moderate usage (1000 resumes/month):
- **Total**: ~$15-30/month

## 🛠️ Prerequisites

- Google Cloud Platform account with billing enabled
- `gcloud` CLI installed
- `terraform` installed
- `docker` and `docker-compose` installed
- GitHub account (for CI/CD)
- HuggingFace API key (free tier available)

## 📦 Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd SaaS_Resum
```

### 2. Local Development Setup

```bash
# Install backend dependencies
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..

# Run with Docker Compose
docker-compose up --build
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8080
- API Docs: http://localhost:8080/docs

### 3. Setup Ollama (Optional for local LLM)

```bash
# Pull Mistral model
docker exec -it <ollama-container-id> ollama pull mistral

# Or use a smaller model
docker exec -it <ollama-container-id> ollama pull llama2:7b
```

## 🌐 GCP Deployment

### 1. Initial Setup

```bash
# Run the setup script
cd infrastructure/scripts
chmod +x setup.sh
./setup.sh
```

This script will:
- Enable required GCP APIs
- Create Terraform state bucket
- Generate `terraform.tfvars` template

### 2. Configure Terraform

```bash
cd infrastructure/terraform

# Edit terraform.tfvars with your values
nano terraform.tfvars
```

```hcl
project_id           = "your-gcp-project-id"
region              = "us-central1"
huggingface_api_key = "your-huggingface-api-key"
environment         = "production"
```

### 3. Deploy Infrastructure

```bash
# Initialize Terraform
terraform init

# Review the plan
terraform plan

# Apply the configuration
terraform apply
```

### 4. Setup GitHub Secrets

Add these secrets to your GitHub repository (Settings → Secrets and variables → Actions):

- `GCP_PROJECT_ID`: Your GCP project ID
- `GCP_SA_KEY`: Service account JSON key with Cloud Run Admin permissions
- `HUGGINGFACE_API_KEY`: Your HuggingFace API key

### 5. Deploy Application

```bash
# Push to main branch to trigger deployment
git add .
git commit -m "Initial deployment"
git push origin main
```

GitHub Actions will automatically:
1. Build Docker images
2. Push to Google Container Registry
3. Deploy to Cloud Run
4. Run health checks

## 🔑 Getting HuggingFace API Key

1. Go to https://huggingface.co/
2. Sign up for a free account
3. Go to Settings → Access Tokens
4. Create a new token with "read" permission
5. Copy the token for use in deployment

## 📝 Usage

### Via Web Interface

1. Open the frontend URL (from Terraform output or Cloud Run console)
2. Fill in your resume information:
   - Contact details
   - Work experience
   - Education
   - Skills
3. Paste the job description you're applying to
4. Select output format (PDF, DOCX, or both)
5. Click "Generate Resume"
6. Download your optimized resume

### Via API

```bash
# Example API request
curl -X POST "https://your-backend-url/api/v1/generate-resume" \
  -H "Content-Type: application/json" \
  -d @resume_request.json
```

See [API Documentation](http://your-backend-url/docs) for complete API reference.

## 🧪 Testing

```bash
# Run backend tests
cd backend
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```

## 🔧 Configuration

### Environment Variables

#### Backend
- `PORT`: Server port (default: 8080)
- `OLLAMA_URL`: Ollama service URL
- `USE_OLLAMA`: Use Ollama instead of HuggingFace (true/false)
- `HUGGINGFACE_API_KEY`: HuggingFace API key
- `LLM_MODEL`: Model name (e.g., "mistral")
- `OUTPUT_DIR`: Directory for generated files
- `GCS_BUCKET`: GCS bucket name for storage

#### Frontend
- `API_URL`: Backend API URL

## 📊 Monitoring

### Cloud Run Metrics
- Navigate to Cloud Run in GCP Console
- View metrics for requests, latency, and errors
- Set up alerts for error rates or high latency

### Logging
```bash
# View backend logs
gcloud run services logs read resume-generator-backend --region us-central1

# Stream logs
gcloud run services logs tail resume-generator-backend --region us-central1
```

## 🔄 CI/CD Pipeline

The project includes three GitHub Actions workflows:

1. **CI Pipeline** (`ci.yml`): Runs on PRs
   - Code formatting checks
   - Linting
   - Unit tests
   - Docker build tests

2. **Backend Deploy** (`deploy-backend.yml`): Deploys backend on push to main
   - Builds Docker image
   - Pushes to GCR
   - Deploys to Cloud Run
   - Runs health checks

3. **Frontend Deploy** (`deploy-frontend.yml`): Deploys frontend on push to main
   - Builds Docker image
   - Pushes to GCR
   - Deploys to Cloud Run

4. **Terraform** (`terraform.yml`): Manages infrastructure
   - Plans on PRs
   - Applies on push to main

## 🛡️ Security Best Practices

1. **API Keys**: Never commit API keys to the repository
2. **Service Accounts**: Use minimal required permissions
3. **CORS**: Configure CORS properly in production
4. **Authentication**: Add authentication for production use
5. **Rate Limiting**: Implement rate limiting to prevent abuse
6. **Data Privacy**: Don't log or store sensitive user data

## 🐛 Troubleshooting

### Issue: Cloud Run deployment fails
```bash
# Check service account permissions
gcloud projects get-iam-policy YOUR_PROJECT_ID

# Ensure the service account has these roles:
# - roles/run.admin
# - roles/storage.admin
# - roles/iam.serviceAccountUser
```

### Issue: LLM not responding
```bash
# If using Ollama locally
docker exec -it <ollama-container> ollama list
docker exec -it <ollama-container> ollama pull mistral

# If using HuggingFace
# Verify your API key is valid and has not exceeded rate limits
```

### Issue: Documents not generating
```bash
# Check backend logs
docker logs <backend-container>

# Verify dependencies
pip install reportlab python-docx
```

## 📈 Scaling Considerations

For higher traffic, consider:

1. **Increase Cloud Run instances**:
   ```bash
   gcloud run services update resume-generator-backend \
     --max-instances=50 \
     --min-instances=1
   ```

2. **Use Cloud CDN** for frontend caching

3. **Implement Cloud Tasks** for async resume generation

4. **Add Redis** for caching LLM responses

5. **Use Vertex AI** for managed LLM service (higher cost but better performance)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- ReportLab and python-docx for document generation
- Ollama for making LLMs accessible
- Google Cloud Platform for scalable infrastructure
- HuggingFace for open-source LLM models

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check the [API Documentation](http://your-backend-url/docs)
- Review GCP logs for deployment issues

## 🗺️ Roadmap

- [ ] Add user authentication and accounts
- [ ] Multiple resume templates
- [ ] Cover letter generation
- [ ] LinkedIn profile optimization
- [ ] Job application tracking
- [ ] Resume analytics and scoring
- [ ] Integration with job boards
- [ ] Mobile app

## 💡 Tips for Cost Optimization

1. **Use HuggingFace Inference API** instead of self-hosting Ollama
2. **Enable Cloud Run scale-to-zero** (already configured)
3. **Set lifecycle policies** on Cloud Storage (30-day deletion)
4. **Use Cloud Run minimum instances = 0**
5. **Compress frontend assets**
6. **Enable CDN caching** for static assets
7. **Monitor usage** with GCP Budget Alerts

---

Made with ❤️ for job seekers worldwide
