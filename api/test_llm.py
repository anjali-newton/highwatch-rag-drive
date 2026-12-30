
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from search.retriever import retrieve_relevant_chunks
from api.llm import generate_answer


query = "What is the refund period?"

results = retrieve_relevant_chunks(query, top_k=3)

print("\n========== RETRIEVED DOCUMENTS ==========")

if not results:
    print("No documents retrieved.")
    sys.exit(0)

for i, result in enumerate(results, start=1):
    metadata = result.get("metadata", {})

    print(f"\nDocument {i}")
    print("File:", metadata.get("file_name"))
    print("Chunk:", metadata.get("chunk_index"))
    print("Content:")
    print(result["chunk_text"])
    print("-" * 60)


context = "\n\n".join(
    result["chunk_text"] for result in results
)

answer = generate_answer(query, context)

print("\n========== GENERATED ANSWER ==========")
print(answer)

print("\n========== SOURCES ==========")

for result in results:
    print("-", result["metadata"]["file_name"])
