
from pathlib import Path

from document_processor import process_document


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

for pdf_file in DATA_DIR.glob("*.pdf"):

    print(f"\nProcessing: {pdf_file.name}")

    chunks = process_document(
        file_path=pdf_file,
        doc_id="test_" + pdf_file.stem,
        file_name=pdf_file.name
    )

    print(f"Total chunks: {len(chunks)}")

    if chunks:
        print("\nFirst chunk:")
        print(chunks[0])

