
from pathlib import Path

from .pdf_processor import extract_text_from_pdf
from .chunker import split_text_into_chunks


def get_access_level(file_name):
    """
    Assign access level based on the actual filename.
    Supports Google Drive ID-prefixed filenames.
    """

    actual_name = Path(file_name).name

    restricted_files = {
        "Leadership_Compensation.txt"
    }

    for restricted_file in restricted_files:
        if actual_name.endswith(restricted_file):
            return "restricted"

    return "public"


def extract_text_from_file(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        print(f"File does not exist: {file_path}")
        return ""

    if file_path.suffix.lower() == ".pdf":
        return extract_text_from_pdf(file_path)

    elif file_path.suffix.lower() == ".txt":

        encodings = [
            "utf-8",
            "utf-8-sig",
            "latin-1"
        ]

        for encoding in encodings:
            try:
                return file_path.read_text(
                    encoding=encoding
                ).strip()

            except UnicodeDecodeError:
                continue

            except OSError as error:
                print(
                    f"Could not read {file_path.name}: {error}"
                )
                return ""

        print(f"Unable to decode {file_path.name}")
        return ""

    else:
        print(f"Unsupported file type: {file_path.name}")
        return ""


def process_document(file_path, doc_id, file_name):

    file_path = Path(file_path)

    text = extract_text_from_file(file_path)

    if not text:
        print(f"No text extracted from {file_name}")
        return []

    chunks = split_text_into_chunks(text)

    if not chunks:
        print(f"No chunks generated for {file_name}")
        return []

    access_level = get_access_level(file_name)

    processed_chunks = []

    for index, chunk in enumerate(chunks):

        processed_chunks.append({
            "chunk_text": chunk,
            "metadata": {
                "doc_id": doc_id,
                "file_name": file_name,
                "source": "gdrive",
                "chunk_index": index,
                "access_level": access_level
            }
        })

    print(
        f"Processed {file_name}: "
        f"{len(chunks)} chunks, access={access_level}"
    )

    return processed_chunks
