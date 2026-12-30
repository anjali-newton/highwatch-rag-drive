
import pymupdf
from pathlib import Path


def extract_text_from_pdf(pdf_path):
    """
    Extract text from all pages of a PDF.
    Detect scanned PDFs when no selectable text is available.
    """

    pdf_path = Path(pdf_path)

    try:
        with pymupdf.open(pdf_path) as document:

            if document.is_encrypted:
                print(f"Encrypted PDF: {pdf_path.name}")
                return ""

            extracted_text = []

            for page_number, page in enumerate(document, start=1):

                page_text = page.get_text("text").strip()

                if page_text:
                    extracted_text.append(
                        f"\n--- Page {page_number} ---\n{page_text}"
                    )

            text = "\n".join(extracted_text).strip()

            if not text:
                print(
                    f"No selectable text found in {pdf_path.name}. "
                    "This may be a scanned PDF; OCR is not enabled."
                )

            return text

    except Exception as error:
        print(f"Could not process {pdf_path.name}: {error}")
        return ""
