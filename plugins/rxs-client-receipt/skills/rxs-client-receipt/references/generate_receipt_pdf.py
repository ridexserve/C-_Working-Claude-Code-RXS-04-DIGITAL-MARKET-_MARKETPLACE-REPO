import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def build_receipt(out_path, data):
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Normal'], fontSize=24, leading=29, fontName='Helvetica-Bold', spaceAfter=2)
    tagline_style = ParagraphStyle('Tagline', parent=styles['Normal'], fontSize=11, leading=16, textColor=colors.HexColor('#444444'), spaceAfter=10)
    meta_style = ParagraphStyle('Meta', parent=styles['Normal'], fontSize=11, spaceAfter=4, leading=16)
    h2_style = ParagraphStyle('H2', parent=styles['Normal'], fontSize=14, leading=17, fontName='Helvetica-Bold', spaceBefore=10, spaceAfter=4)
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=11, leading=16)
    footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=10.5, textColor=colors.HexColor('#444444'), spaceBefore=8)

    doc = SimpleDocTemplate(out_path, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch, leftMargin=0.9*inch, rightMargin=0.9*inch)
    story = []
    story.append(Paragraph("rideXserve", title_style))
    story.append(Paragraph("Your Personal Driver<br/>Phone: 714-922-0143 &nbsp;|&nbsp; Email: info@ridexserve.org", tagline_style))
    story.append(HRFlowable(width="100%", color=colors.HexColor('#cccccc')))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"<b>Receipt #:</b> {data['receipt_number']}", meta_style))
    story.append(Paragraph(f"<b>Date Issued:</b> {data['date_issued']}", meta_style))

    story.append(Paragraph("Passenger Details", h2_style))
    story.append(Paragraph(f"Passenger Name: {data['passenger_name']}<br/>Passenger Phone: {data['passenger_phone']}<br/>Email: {data['passenger_email']}", body_style))

    story.append(Paragraph("Ride Details", h2_style))
    story.append(Paragraph(
        f"Date of Service: {data['service_date']}<br/>"
        f"Pickup Location: {data['pickup']}<br/>"
        f"Drop-off Location: {data['dropoff']}<br/>"
        f"Start Time: {data['start_time']} &nbsp;&nbsp;&nbsp; End Time: {data['end_time']}",
        body_style))

    story.append(Paragraph("Fare Breakdown", h2_style))
    table_data = [
        ["Base Fare", f"${data['base_fare']:.2f}"],
        ["Additional Charges", f"${data['additional_charges']:.2f}"],
        ["Tolls/Parking", f"${data['tolls_parking']:.2f}"],
        ["Tip", f"${data['tip']:.2f}"],
        ["Total Amount Paid", f"${data['total']:.2f}"],
    ]
    t = Table(table_data, colWidths=[4*inch, 1.6*inch])
    t.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('LINEBELOW', (0, 0), (-1, 3), 0.5, colors.HexColor('#eeeeee')),
        ('FONTNAME', (0, 4), (-1, 4), 'Helvetica-Bold'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t)

    story.append(Paragraph(f"Payment Method: {data['payment_method']}", ParagraphStyle('PM', parent=body_style, spaceBefore=12)))
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", color=colors.HexColor('#cccccc')))
    story.append(Paragraph("Thank you for choosing rideXserve. We appreciate your business.", footer_style))

    doc.build(story)

if __name__ == "__main__":
    # Example usage: python generate_receipt_pdf.py out.pdf
    data = {
        "receipt_number": "RXS-2026-000",
        "date_issued": "Month DD, YYYY",
        "passenger_name": "Name",
        "passenger_phone": "",
        "passenger_email": "",
        "service_date": "Month DD, YYYY",
        "pickup": "",
        "dropoff": "",
        "start_time": "",
        "end_time": "",
        "base_fare": 0.00,
        "additional_charges": 0.00,
        "tolls_parking": 0.00,
        "tip": 0.00,
        "total": 0.00,
        "payment_method": "",
    }
    build_receipt(sys.argv[1], data)
    print("done")
