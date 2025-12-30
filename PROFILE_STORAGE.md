# User Profile Storage - Testing Guide

The system now supports saving and loading user profiles so they don't need to fill in their data every time!

## API Endpoints

### 1. Save Profile
**POST** `/api/v1/profile/save`

```powershell
$profileData = @{
    user_id = "john.doe@example.com"
    profile_data = @{
        contact = @{
            full_name = "John Doe"
            email = "john.doe@example.com"
            phone = "+1234567890"
            location = "San Francisco, CA"
            linkedin = "linkedin.com/in/johndoe"
            github = "github.com/johndoe"
        }
        summary = "Senior Software Engineer with 10 years of experience"
        education = @(
            @{
                degree = "BS Computer Science"
                institution = "Stanford University"
                location = "Stanford, CA"
                start_date = "2010"
                end_date = "2014"
            }
        )
        experience = @(
            @{
                title = "Senior Software Engineer"
                company = "Tech Corp"
                location = "San Francisco, CA"
                start_date = "2018-01"
                end_date = "Present"
                description = @(
                    "Led development of cloud infrastructure"
                    "Managed team of 5 engineers"
                )
            }
        )
        skills = @(
            @{
                category = "Programming Languages"
                skills = @("Python", "JavaScript", "Go")
            }
        )
    }
}

$json = $profileData | ConvertTo-Json -Depth 10
Invoke-RestMethod -Uri "http://localhost:8080/api/v1/profile/save" -Method Post -Body $json -ContentType "application/json"
```

### 2. Load Profile
**POST** `/api/v1/profile/load`

```powershell
$loadRequest = @{
    user_id = "john.doe@example.com"
}

$json = $loadRequest | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8080/api/v1/profile/load" -Method Post -Body $json -ContentType "application/json"
```

### 3. Check if Profile Exists
**GET** `/api/v1/profile/check/{user_id}`

```powershell
curl "http://localhost:8080/api/v1/profile/check/john.doe@example.com" -UseBasicParsing | ConvertFrom-Json
```

### 4. Delete Profile
**DELETE** `/api/v1/profile/delete`

```powershell
$deleteRequest = @{
    user_id = "john.doe@example.com"
}

$json = $deleteRequest | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8080/api/v1/profile/delete" -Method Delete -Body $json -ContentType "application/json"
```

## Frontend Integration

Update your frontend to:

1. **On first visit**: Ask for email/user ID
2. **Check if profile exists**: Call `/api/v1/profile/check/{email}`
3. **If exists**: Load profile data automatically
4. **After filling form**: Show "Save for next time" button
5. **On save**: Call `/api/v1/profile/save`

## Privacy & Security

- User IDs are hashed (SHA256) before storage
- No authentication required (add later for production)
- Data stored in Firestore `user_profiles` collection
- Can add encryption for sensitive data if needed

## Test the API

Open: http://localhost:8080/docs

Look for the **"User Profile"** section to test the endpoints!
