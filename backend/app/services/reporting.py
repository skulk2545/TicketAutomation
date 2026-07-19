from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import csv
import io
from app.domain.models.models import Ticket
from sqlalchemy.orm import Session

class ReportingService:
    @staticmethod
    def generate_pdf_report(db: Session) -> io.BytesIO:
        """
        Creates a beautifully styled report of current active tickets.
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        story = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            name="ReportTitle",
            parent=styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1A365D"),
            spaceAfter=15
        )
        
        story.append(Paragraph("IT Operations Ticket Status Report", title_style))
        story.append(Spacer(1, 10))
        
        # Pull data
        tickets = db.query(Ticket).all()
        
        data = [["ID", "Title", "Category", "Priority", "Status", "Created"]]
        for t in tickets:
            data.append([
                str(t.id),
                t.title[:30] + "..." if len(t.title) > 30 else t.title,
                t.category or "N/A",
                t.priority,
                t.status,
                t.created_at.strftime("%Y-%m-%d")
            ])
            
        t = Table(data, colWidths=[30, 180, 80, 70, 80, 80])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1A365D")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 8),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#F7FAFC")),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
            ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,1), (-1,-1), 9),
        ]))
        
        story.append(t)
        doc.build(story)
        buffer.seek(0)
        return buffer

    @staticmethod
    def generate_csv_report(db: Session) -> str:
        """
        Creates a CSV representation of all tickets.
        """
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Title", "Description", "Category", "Priority", "Status", "Created At"])
        
        tickets = db.query(Ticket).all()
        for t in tickets:
            writer.writerow([
                t.id,
                t.title,
                t.description,
                t.category or "N/A",
                t.priority,
                t.status,
                t.created_at.strftime("%Y-%m-%d %H:%M:%S")
            ])
            
        return output.getvalue()
