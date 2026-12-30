
from pathlib import Path
from pdf_processor import extract_text_from_pdf


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


for pdf_file in DATA_DIR.glob("*.pdf"):

    print("\n" + "=" * 60)
    print(f"FILE: {pdf_file.name}")
    print("=" * 60)

    text = extract_text_from_pdf(pdf_file)

    if text:
        print("\nExtracted text:")
        print(text[:1500])

        print(f"\nTotal characters extracted: {len(text)}")
    else:
        print("\nNo readable text found or PDF could not be processed.")
