from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def generate_pdf_report(
    result,
    risk_score,
    threat_level,
    message,
    reasons,
    output_path
):

    pdf = canvas.Canvas(output_path, pagesize=letter)

    width, height = letter

    y = height - 50

    pdf.setFont("Helvetica-Bold", 18)

    pdf.drawString(
        50,
        y,
        "Cybersecurity Scam Detection Report"
    )

    y -= 50

    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        50,
        y,
        f"Result: {result}"
    )

    y -= 25

    pdf.drawString(
        50,
        y,
        f"Risk Score: {risk_score}%"
    )

    y -= 25

    pdf.drawString(
        50,
        y,
        f"Threat Level: {threat_level}"
    )

    y -= 40

    pdf.drawString(
        50,
        y,
        "Detected Reasons:"
    )

    y -= 25

    for reason in reasons:

        pdf.drawString(
            70,
            y,
            f"- {reason}"
        )

        y -= 20

    y -= 20

    pdf.drawString(
        50,
        y,
        "Scanned Message:"
    )

    y -= 25

    lines = message.split('\n')

    for line in lines:

        pdf.drawString(
            70,
            y,
            line[:90]
        )

        y -= 20

    pdf.save()