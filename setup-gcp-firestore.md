# GCP Firestore Setup Guide

## Option 1: Use Application Default Credentials (Recommended for Development)

This method uses your Google Cloud account credentials without needing a service account key file.

### Steps:

1. **Install Google Cloud SDK** (if not installed):
   - Download from: https://cloud.google.com/sdk/docs/install
   - Or use: `choco install gcloudsdk` (if you have Chocolatey)

2. **Authenticate with your Google account**:
   ```powershell
   gcloud auth application-default login
   ```
   This will open a browser window to sign in with your Google account.

3. **Set your project**:
   ```powershell
   gcloud config set project resume-saas-gen
   ```

4. **Enable Firestore API** (if not already enabled):
   ```powershell
   gcloud services enable firestore.googleapis.com
   ```

5. **Restart the backend**:
   ```powershell
   docker-compose up -d --force-recreate backend
   ```

The credentials will be automatically mounted from:
- Windows: `%APPDATA%\gcloud\application_default_credentials.json`
- The Docker container will use these credentials automatically

---

## Option 2: Use Service Account Key (For Production)

### Steps:

1. **Create a service account**:
   ```powershell
   gcloud iam service-accounts create resume-saas-firestore `
     --display-name="Resume SaaS Firestore Service Account" `
     --project=resume-saas-gen
   ```

2. **Grant Firestore permissions**:
   ```powershell
   gcloud projects add-iam-policy-binding resume-saas-gen `
     --member="serviceAccount:resume-saas-firestore@resume-saas-gen.iam.gserviceaccount.com" `
     --role="roles/datastore.user"
   ```

3. **Create and download key**:
   ```powershell
   gcloud iam service-accounts keys create gcp-firestore-key.json `
     --iam-account=resume-saas-firestore@resume-saas-gen.iam.gserviceaccount.com
   ```

4. **Update docker-compose.yml**:
   Uncomment these lines and update the path:
   ```yaml
   environment:
     - GOOGLE_APPLICATION_CREDENTIALS=/app/gcp-key.json
   volumes:
     - D:/OwnProjects/SaaS_Resum/gcp-firestore-key.json:/app/gcp-key.json:ro
   ```

5. **Restart backend**:
   ```powershell
   docker-compose up -d --force-recreate backend
   ```

---

## Option 3: Quick Test with API Key (Temporary)

For quick testing, you can use your existing Gemini API key owner account:

1. Just restart the backend:
   ```powershell
   docker-compose up -d --force-recreate backend
   ```

2. Check logs:
   ```powershell
   docker logs saas_resum-backend-1 -f
   ```

The backend will attempt to use default credentials from your system.

---

## Verify Connection

After setup, test the connection:

```powershell
# Check health
curl http://localhost:8080/api/v1/analytics/health -UseBasicParsing | ConvertFrom-Json

# Generate a test resume to save data
# Then check analytics
curl http://localhost:8080/api/v1/analytics/summary -UseBasicParsing | ConvertFrom-Json
```

## Firestore Console

View your data at:
https://console.firebase.google.com/project/resume-saas-gen/firestore

Or:
https://console.cloud.google.com/firestore/databases/-default-/data/panel/resume_generations?project=resume-saas-gen
