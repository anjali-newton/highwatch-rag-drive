
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from search.retriever import retrieve_relevant_chunks

queries = [
    "What is sound?",
    "How is sound produced?",
    "What is loudness?",
    "What is pitch?",
    "How does sound travel through a medium?"
]

for query in queries:
    print("\n" + "=" * 60)
    print("QUESTION:", query)
    print("=" * 60)

    results = retrieve_relevant_chunks(query, top_k=3)

    for rank, result in enumerate(results, start=1):
        print(f"\nResult {rank}")
        print("File:", result["metadata"]["file_name"])
        print("Chunk:", result["metadata"]["chunk_index"])
        print("Score:", round(result["combined_score"], 6))
        print("Text:", result["chunk_text"][:350])
