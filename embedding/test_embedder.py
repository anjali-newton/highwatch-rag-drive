from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from processing.document_processor import process_document
from embedding.embedder import generate_embeddings

DATA_DIR = BASE_DIR / "data"

for pdf_file in DATA_DIR.glob("*.pdf"):

    chunks = process_document(
        file_path=pdf_file,
        doc_id="test_" + pdf_file.stem,
        file_name=pdf_file.name
    )

    if not chunks:
        continue

    texts = [chunk["chunk_text"] for chunk in chunks]

    embeddings = generate_embeddings(texts)

    print(f"\nFile: {pdf_file.name}")
    print("Number of chunks:", len(texts))
    print("Embedding shape:", embeddings.shape)
    print("First embedding (first 10 values):")
    print(embeddings[0][:10])