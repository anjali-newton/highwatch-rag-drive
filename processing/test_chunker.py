
from pathlib import Path

from pdf_processor import extract_text_from_pdf
from chunker import split_text_into_chunks


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

for pdf_file in DATA_DIR.glob("*.pdf"):

    print(f"\nProcessing: {pdf_file.name}")

    text = extract_text_from_pdf(pdf_file)

    if not text:
        print("No text available.")
        continue

    chunks = split_text_into_chunks(text)

    print(f"Total characters: {len(text)}")
    print(f"Total chunks: {len(chunks)}")

    for index, chunk in enumerate(chunks[:3]):
        print(f"\n--- Chunk {index + 1} ---")
        print(chunk[:300])
