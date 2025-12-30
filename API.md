# API Documentation

## Base URL

- **Local Development**: `http://localhost:8080`
- **Production**: `https://your-cloud-run-url`

## Authentication

Currently, the API does not require authentication. For production use, implement authentication using:
- Firebase Authentication
- Auth0
- API Keys
- OAuth 2.0

## Endpoints

### 1. Health Check

Check if the API is running.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy"
}
```

---

### 2. Generate Resume

Generate an optimized resume based on user data and job description.

**Endpoint:** `POST /api/v1/generate-resume`

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "resume_data": {
    "contact": {
      "full_name": "John Doe",
      "email": "john@example.com",
      "phone": "(555) 123-4567",
      "location": "San Francisco, CA",
      "linkedin": "https://linkedin.com/in/johndoe",
      "github": "https://github.com/johndoe"
    },
    "summary": "Experienced software engineer with 5+ years in full-stack development...",
    "education": [
      {
        "degree": "B.S. Computer Science",
        "institution": "University of California",
        "location": "Berkeley, CA",
        "start_date": "08/2015",
        "end_date": "05/2019",
        "gpa": "3.8"
      }
    ],
    "experience": [
      {
        "title": "Senior Software Engineer",
        "company": "Tech Corp",
        "location": "San Francisco, CA",
        "start_date": "01/2020",
        "end_date": null,
        "description": [
          "Led development of microservices architecture",
          "Mentored junior developers",
          "Improved system performance by 40%"
        ],
        "achievements": []
      }
    ],
    "skills": [
      {
        "category": "Programming Languages",
        "skills": ["Python", "JavaScript", "Go", "Java"]
      },
      {
        "category": "Cloud & DevOps",
        "skills": ["AWS", "GCP", "Docker", "Kubernetes", "Terraform"]
      }
    ],
    "certifications": [
      "AWS Certified Solutions Architect",
      "Google Cloud Professional"
    ],
    "languages": ["English (Native)", "Spanish (Intermediate)"]
  },
  "job_description": "We are seeking a Senior Software Engineer with expertise in cloud technologies...",
  "format": "both"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Resume generated successfully",
  "pdf_url": "/api/v1/download/resume_abc123.pdf",
  "docx_url": "/api/v1/download/resume_abc123.docx",
  "optimized_content": {
    "key_matches": ["Python", "Cloud Technologies", "Microservices"],
    "suggestions": ["Consider highlighting Docker experience", "Add more quantifiable achievements"]
  }
}
```

**Status Codes:**
- `200 OK`: Resume generated successfully
- `400 Bad Request`: Invalid input data
- `500 Internal Server Error`: Server error

---

### 3. Download Resume

Download a generated resume file.

**Endpoint:** `GET /api/v1/download/{filename}`

**Parameters:**
- `filename` (path parameter): Name of the file to download

**Response:**
- Content-Type: `application/pdf` or `application/vnd.openxmlformats-officedocument.wordprocessingml.document`
- File download

**Status Codes:**
- `200 OK`: File found and returned
- `404 Not Found`: File not found

---

### 4. Extract Keywords

Extract keywords from a job description.

**Endpoint:** `GET /api/v1/keywords`

**Query Parameters:**
- `job_description` (string, required): The job description text

**Example:**
```
GET /api/v1/keywords?job_description=Looking for Python developer with AWS experience
```

**Response:**
```json
{
  "keywords": ["python", "aws", "developer"]
}
```

**Status Codes:**
- `200 OK`: Keywords extracted successfully
- `400 Bad Request`: Missing job description

---

## Data Models

### ContactInfo
```typescript
{
  full_name: string;
  email: string (email format);
  phone: string;
  location: string;
  linkedin?: string (URL);
  github?: string (URL);
  portfolio?: string (URL);
}
```

### Education
```typescript
{
  degree: string;
  institution: string;
  location: string;
  start_date: string;
  end_date?: string;
  gpa?: string;
  description?: string;
}
```

### Experience
```typescript
{
  title: string;
  company: string;
  location: string;
  start_date: string;
  end_date?: string;
  description: string[];
  achievements?: string[];
}
```

### Skill
```typescript
{
  category: string;
  skills: string[];
}
```

### ResumeData
```typescript
{
  contact: ContactInfo;
  summary?: string;
  education: Education[];
  experience: Experience[];
  skills: Skill[];
  certifications?: string[];
  languages?: string[];
}
```

### ResumeRequest
```typescript
{
  resume_data: ResumeData;
  job_description: string;
  format: "pdf" | "docx" | "both";
}
```

---

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

Common error codes:
- `400 Bad Request`: Invalid input
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

---

## Rate Limiting

Currently, no rate limiting is implemented. For production:

**Recommended Limits:**
- Anonymous users: 10 requests/hour
- Authenticated users: 100 requests/hour
- Premium users: 1000 requests/hour

---

## Examples

### cURL

```bash
# Generate resume
curl -X POST "http://localhost:8080/api/v1/generate-resume" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_data": {
      "contact": {
        "full_name": "John Doe",
        "email": "john@example.com",
        "phone": "555-1234",
        "location": "San Francisco, CA"
      },
      "education": [],
      "experience": [],
      "skills": []
    },
    "job_description": "Software Engineer position",
    "format": "pdf"
  }'

# Download resume
curl -O "http://localhost:8080/api/v1/download/resume_abc123.pdf"
```

### Python

```python
import requests

# Generate resume
url = "http://localhost:8080/api/v1/generate-resume"
data = {
    "resume_data": {
        "contact": {
            "full_name": "John Doe",
            "email": "john@example.com",
            "phone": "555-1234",
            "location": "San Francisco, CA"
        },
        "education": [],
        "experience": [],
        "skills": []
    },
    "job_description": "Software Engineer position",
    "format": "both"
}

response = requests.post(url, json=data)
result = response.json()

# Download files
if result["pdf_url"]:
    pdf_response = requests.get(f"http://localhost:8080{result['pdf_url']}")
    with open("resume.pdf", "wb") as f:
        f.write(pdf_response.content)
```

### JavaScript

```javascript
// Generate resume
const response = await fetch('http://localhost:8080/api/v1/generate-resume', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    resume_data: {
      contact: {
        full_name: "John Doe",
        email: "john@example.com",
        phone: "555-1234",
        location: "San Francisco, CA"
      },
      education: [],
      experience: [],
      skills: []
    },
    job_description: "Software Engineer position",
    format: "pdf"
  })
});

const result = await response.json();
console.log(result);
```

---

## Interactive Documentation

FastAPI provides interactive API documentation:

- **Swagger UI**: `http://localhost:8080/docs`
- **ReDoc**: `http://localhost:8080/redoc`

These interfaces allow you to:
- View all endpoints
- Test API calls
- See request/response schemas
- Download OpenAPI specification

---

## Webhooks (Future Feature)

Planned webhook support for:
- Resume generation completion
- Batch processing
- Job matching notifications

---

## SDK Support (Future)

Planned SDKs:
- Python SDK
- JavaScript/TypeScript SDK
- Go SDK

---

## Versioning

The API uses URL versioning: `/api/v1/`

Breaking changes will result in a new version: `/api/v2/`

Current version: **v1.0.0**
