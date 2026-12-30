
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from search.retriever import retrieve_relevant_chunks

queries = [
    "What is the employee leave policy?",
    "Summarize the employee handbook."
]

for query in queries:
    print("\n" + "=" * 80)
    print("QUERY:", query)
    print("=" * 80)

    results = retrieve_relevant_chunks(
        query,
        top_k=10,
        allowed_access_levels=["public"]
    )

    for i, item in enumerate(results, start=1):
        metadata = item.get("metadata", {})

        print(f"\nRESULT {i}")
        print("File:", metadata.get("file_name", "Unknown"))
        print("Chunk index:", metadata.get("chunk_index", "Unknown"))
        print("Similarity:", item.get("similarity_score"))
        print("Keyword score:", item.get("keyword_score"))
        print("Combined score:", item.get("combined_score"))
        print("Text:")
        print(item.get("chunk_text", "")[:1000])
        print("-" * 60)
