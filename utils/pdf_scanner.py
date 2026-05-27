from PyPDF2 import PdfReader


def extract_pdf_text(pdf_path):

    text = ""

    reader = PdfReader(pdf_path)

    for page in reader.pages:

        extracted = page.extract_text()

        if extracted:
            text += extracted

    return text