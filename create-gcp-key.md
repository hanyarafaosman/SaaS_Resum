# Create GCP Service Account Key - Manual Steps

Since gcloud is not installed, follow these steps to create a service account key via GCP Console:

## Step 1: Open GCP Console

Go to: https://console.cloud.google.com/iam-admin/serviceaccounts?project=resume-saas-gen

## Step 2: Create Service Account

1. Click **"+ CREATE SERVICE ACCOUNT"**
2. **Service account name**: `resume-firestore-service`
3. **Service account ID**: `resume-firestore-service` (auto-generated)
4. **Description**: `Firestore access for Resume SaaS`
5. Click **"CREATE AND CONTINUE"**

## Step 3: Grant Permissions

1. In **"Grant this service account access to project"**:
   - Click **"Select a role"**
   - Type "Cloud Datastore User"
   - Select **"Cloud Datastore User"** role
   - Click **"CONTINUE"**
2. Skip optional step 3, click **"DONE"**

## Step 4: Create Key

1. Find your new service account in the list
2. Click on the **email** to open details
3. Go to **"KEYS"** tab
4. Click **"ADD KEY"** → **"Create new key"**
5. Select **"JSON"**
6. Click **"CREATE"**
7. The key file will download automatically
8. **Save it as**: `D:\OwnProjects\SaaS_Resum\gcp-firestore-key.json`

## Step 5: Enable Firestore API

Go to: https://console.cloud.google.com/firestore/databases?project=resume-saas-gen

If Firestore is not enabled:
1. Click **"SELECT NATIVE MODE"** (recommended) or **"SELECT DATASTORE MODE"**
2. Choose location: **us-central1** (or your preferred region)
3. Click **"CREATE DATABASE"**

## Done!

Once you have the key file saved, tell me and I'll update the docker-compose.yml to use it.
