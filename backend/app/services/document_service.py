import os
from typing import Dict, Any, Tuple
from pathlib import Path
import uuid
from datetime import datetime

# Document generation libraries
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

class DocumentService:
    """
    Service for generating PDF and DOCX documents.
    """
    
    def __init__(self):
        self.output_dir = Path(os.getenv("OUTPUT_DIR", "/tmp/resumes"))
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_pdf(self, resume_data: Dict[str, Any]) -> str:
        """Generate PDF resume."""
        file_id = str(uuid.uuid4())
        filename = f"resume_{file_id}.pdf"
        filepath = self.output_dir / filename
        
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=6,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#34495E'),
            spaceBefore=12,
            spaceAfter=6,
            borderWidth=1,
            borderColor=colors.HexColor('#3498DB'),
            borderPadding=3
        )
        
        # Contact Information
        contact = resume_data.get('contact', {})
        story.append(Paragraph(contact.get('full_name', 'N/A'), title_style))
        
        contact_info = f"{contact.get('email', '')} | {contact.get('phone', '')} | {contact.get('location', '')}"
        if contact.get('linkedin'):
            contact_info += f" | LinkedIn: {contact.get('linkedin')}"
        story.append(Paragraph(contact_info, styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Summary
        if resume_data.get('summary'):
            story.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
            story.append(Paragraph(resume_data['summary'], styles['Normal']))
            story.append(Spacer(1, 0.15*inch))
        
        # Experience
        if resume_data.get('experience'):
            story.append(Paragraph("PROFESSIONAL EXPERIENCE", heading_style))
            for exp in resume_data['experience']:
                exp_title = f"<b>{exp.get('title', '')}</b> - {exp.get('company', '')}"
                story.append(Paragraph(exp_title, styles['Normal']))
                
                exp_details = f"{exp.get('location', '')} | {exp.get('start_date', '')} - {exp.get('end_date', 'Present')}"
                story.append(Paragraph(exp_details, styles['Italic']))
                
                for desc in exp.get('description', []):
                    story.append(Paragraph(f"• {desc}", styles['Normal']))
                
                story.append(Spacer(1, 0.1*inch))
        
        # Education
        if resume_data.get('education'):
            story.append(Paragraph("EDUCATION", heading_style))
            for edu in resume_data['education']:
                edu_title = f"<b>{edu.get('degree', '')}</b> - {edu.get('institution', '')}"
                story.append(Paragraph(edu_title, styles['Normal']))
                
                edu_details = f"{edu.get('location', '')} | {edu.get('start_date', '')} - {edu.get('end_date', 'Present')}"
                story.append(Paragraph(edu_details, styles['Italic']))
                story.append(Spacer(1, 0.1*inch))
        
        # Skills
        if resume_data.get('skills'):
            story.append(Paragraph("SKILLS", heading_style))
            for skill_cat in resume_data['skills']:
                skills_text = f"<b>{skill_cat.get('category', '')}:</b> {', '.join(skill_cat.get('skills', []))}"
                story.append(Paragraph(skills_text, styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(story)
        return str(filepath)
    
    def generate_docx(self, resume_data: Dict[str, Any]) -> str:
        """Generate DOCX resume."""
        file_id = str(uuid.uuid4())
        filename = f"resume_{file_id}.docx"
        filepath = self.output_dir / filename
        
        doc = Document()
        
        # Set margins
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(0.75)
            section.bottom_margin = Inches(0.75)
            section.left_margin = Inches(0.75)
            section.right_margin = Inches(0.75)
        
        # Contact Information
        contact = resume_data.get('contact', {})
        name = doc.add_heading(contact.get('full_name', 'N/A'), 0)
        name.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        contact_para = doc.add_paragraph()
        contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_text = f"{contact.get('email', '')} | {contact.get('phone', '')} | {contact.get('location', '')}"
        if contact.get('linkedin'):
            contact_text += f" | {contact.get('linkedin')}"
        contact_para.add_run(contact_text)
        
        # Summary
        if resume_data.get('summary'):
            doc.add_heading('PROFESSIONAL SUMMARY', 1)
            doc.add_paragraph(resume_data['summary'])
        
        # Experience
        if resume_data.get('experience'):
            doc.add_heading('PROFESSIONAL EXPERIENCE', 1)
            for exp in resume_data['experience']:
                exp_heading = doc.add_paragraph()
                exp_heading.add_run(f"{exp.get('title', '')} - {exp.get('company', '')}").bold = True
                
                exp_details = doc.add_paragraph()
                exp_details.add_run(f"{exp.get('location', '')} | {exp.get('start_date', '')} - {exp.get('end_date', 'Present')}").italic = True
                
                for desc in exp.get('description', []):
                    doc.add_paragraph(desc, style='List Bullet')
        
        # Education
        if resume_data.get('education'):
            doc.add_heading('EDUCATION', 1)
            for edu in resume_data['education']:
                edu_heading = doc.add_paragraph()
                edu_heading.add_run(f"{edu.get('degree', '')} - {edu.get('institution', '')}").bold = True
                
                edu_details = doc.add_paragraph()
                edu_details.add_run(f"{edu.get('location', '')} | {edu.get('start_date', '')} - {edu.get('end_date', 'Present')}").italic = True
        
        # Skills
        if resume_data.get('skills'):
            doc.add_heading('SKILLS', 1)
            for skill_cat in resume_data['skills']:
                skills_para = doc.add_paragraph()
                skills_para.add_run(f"{skill_cat.get('category', '')}: ").bold = True
                skills_para.add_run(', '.join(skill_cat.get('skills', [])))
        
        doc.save(str(filepath))
        return str(filepath)
    
    def generate_both(self, resume_data: Dict[str, Any]) -> Tuple[str, str]:
        """Generate both PDF and DOCX."""
        pdf_path = self.generate_pdf(resume_data)
        docx_path = self.generate_docx(resume_data)
        return pdf_path, docx_path
