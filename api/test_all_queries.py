
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from search.retriever import retrieve_relevant_chunks
from api.llm import generate_answer


queries = [
    "What is the laptop loss reporting procedure?",
    "When are deliveries made?",
    "What is the travel claim submission deadline?",
    "What is the annual employee learning budget?"
]


for query in queries:

    print("\n" + "=" * 70)
    print("QUESTION:", query)

    results = retrieve_relevant_chunks(
        query,
        top_k=3
    )

    if not results:
        print("No relevant documents found.")
        continue

    context = "\n\n".join(
        result["chunk_text"]
        for result in results
    )

    answer = generate_answer(query, context)

    print("\nANSWER:")
    print(answer)

    print("\nSOURCES:")
    for result in results:
        print("-", result["metadata"].get("file_name"))

print("\n" + "=" * 70)
print("ALL TESTS COMPLETED")
