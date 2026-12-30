
import faiss
import numpy as np
import re

from rank_bm25 import BM25Okapi
from embedding.embedder import generate_embeddings
from search.vector_store import load_vector_store


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


def get_definition_boost(query, chunk_text):
    match = re.search(
        r"\bwhat\s+is\s+(.+?)\??$",
        query.strip().lower()
    )

    if not match:
        return 0.0

    subject = re.escape(match.group(1).strip())
    text = chunk_text.lower()

    patterns = [
        rf"\b{subject}\s+is\s+(?:a|an|the)\b",
        rf"\b{subject}\s+(?:means|refers to)\b",
        rf"\b{subject}\s+can be defined as\b",
    ]

    for pattern in patterns:
        if re.search(pattern, text):
            return 0.05

    return 0.0


def retrieve_relevant_chunks(
    query,
    top_k=3,
    allowed_access_levels=None
):
    index, metadata = load_vector_store()

    if not metadata or index.ntotal == 0:
        return []

    query_embedding = np.asarray(
        generate_embeddings([query]),
        dtype="float32"
    )

    faiss.normalize_L2(query_embedding)

    semantic_scores, semantic_indices = index.search(
        query_embedding,
        index.ntotal
    )

    semantic_rank = {}
    semantic_score_by_position = {}

    for rank, position in enumerate(
        semantic_indices[0],
        start=1
    ):
        if position != -1:
            position = int(position)

            semantic_rank[position] = rank
            semantic_score_by_position[position] = float(
                semantic_scores[0][rank - 1]
            )

    documents = [
        tokenize(item["chunk_text"])
        for item in metadata
    ]

    bm25 = BM25Okapi(documents)
    keyword_scores = bm25.get_scores(tokenize(query))

    keyword_order = np.argsort(
        keyword_scores
    )[::-1]

    keyword_rank = {
        int(position): rank
        for rank, position in enumerate(
            keyword_order,
            start=1
        )
        if keyword_scores[position] > 0
    }

    k = 60
    results = []
    seen_chunks = set()

    for position, item in enumerate(metadata):

        item_metadata = item.get("metadata", {})

        access_level = item_metadata.get(
            "access_level",
            "restricted"
        )

        # Enforce access permissions
        if (
            allowed_access_levels is not None
            and access_level not in allowed_access_levels
        ):
            continue

        chunk_text = item["chunk_text"]

        # Remove exact duplicate chunks
        normalized_text = " ".join(
            chunk_text.lower().split()
        )

        if normalized_text in seen_chunks:
            continue

        seen_chunks.add(normalized_text)

        sem_rank = semantic_rank.get(
            position,
            len(metadata) + 1
        )

        key_rank = keyword_rank.get(
            position,
            len(metadata) + 1
        )

        # Weighted reciprocal rank fusion
        rrf_score = (
            2 / (k + sem_rank) +
            1 / (k + key_rank)
        )

        definition_boost = get_definition_boost(
            query,
            chunk_text
        )

        result = item.copy()

        result["similarity_score"] = (
            semantic_score_by_position.get(position, 0.0)
        )

        result["keyword_score"] = float(
            keyword_scores[position]
        )

        result["definition_boost"] = definition_boost

        result["combined_score"] = float(
            rrf_score + definition_boost
        )

        results.append(result)

    # Sort by combined relevance
    results.sort(
        key=lambda item: item["combined_score"],
        reverse=True
    )

    # Filter chunks that are much less semantically relevant
    if results:
        best_similarity = results[0]["similarity_score"]

        results = [
            item for item in results
            if item["similarity_score"] >= best_similarity - 0.025
        ]

    return results[:top_k]
