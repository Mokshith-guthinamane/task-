from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import os

REPORTS_DIR = 'reports'

def generate_interview_report(report_data):
    """
    Generate a PDF report for an interview.
    
    Args:
        report_data (dict): Dictionary containing:
            - job_field (str): Role interviewed for
            - total_score (int): Score achieved
            - max_score (int): Maximum possible score
            - percentage (float): Performance percentage
            - history (list): List of Q&A with scores and feedback
            - created_at (datetime): Interview date/time
    
    Returns:
        str: Path to the generated PDF file
    """
    # Ensure reports directory exists
    if not os.path.exists(REPORTS_DIR):
        os.makedirs(REPORTS_DIR)
    
    # Generate unique filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"interview_report_{timestamp}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)
    
    # Create PDF document
    doc = SimpleDocTemplate(filepath, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#4f46e5'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold'
    )
    
    normal_style = styles['BodyText']
    
    # Title
    title = Paragraph("🎯 THAIYARI Interview Report", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Report metadata
    created_at = report_data.get('created_at')
    if isinstance(created_at, str):
        date_str = created_at
    else:
        date_str = created_at.strftime('%B %d, %Y at %I:%M %p')
    
    metadata_data = [
        ['Job Role:', report_data['job_field']],
        ['Interview Date:', date_str],
        ['Score:', f"{report_data['total_score']} / {report_data['max_score']}"],
        ['Performance:', f"{report_data['percentage']:.1f}%"]
    ]
    
    metadata_table = Table(metadata_data, colWidths=[2*inch, 4*inch])
    metadata_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
        ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#64748b')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#0f172a')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(metadata_table)
    elements.append(Spacer(1, 20))
    
    # Performance Summary
    perf_heading = Paragraph("📊 Performance Summary", heading_style)
    elements.append(perf_heading)
    
    percentage = report_data['percentage']
    if percentage >= 80:
        perf_text = f"<b>Excellent Performance!</b> You scored {percentage:.1f}%, demonstrating strong knowledge in {report_data['job_field']}."
        perf_color = colors.HexColor('#22c55e')
    elif percentage >= 60:
        perf_text = f"<b>Good Performance!</b> You scored {percentage:.1f}%. With some improvement, you'll be interview-ready."
        perf_color = colors.HexColor('#eab308')
    else:
        perf_text = f"You scored {percentage:.1f}%. Review the feedback below and keep practicing to improve your performance."
        perf_color = colors.HexColor('#ef4444')
    
    perf_para = Paragraph(perf_text, normal_style)
    elements.append(perf_para)
    elements.append(Spacer(1, 20))
    
    # Question by Question Breakdown
    breakdown_heading = Paragraph("📝 Question-by-Question Analysis", heading_style)
    elements.append(breakdown_heading)
    elements.append(Spacer(1, 10))
    
    history = report_data['history']
    for idx, item in enumerate(history, 1):
        # Question number and type
        if item['type'] == 'intro':
            q_text = f"<b>Introduction</b>"
        else:
            q_text = f"<b>Question {idx - 1}</b>" if 'intro' in [h['type'] for h in history[:idx]] else f"<b>Question {idx}</b>"
        
        elements.append(Paragraph(q_text, ParagraphStyle('QNum', parent=styles['Heading3'], fontSize=12, textColor=colors.HexColor('#475569'))))
        elements.append(Spacer(1, 6))
        
        # Question text (if not intro)
        if item['type'] == 'question':
            q_para = Paragraph(f"<i>{item['question']}</i>", normal_style)
            elements.append(q_para)
            elements.append(Spacer(1, 6))
        
        # User's answer
        answer_text = item.get('user_answer') or item.get('user_input', '')
        answer_para = Paragraph(f"<b>Your Answer:</b> {answer_text}", normal_style)
        elements.append(answer_para)
        elements.append(Spacer(1, 6))
        
        # Score and feedback
        score = item['score']
        feedback = item['feedback']
        
        score_color = colors.HexColor('#22c55e') if score >= 7 else colors.HexColor('#eab308') if score >= 4 else colors.HexColor('#ef4444')
        
        score_data = [[f"Score: {score}/10", feedback]]
        score_table = Table(score_data, colWidths=[1.2*inch, 4.8*inch])
        score_table.setStyle(TableStyle([
            ('FONT', (0, 0), (0, 0), 'Helvetica-Bold', 10),
            ('FONT', (1, 0), (1, 0), 'Helvetica', 9),
            ('TEXTCOLOR', (0, 0), (0, 0), score_color),
            ('TEXTCOLOR', (1, 0), (1, 0), colors.HexColor('#475569')),
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(score_table)
        
        # Model answer (if available)
        if 'model_answer' in item and item['model_answer']:
            elements.append(Spacer(1, 6))
            model_para = Paragraph(f"<b>Ideal Answer:</b> {item['model_answer']}", 
                                  ParagraphStyle('ModelAnswer', parent=normal_style, textColor=colors.HexColor('#059669')))
            elements.append(model_para)
        
        elements.append(Spacer(1, 15))
    
    # Recommendations
    recommendations_heading = Paragraph("💡 Recommendations", heading_style)
    elements.append(recommendations_heading)
    
    if percentage >= 80:
        recommendations = [
            "• Continue practicing to maintain your strong performance",
            "• Focus on communication clarity and conciseness",
            "• Prepare for behavioral questions to complement your technical skills",
            "• You're interview-ready! Good luck with your applications!"
        ]
    elif percentage >= 60:
        recommendations = [
            "• Review the questions where you scored below 7/10",
            "• Study the ideal answers provided for each question",
            "• Practice explaining concepts out loud to improve clarity",
            "• Take another mock interview to track your improvement"
        ]
    else:
        recommendations = [
            "• Study fundamental concepts for your target role",
            "• Review the model answers carefully and understand the key points",
            "• Practice answering common interview questions daily",
            "• Consider revisiting learning resources before the next attempt"
        ]
    
    for rec in recommendations:
        elements.append(Paragraph(rec, normal_style))
        elements.append(Spacer(1, 6))
    
    elements.append(Spacer(1, 20))
    
    # Footer
    footer_text = "Generated by THAIYARI - AI Interview Preparation Platform"
    footer_para = Paragraph(footer_text, ParagraphStyle('Footer', parent=normal_style, alignment=TA_CENTER, textColor=colors.HexColor('#94a3b8'), fontSize=8))
    elements.append(footer_para)
    
    # Build PDF
    doc.build(elements)
    
    return filepath
