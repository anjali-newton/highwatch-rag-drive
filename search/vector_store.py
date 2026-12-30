
import faiss
import numpy as np
import pickle
import re

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_DIR = BASE_DIR / "data" / "vector_store"

INDEX_DIR.mkdir(parents=True, exist_ok=True)

INDEX_PATH = INDEX_DIR / "faiss.index"
METADATA_PATH = INDEX_DIR / "metadata.pkl"


def normalize_chunk(text):
    """
    Normalize text for duplicate detection.
    """

    return re.sub(
        r"\s+",
        " ",
        text.lower()
    ).strip()


def deduplicate_chunks(chunks, embeddings):
    """
    Remove duplicate chunks while keeping embeddings
    and metadata aligned.

    Identical content with different access levels
    is retained separately for security.
    """

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    seen = set()
    unique_chunks = []
    unique_embeddings = []

    for chunk, embedding in zip(chunks, embeddings):

        metadata = chunk.get("metadata", {})

        access_level = metadata.get(
            "access_level",
            "restricted"
        )

        normalized_text = normalize_chunk(
            chunk["chunk_text"]
        )

        key = (normalized_text, access_level)

        if key in seen:
            continue

        seen.add(key)

        unique_chunks.append(chunk)
        unique_embeddings.append(embedding)

    if unique_embeddings:
        unique_embeddings = np.asarray(
            unique_embeddings,
            dtype="float32"
        )
    else:
        unique_embeddings = np.empty(
            (0, embeddings.shape[1]),
            dtype="float32"
        )

    return unique_chunks, unique_embeddings


def save_embeddings(chunks, embeddings):

    if not chunks:
        print("No chunks to save.")
        return

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    chunks, embeddings = deduplicate_chunks(
        chunks,
        embeddings
    )

    if not chunks:
        print("No unique chunks to save.")
        return

    faiss.normalize_L2(embeddings)

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_PATH))

    with open(METADATA_PATH, "wb") as file:
        pickle.dump(chunks, file)

    print("Embeddings successfully saved!")
    print("Total unique vectors stored:", index.ntotal)


def load_vector_store():

    if not INDEX_PATH.exists() or not METADATA_PATH.exists():
        raise FileNotFoundError("Vector store not found.")

    index = faiss.read_index(str(INDEX_PATH))

    with open(METADATA_PATH, "rb") as file:
        metadata = pickle.load(file)

    if index.ntotal != len(metadata):
        raise ValueError(
            "FAISS index and metadata counts do not match."
        )

    return index, metadata


def update_embeddings(chunks, embeddings, updated_doc_ids):
    """
    Replace chunks belonging to updated documents
    while preserving all other documents.

    Duplicate chunks are removed after combining
    old and new data.
    """

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of new chunks and embeddings must match."
        )

    old_chunks = []
    old_embeddings = None

    if INDEX_PATH.exists() and METADATA_PATH.exists():

        old_index = faiss.read_index(str(INDEX_PATH))

        with open(METADATA_PATH, "rb") as file:
            old_metadata = pickle.load(file)

        if old_index.ntotal != len(old_metadata):
            raise ValueError(
                "Existing FAISS index and metadata counts do not match."
            )

        if old_index.ntotal > 0:
            existing_embeddings = old_index.reconstruct_n(
                0,
                old_index.ntotal
            )
        else:
            existing_embeddings = np.empty(
                (0, old_index.d),
                dtype="float32"
            )

        keep_positions = [
            i
            for i, item in enumerate(old_metadata)
            if item.get("metadata", {}).get("doc_id")
            not in updated_doc_ids
        ]

        old_chunks = [
            old_metadata[i]
            for i in keep_positions
        ]

        old_embeddings = existing_embeddings[
            keep_positions
        ]

    if old_embeddings is not None and old_embeddings.size:

        if embeddings.size and (
            old_embeddings.shape[1] != embeddings.shape[1]
        ):
            raise ValueError(
                "Old and new embedding dimensions do not match."
            )

        embedding_dimension = old_embeddings.shape[1]

    elif embeddings.size:
        embedding_dimension = embeddings.shape[1]

    else:
        embedding_dimension = None

    if embedding_dimension is None:

        if INDEX_PATH.exists():
            INDEX_PATH.unlink()

        if METADATA_PATH.exists():
            METADATA_PATH.unlink()

        print("Vector store is empty.")
        return

    if old_embeddings is None:
        old_embeddings = np.empty(
            (0, embedding_dimension),
            dtype="float32"
        )

    if embeddings.size:
        all_embeddings = np.vstack([
            old_embeddings,
            embeddings
        ])
    else:
        all_embeddings = old_embeddings

    all_chunks = old_chunks + chunks

    if not all_chunks:

        if INDEX_PATH.exists():
            INDEX_PATH.unlink()

        if METADATA_PATH.exists():
            METADATA_PATH.unlink()

        print("Vector store is empty.")
        return

    all_chunks, all_embeddings = deduplicate_chunks(
        all_chunks,
        all_embeddings
    )

    faiss.normalize_L2(all_embeddings)

    index = faiss.IndexFlatIP(
        all_embeddings.shape[1]
    )

    index.add(all_embeddings)

    faiss.write_index(index, str(INDEX_PATH))

    with open(METADATA_PATH, "wb") as file:
        pickle.dump(all_chunks, file)

    print("Vector store updated successfully!")
    print("Total unique vectors stored:", index.ntotal)
