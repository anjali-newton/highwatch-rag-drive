
import sys
from pathlib import Path

# Add project root to Python import path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from connectors.google_drive import list_drive_files
from connectors.download_files import download_drive_files

from processing.document_processor import process_document
from embedding.embedder import generate_embeddings
from search.vector_store import save_embeddings


FOLDER_ID = "139SfHgFWnHV_70RbRIN3KS4NjP1-F6M-"


def rebuild_vector_store():

    print("\nStarting full vector store rebuild...\n")

    # 1. Get all current Drive files
    files = list_drive_files(FOLDER_ID)

    print("Files found:", len(files))

    if not files:
        print("No files found. Existing vector store was not changed.")
        return

    # 2. Download files
    downloaded_files = download_drive_files(files)

    print("Files downloaded:", len(downloaded_files))

    all_chunks = []
    successful_files = 0

    # 3. Extract text and create chunks
    for downloaded in downloaded_files:

        path = Path(downloaded["path"])
        original_file = downloaded["file"]

        print("\nProcessing:", original_file["name"])

        chunks = process_document(
            file_path=path,
            doc_id=original_file["id"],
            file_name=original_file["name"]
        )

        if chunks:
            all_chunks.extend(chunks)
            successful_files += 1

    # 4. Generate embeddings
    if not all_chunks:
        print(
            "\nNo chunks generated. "
            "Existing vector store was not changed."
        )
        return

    texts = [
        chunk["chunk_text"]
        for chunk in all_chunks
    ]

    embeddings = generate_embeddings(texts)

    # 5. Save rebuilt vector store
    save_embeddings(
        all_chunks,
        embeddings
    )

    print("\nRebuild completed!")
    print("Files found:", len(files))
    print("Files downloaded:", len(downloaded_files))
    print("Files processed:", successful_files)
    print("Total chunks:", len(all_chunks))


if __name__ == "__main__":
    rebuild_vector_store()
