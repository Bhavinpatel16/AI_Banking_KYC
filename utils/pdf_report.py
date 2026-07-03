"""
utils/pdf_report.py
Generates a professional PDF verification report using ReportLab.
"""

import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)


def generate_report(customer: dict, document: dict, verification: dict, logo_path: str = None) -> str:
    """
    Builds a PDF verification report and returns the file path.

    customer: dict with keys name, customer_id, dob, gender, mobile, email, address
    document: dict with keys document_type, document_number
    verification: dict with keys match_score, verification_status, verification_date, verified_by
    """
    filename = f"KYC_Report_{customer['customer_id']}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                             topMargin=20 * mm, bottomMargin=20 * mm)
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Title"], fontSize=18, textColor=colors.HexColor("#1a3c6e")
    )
    heading_style = ParagraphStyle(
        "HeadingStyle", parent=styles["Heading2"], fontSize=13, textColor=colors.HexColor("#1a3c6e"),
        spaceBefore=10, spaceAfter=6
    )

    # Header / Logo
    if logo_path and os.path.exists(logo_path):
        elements.append(Image(logo_path, width=40 * mm, height=20 * mm))
    elements.append(Paragraph("SecureBank KYC Verification Report", title_style))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]
    ))
    elements.append(Spacer(1, 12))

    # Customer Details
    elements.append(Paragraph("Customer Details", heading_style))
    customer_data = [
        ["Customer ID", customer.get("customer_id", "")],
        ["Full Name", customer.get("name", "")],
        ["Date of Birth", customer.get("dob", "")],
        ["Gender", customer.get("gender", "")],
        ["Mobile Number", customer.get("mobile", "")],
        ["Email Address", customer.get("email", "")],
        ["Address", customer.get("address", "")],
    ]
    elements.append(_make_table(customer_data))
    elements.append(Spacer(1, 10))

    # Document Details
    elements.append(Paragraph("Document Details", heading_style))
    document_data = [
        ["Document Type", document.get("document_type", "") if document else "N/A"],
        ["Document Number", document.get("document_number", "") if document else "N/A"],
    ]
    elements.append(_make_table(document_data))
    elements.append(Spacer(1, 10))

    # Verification Result
    elements.append(Paragraph("Face Verification Result", heading_style))
    status = verification.get("verification_status", "PENDING") if verification else "PENDING"
    status_color = colors.HexColor("#1a8f3c") if status == "VERIFIED" else colors.HexColor("#c0392b")

    verification_data = [
        ["Similarity Score", f"{verification.get('match_score', 0)}%" if verification else "N/A"],
        ["Verification Status", status],
        ["Verification Date", verification.get("verification_date", "") if verification else "N/A"],
        ["Authorized Officer", verification.get("verified_by", "") if verification else "N/A"],
    ]
    table = _make_table(verification_data)
    table.setStyle(TableStyle([
        ("TEXTCOLOR", (1, 1), (1, 1), status_color),
        ("FONTNAME", (1, 1), (1, 1), "Helvetica-Bold"),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 20))

    elements.append(Paragraph(
        "This is a system-generated report from a portfolio demo KYC application. "
        "It does not represent a real bank or connect to any government verification service.",
        ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8, textColor=colors.grey)
    ))

    doc.build(elements)
    return filepath


def _make_table(data):
    table = Table(data, colWidths=[150, 300])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef2fa")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1a3c6e")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table
