# Quick Start Guide

## Local Development (5 minutes)

### 1. Prerequisites
- Docker and Docker Compose installed
- Python 3.11+ (for local testing)

### 2. Start the Application

```bash
# Clone the repo
git clone <your-repo>
cd SaaS_Resum

# Start all services
docker-compose up --build
```

### 3. Pull the LLM Model

```bash
# In a new terminal, find the ollama container
docker ps

# Pull Mistral model (recommended for quality)
docker exec -it <ollama-container-id> ollama pull mistral

# OR pull a smaller/faster model
docker exec -it <ollama-container-id> ollama pull llama2:7b
```

### 4. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8080
- API Docs: http://localhost:8080/docs

## GCP Deployment (30 minutes)

### 1. Setup GCP Project

```bash
# Install gcloud CLI if not installed
# https://cloud.google.com/sdk/docs/install

# Login and set project
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Enable billing
# https://console.cloud.google.com/billing
```

### 2. Get HuggingFace API Key (Free)

1. Sign up at https://huggingface.co/
2. Go to Settings → Access Tokens
3. Create new token → Copy it

### 3. Run Setup Script

```bash
cd infrastructure/scripts
chmod +x setup.sh
./setup.sh
# Follow the prompts
```

### 4. Configure and Deploy

```bash
cd ../terraform

# Edit terraform.tfvars
# Add your HuggingFace API key

# Deploy infrastructure
terraform init
terraform plan
terraform apply
```

### 5. Setup GitHub Actions

1. Fork/create GitHub repository
2. Add secrets in GitHub (Settings → Secrets):
   - `GCP_PROJECT_ID`
   - `GCP_SA_KEY` (download from GCP Console)
   - `HUGGINGFACE_API_KEY`

3. Push code:
```bash
git remote add origin <your-github-repo>
git push -u origin main
```

### 6. Access Your Live App

```bash
# Get URLs from Terraform output
terraform output frontend_url
terraform output backend_url
```

## Testing the Application

### Sample Resume Data

Use this test data to quickly try the application:

**Contact:**
- Name: John Doe
- Email: john@example.com
- Phone: (555) 123-4567
- Location: San Francisco, CA

**Experience:**
- Title: Senior Software Engineer
- Company: Tech Corp
- Duration: 2020 - Present
- Responsibilities:
  - Led team of 5 engineers
  - Developed microservices architecture
  - Improved system performance by 40%

**Education:**
- Degree: B.S. Computer Science
- University: State University
- Year: 2020

**Skills:**
- Programming: Python, JavaScript, Go
- Cloud: AWS, GCP, Docker, Kubernetes
- Databases: PostgreSQL, MongoDB

**Job Description (Sample):**
```
We're looking for a Senior Software Engineer with 3+ years experience in:
- Python and microservices
- Cloud platforms (AWS/GCP)
- Kubernetes and container orchestration
- Team leadership
- RESTful API design
```

## Common Issues

### Issue: Port already in use
```bash
# Change ports in docker-compose.yml
ports:
  - "8081:8080"  # Backend
  - "3001:80"    # Frontend
```

### Issue: Ollama not responding
```bash
# Check if Ollama is running
docker logs <ollama-container-id>

# Restart Ollama
docker-compose restart ollama
```

### Issue: Out of memory
```bash
# Use a smaller model
docker exec -it <ollama-container-id> ollama pull phi
```

### Issue: Cloud Run deployment fails
```bash
# Check logs
gcloud run services logs read resume-generator-backend

# Verify service account permissions
gcloud projects get-iam-policy YOUR_PROJECT_ID
```

## Next Steps

1. ✅ Customize the resume templates in `backend/app/services/document_service.py`
2. ✅ Add more LLM models in `backend/app/services/llm_service.py`
3. ✅ Enhance the frontend UI in `frontend/public/index.html`
4. ✅ Add authentication (Firebase, Auth0, etc.)
5. ✅ Set up monitoring and alerts in GCP
6. ✅ Add unit tests in `backend/tests/`
7. ✅ Configure custom domain in Cloud Run

## Cost Monitoring

```bash
# Set up budget alert
gcloud billing budgets create \
  --billing-account=BILLING_ACCOUNT_ID \
  --display-name="Resume Generator Budget" \
  --budget-amount=20USD

# Check current costs
gcloud billing projects describe YOUR_PROJECT_ID
```

## Support

- 📚 Full documentation: [README.md](README.md)
- 🐛 Issues: GitHub Issues
- 💬 Questions: GitHub Discussions
- 📧 Email: your-email@example.com

---

**Estimated Time to Production:**
- Local Development: 5 minutes
- GCP Deployment: 30 minutes
- Custom Configuration: 1-2 hours

**Monthly Cost (Low Usage):** $2-7
**Monthly Cost (Moderate Usage):** $15-30
