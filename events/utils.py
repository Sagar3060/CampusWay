
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
import os


def generate_event_pdf(event):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    styles = getSampleStyleSheet()
    elements = []

    # =========================
    # HEADER
    # =========================
    try:
        logo = Image("media/logo.png", width=70, height=70)
    except:
        logo = ""

    header_text = Paragraph(
        "<b><font size=14 color='blue'>AMRUTVAHINI COLLEGE OF ENGINEERING, SANGAMNER</font></b><br/>"
        "<font size=10>Approved by AICTE, Affiliated to Savitribai Phule Pune University</font><br/>"
        "<i><font size=10>Accredited by NAAC with 'A' Grade</font></i>",
        styles['Normal']
    )

    header_table = Table([[logo, header_text]], colWidths=[80, 420])
    header_table.setStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE')])

    elements.append(header_table)
    elements.append(Spacer(1, 10))

    # LINE
    line = Table([[""]], colWidths=[500], rowHeights=[2])
    line.setStyle([('BACKGROUND', (0, 0), (-1, -1), colors.blue)])
    elements.append(line)
    elements.append(Spacer(1, 15))

    # =========================
    # EVENT DETAILS
    # =========================
    event_data = [
        ["Event Name", event.title],
        ["Date", event.date.strftime("%d %B %Y, %I:%M %p")],
        ["Category", str(event.category)],
        ["Venue", event.venue],
        ["Organized By", event.organized_by or event.created_by.username],
    ]

    table = Table(event_data, colWidths=[150, 350])
    table.setStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 8),
    ])

    elements.append(Paragraph("<b>Event Details</b>", styles['Heading2']))
    elements.append(table)
    elements.append(Spacer(1, 10))

    # DIVIDER
    elements.append(line)
    elements.append(Spacer(1, 10))

    
# =========================
    # MAIN EVENT IMAGE
    # =========================
    if event.image and os.path.exists(event.image.path):
        elements.append(Paragraph("<b>Event Photos</b>", styles['Heading2']))
        elements.append(Spacer(1, 5))
        elements.append(Image(event.image.path, width=250, height=180))
        elements.append(Spacer(1, 10))

    # =========================
    # IMAGE GRID (FIXED)
    # =========================
    
    images = event.gallery_images.all()[:6]
    img_data = []
    row = []

    for i, img in enumerate(images):
        if img.image and os.path.exists(img.image.path):
            try:
                row.append(Image(img.image.path, width=110, height=90))
            except:
                row.append("Error")
        else:
            row.append("No Image")

        if (i + 1) % 3 == 0:
            img_data.append(row)
            row = []

    # remaining images
    if row:
        while len(row) < 3:
            row.append("")
        img_data.append(row)

    if img_data:
        img_table = Table(img_data)
        img_table.setStyle([
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ])
        elements.append(img_table)

    elements.append(Spacer(1, 10))
    elements.append(line)
    elements.append(Spacer(1, 10))


    # =========================
    # EVENT DESCRIPTION (FIXED)
    # =========================
    

    # Clean unwanted symbols
    clean_description = (event.description or "-") \
        .replace("■", "") \
        .replace("•", "") \
        .replace("\u25A0", "") \
        .replace("\u2022", "")

    desc_table = Table([
        ["Description", Paragraph(clean_description, styles['Normal'])]
    ], colWidths=[150, 350])

    desc_table.setStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # 🔥 important
    ])

    elements.append(Paragraph("<b>Event Description</b>", styles['Heading2']))
    elements.append(desc_table)
    elements.append(Spacer(1, 10))

     # DIVIDER
    elements.append(line)
    elements.append(Spacer(1, 10))

    # =========================
    # OBJECTIVE & IMPACT TABLE
    # =========================
    obj_imp_table = Table([
        ["Objective", event.objective or "-"],
        ["Impact Analysis", event.impact_analysis or "-"]
    ], colWidths=[150, 350])

    obj_imp_table.setStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 8),
    ])

    elements.append(Paragraph("<b>Objective & Impact</b>", styles['Heading2']))
    elements.append(obj_imp_table)
    elements.append(Spacer(1, 10))

    elements.append(line)
    elements.append(Spacer(1, 10))

    


    # =========================
    # FEEDBACK TABLE
    # =========================
    elements.append(Paragraph("<b>Student Feedback</b>", styles['Heading2']))

    feedbacks = event.comments.all()[:5]

    feedback_data = [["Student Name", "Feedback"]]

    for fb in feedbacks:
        feedback_data.append([fb.user.username, fb.content])

    fb_table = Table(feedback_data, colWidths=[150, 350])
    fb_table.setStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 8),
    ])

    elements.append(fb_table)
    elements.append(Spacer(1, 10))
    elements.append(line)
    elements.append(Spacer(1, 10))

    # =========================
    # ATTENDANCE (NO SPLIT)
    # =========================
    registered = event.registrations.count()
    total = event.total_students or event.max_participants
    rate = (registered / total) * 100 if total > 0 else 0

    attendance_data = [
        ["Registered", registered],
        ["Total Students", total],
        ["Attendance %", f"{rate:.2f}%"]
    ]

    att_table = Table(attendance_data, colWidths=[200, 200])
    att_table.setStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 8),
    ])

    elements.append(Paragraph("<b>Attendance Report</b>", styles['Heading2']))
    elements.append(KeepTogether(att_table))  # 🔥 prevents split
    elements.append(Spacer(1, 20))

    # =========================
    # SIGNATURE
    # =========================
    coordinator = event.organized_by or event.created_by.username
    hod = "Dr. B. L. Gunjal"

    sign_table = Table([
        [coordinator, hod],
        ["Coordinator Name", "HOD OF DEPT"],
        ["", ""],
        ["__________________", "__________________"],
        
    ], colWidths=[250, 250])

    sign_table.setStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('PADDING', (0, 0), (-1, -1), 10),
    ])

    elements.append(sign_table)
    elements.append(Spacer(1, 20))

    # =========================
    # FOOTER
    # =========================
    elements.append(line)
    elements.append(Spacer(1, 8))

    footer_text = """
    <font size=8>
    Amrutvahini College of Engineering, Sangamner | Amrutnagar, Sangamner - 422608<br/>
     02425-225401 |  info@avcoe.org |  www.avcoe.org
    </font>
    """

    elements.append(Paragraph(footer_text, styles['Normal']))
    elements.append(Spacer(1, 10))

    doc.build(elements)
    buffer.seek(0)

    return buffer