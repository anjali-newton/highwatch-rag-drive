from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from processing.document_processor import process_document
from embedding.embedder import generate_embeddings
from search.vector_store import save_embeddings

DATA_DIR = BASE_DIR / "data"

all_chunks = []

for pdf_file in DATA_DIR.glob("*.pdf"):

    print(f"\nProcessing: {pdf_file.name}")

    chunks = process_document(
        file_path=pdf_file,
        doc_id="test_" + pdf_file.stem,
        file_name=pdf_file.name
    )

    all_chunks.extend(chunks)

if all_chunks:

    texts = [chunk["chunk_text"] for chunk in all_chunks]

    print("\nGenerating embeddings...")

    embeddings = generate_embeddings(texts)

    print("\nSaving embeddings to FAISS...")

    save_embeddings(all_chunks, embeddings)

else:
    print("No valid document chunks found.")