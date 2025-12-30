// API Configuration
const API_URL = 'http://localhost:8080';

let experienceCount = 0;
let educationCount = 0;
let skillCount = 0;

// Initialize with one entry each
document.addEventListener('DOMContentLoaded', () => {
    addExperience();
    addEducation();
    addSkillCategory();
});

function addExperience() {
    experienceCount++;
    const container = document.getElementById('experienceList');
    const item = document.createElement('div');
    item.className = 'list-item';
    item.id = `experience-${experienceCount}`;
    item.innerHTML = `
        <button type="button" class="remove-btn" onclick="removeItem('experience-${experienceCount}')">×</button>
        <div class="grid">
            <div class="form-group">
                <label>Job Title</label>
                <input type="text" class="exp-title" required>
            </div>
            <div class="form-group">
                <label>Company</label>
                <input type="text" class="exp-company" required>
            </div>
            <div class="form-group">
                <label>Location</label>
                <input type="text" class="exp-location" required>
            </div>
            <div class="form-group">
                <label>Start Date</label>
                <input type="text" class="exp-start" placeholder="MM/YYYY" required>
            </div>
            <div class="form-group">
                <label>End Date</label>
                <input type="text" class="exp-end" placeholder="MM/YYYY or Present">
            </div>
        </div>
        <div class="form-group">
            <label>Job Responsibilities (one per line)</label>
            <textarea class="exp-description" rows="4" placeholder="• Managed team of 5 engineers
• Developed REST APIs..."></textarea>
        </div>
    `;
    container.appendChild(item);
}

function addEducation() {
    educationCount++;
    const container = document.getElementById('educationList');
    const item = document.createElement('div');
    item.className = 'list-item';
    item.id = `education-${educationCount}`;
    item.innerHTML = `
        <button type="button" class="remove-btn" onclick="removeItem('education-${educationCount}')">×</button>
        <div class="grid">
            <div class="form-group">
                <label>Degree</label>
                <input type="text" class="edu-degree" required>
            </div>
            <div class="form-group">
                <label>Institution</label>
                <input type="text" class="edu-institution" required>
            </div>
            <div class="form-group">
                <label>Location</label>
                <input type="text" class="edu-location" required>
            </div>
            <div class="form-group">
                <label>Start Date</label>
                <input type="text" class="edu-start" placeholder="MM/YYYY" required>
            </div>
            <div class="form-group">
                <label>End Date</label>
                <input type="text" class="edu-end" placeholder="MM/YYYY or Expected">
            </div>
            <div class="form-group">
                <label>GPA (optional)</label>
                <input type="text" class="edu-gpa">
            </div>
        </div>
    `;
    container.appendChild(item);
}

function addSkillCategory() {
    skillCount++;
    const container = document.getElementById('skillsList');
    const item = document.createElement('div');
    item.className = 'list-item';
    item.id = `skill-${skillCount}`;
    item.innerHTML = `
        <button type="button" class="remove-btn" onclick="removeItem('skill-${skillCount}')">×</button>
        <div class="form-group">
            <label>Category</label>
            <input type="text" class="skill-category" placeholder="e.g., Programming Languages" required>
        </div>
        <div class="form-group">
            <label>Skills (comma-separated)</label>
            <input type="text" class="skill-list" placeholder="e.g., Python, JavaScript, Java" required>
        </div>
    `;
    container.appendChild(item);
}

function removeItem(id) {
    document.getElementById(id).remove();
}

// Form submission
document.getElementById('resumeForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = collectFormData();
    const generateBtn = document.getElementById('generateBtn');
    const loading = document.getElementById('loading');
    const result = document.getElementById('result');
    
    // Show loading
    generateBtn.disabled = true;
    loading.style.display = 'block';
    result.style.display = 'none';
    
    try {
        const response = await fetch(`${API_URL}/api/v1/generate-resume`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        displayResult(data);
        
    } catch (error) {
        alert('Error generating resume: ' + error.message);
        console.error('Error:', error);
    } finally {
        generateBtn.disabled = false;
        loading.style.display = 'none';
    }
});

function collectFormData() {
    // Contact info
    const contact = {
        full_name: document.getElementById('fullName').value,
        email: document.getElementById('email').value,
        phone: document.getElementById('phone').value,
        location: document.getElementById('location').value,
        linkedin: document.getElementById('linkedin').value || null,
        github: document.getElementById('github').value || null
    };
    
    // Experience
    const experience = [];
    document.querySelectorAll('#experienceList .list-item').forEach(item => {
        const descriptions = item.querySelector('.exp-description').value
            .split('\n')
            .filter(line => line.trim())
            .map(line => line.replace(/^[•\-]\s*/, ''));
        
        experience.push({
            title: item.querySelector('.exp-title').value,
            company: item.querySelector('.exp-company').value,
            location: item.querySelector('.exp-location').value,
            start_date: item.querySelector('.exp-start').value,
            end_date: item.querySelector('.exp-end').value || null,
            description: descriptions,
            achievements: []
        });
    });
    
    // Education
    const education = [];
    document.querySelectorAll('#educationList .list-item').forEach(item => {
        education.push({
            degree: item.querySelector('.edu-degree').value,
            institution: item.querySelector('.edu-institution').value,
            location: item.querySelector('.edu-location').value,
            start_date: item.querySelector('.edu-start').value,
            end_date: item.querySelector('.edu-end').value || null,
            gpa: item.querySelector('.edu-gpa').value || null
        });
    });
    
    // Skills
    const skills = [];
    document.querySelectorAll('#skillsList .list-item').forEach(item => {
        const skillList = item.querySelector('.skill-list').value
            .split(',')
            .map(s => s.trim())
            .filter(s => s);
        
        skills.push({
            category: item.querySelector('.skill-category').value,
            skills: skillList
        });
    });
    
    return {
        resume_data: {
            contact,
            summary: document.getElementById('summary').value || null,
            education,
            experience,
            skills,
            certifications: [],
            languages: []
        },
        job_description: document.getElementById('jobDescription').value,
        format: document.getElementById('format').value
    };
}

function displayResult(data) {
    const result = document.getElementById('result');
    const message = document.getElementById('resultMessage');
    const downloadLinks = document.getElementById('downloadLinks');
    
    message.textContent = data.message;
    
    let linksHTML = '';
    if (data.pdf_url) {
        linksHTML += `<a href="${API_URL}${data.pdf_url}" target="_blank">📄 Download PDF</a>`;
    }
    if (data.docx_url) {
        linksHTML += `<a href="${API_URL}${data.docx_url}" target="_blank">📝 Download DOCX</a>`;
    }
    
    if (data.optimized_content && data.optimized_content.key_matches) {
        linksHTML += `<p style="margin-top: 15px;"><strong>Key Matches:</strong> ${data.optimized_content.key_matches.join(', ')}</p>`;
    }
    
    downloadLinks.innerHTML = linksHTML;
    result.style.display = 'block';
    
    // Scroll to result
    result.scrollIntoView({ behavior: 'smooth' });
}
