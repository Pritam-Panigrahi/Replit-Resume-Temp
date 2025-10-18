from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER
import os

def generate_resume_pdf(user_data, resume_text, output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='#1a365d',
        spaceAfter=6,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#2c5282',
        spaceAfter=6,
        spaceBefore=12
    )
    
    contact_style = ParagraphStyle(
        'Contact',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_CENTER,
        spaceAfter=12
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=6
    )
    
    story.append(Paragraph(user_data.get('name', 'Resume').upper(), title_style))
    
    contact_info = []
    if user_data.get('phone'):
        contact_info.append(user_data['phone'])
    if user_data.get('email'):
        contact_info.append(user_data['email'])
    if user_data.get('location'):
        contact_info.append(user_data['location'])
    
    if contact_info:
        story.append(Paragraph(' | '.join(contact_info), contact_style))
    
    story.append(HRFlowable(width="100%", thickness=1, color='#2c5282'))
    story.append(Spacer(1, 12))
    
    sections = resume_text.split('\n\n')
    for section in sections:
        if section.strip():
            lines = section.strip().split('\n')
            if lines[0].isupper() or lines[0].endswith(':'):
                story.append(Paragraph(lines[0].replace(':', '').strip(), heading_style))
                for line in lines[1:]:
                    if line.strip():
                        story.append(Paragraph(line.strip(), body_style))
            else:
                for line in lines:
                    if line.strip():
                        story.append(Paragraph(line.strip(), body_style))
            story.append(Spacer(1, 6))
    
    doc.build(story)
    return output_path
