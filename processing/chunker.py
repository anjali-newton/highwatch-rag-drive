import re

def split_text_into_chunks(text, chunk_size=500, overlap=100):
    if not text or not text.strip():
        return []

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    # Normalize unnecessary whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # Split text into sentences
    sentences = re.split(r"(?<=[.!?])\s+", text)

    chunks = []
    current_chunk = []

    for sentence in sentences:
        candidate = " ".join(current_chunk + [sentence])

        if len(candidate) <= chunk_size:
            current_chunk.append(sentence)
        else:
            if current_chunk:
                chunks.append(" ".join(current_chunk))

            # Retain some previous context
            previous = []
            total_length = 0

            for old_sentence in reversed(current_chunk):
                if total_length + len(old_sentence) > overlap:
                    break
                previous.insert(0, old_sentence)
                total_length += len(old_sentence)

            current_chunk = previous + [sentence]

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks