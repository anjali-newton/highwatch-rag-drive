# Highwatch RAG Drive
Video link - https://drive.google.com/file/d/1xM8cPtx4Ejsjz6VBaxk7E8qSyMjNz_gI/view?usp=sharing

## About the Project

Highwatch RAG Drive is a document-based question-answering system built using Retrieval-Augmented Generation (RAG). It connects to Google Drive, processes documents, and allows users to ask questions about their contents through a REST API.

The main idea behind this project is simple: instead of asking a language model to answer everything from its existing knowledge, the application first searches through the available documents and retrieves information relevant to the user's question. The retrieved information is then passed to a language model, which generates an answer based on that context.

This makes it possible to get answers from specific documents while also showing which files were used to generate the response.

The project also includes authentication and role-based access control. Public users can access general documents, while administrators can access both public and restricted documents.

## What the Project Does

The application follows a document-to-answer workflow:

1. Connects to a Google Drive folder and retrieves its documents.
2. Downloads supported files and extracts their text.
3. Splits the extracted text into smaller, manageable chunks.
4. Converts the chunks into vector embeddings.
5. Stores the embeddings and associated metadata in FAISS.
6. Searches for relevant information using both semantic and keyword-based retrieval.
7. Combines the search results to improve retrieval quality.
8. Passes the retrieved context to a locally running language model.
9. Returns the generated answer along with its source documents.

The system also tracks synchronized files so that unchanged documents do not need to be downloaded and processed again.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Building the REST API |
| Google Drive API | Connecting to and synchronizing documents |
| PyMuPDF | Extracting text from PDF files |
| Sentence Transformers | Generating text embeddings |
| FAISS | Storing and searching vector embeddings |
| BM25 | Keyword-based document retrieval |
| Reciprocal Rank Fusion | Combining semantic and keyword search results |
| Ollama | Running the language model locally |
| Llama 3.2 (3B) | Generating answers from retrieved context |
| Pydantic | Validating API request data |

## Project Architecture

The project is divided into separate modules so that document processing, embedding generation, retrieval, and answer generation can be maintained independently.

### 1. Google Drive Integration

The application uses the Google Drive API to access documents stored in a specified folder.

The `connectors/` module handles the Drive connection and file downloading. It also supports synchronization by checking file information and identifying documents that need to be updated.

### 2. Document Processing

Documents are processed before they can be searched.

The processing module supports PDF and TXT files. PDF text is extracted using PyMuPDF, while TXT files are read using supported character encodings.

The extracted text is divided into smaller chunks. Each chunk is stored with metadata such as its document ID, filename, chunk index, source, and access level.

### 3. Embedding Generation

The application uses Sentence Transformers to convert text chunks into numerical vector representations.

These embeddings help the application identify documents that are semantically related to a question, even when the question does not use exactly the same words as the source document.

### 4. Vector Storage

FAISS is used to store and search the generated embeddings.

The vector store maintains the relationship between each embedding and its corresponding document metadata. It also supports deduplication and updating document chunks when files change.

### 5. Hybrid Search

The retrieval system combines two search approaches:

- **Semantic search:** Uses FAISS to find chunks with similar vector representations.
- **Keyword search:** Uses BM25 to identify chunks containing relevant terms.

The results are combined using Reciprocal Rank Fusion (RRF). This helps balance meaning-based matching with exact keyword matching.

The retriever also applies access-level filtering before returning results.

### 6. Answer Generation

After relevant chunks are retrieved, they are combined into a context and passed to the local LLM through Ollama.

The model uses the retrieved context to formulate an answer. The API returns the answer together with source metadata, allowing users to identify the documents used.

## Authentication and Access Control

The application uses Bearer token authentication.

Two user roles are supported:

**Public User**
- Can access the question-answering endpoint.
- Can retrieve information from public documents.
- Cannot retrieve restricted document content.
- Cannot synchronize Google Drive documents.

**Admin User**
- Can access public and restricted documents.
- Can use the question-answering endpoint.
- Can synchronize Google Drive documents.

Authentication tokens are configured through environment variables:

- `PUBLIC_USER_TOKEN`
- `ADMIN_USER_TOKEN`

The application checks the supplied token and identifies the user's role before processing protected requests.

Access filtering is applied during retrieval, so restricted chunks are not returned to public users.

## Project Structure

```text
highwatch-rag-drive/
│
├── api/
│   ├── main.py
│   ├── llm.py
│   ├── test_all_queries.py
│   └── test_llm.py
│
├── connectors/
│   ├── __init__.py
│   ├── document_processor.py
│   ├── download_files.py
│   ├── google_drive.py
│   ├── test_download.py
│   └── test_drive.py
│
├── embedding/
│   ├── embedder.py
│   ├── test_embedder.py
│   └── test_vector_store.py
│
├── processing/
│   ├── chunker.py
│   ├── document_processor.py
│   ├── pdf_processor.py
│   ├── test_chunker.py
│   ├── test_document_processor.py
│   └── test_pdf.py
│
├── search/
│   ├── __init__.py
│   ├── retriever.py
│   ├── sync_tracker.py
│   ├── vector_store.py
│   └── test_retriever.py
│
├── scripts/
│   ├── debug_retrieval.py
│   └── rebuild_vector_store.py
│
├── data/
│   ├── Downloaded documents
│   ├── sync_state.json
│   ├── Vector store
│   └── Vector store backups
│
├── requirements.txt
├── README.md
├── .env
├── credentials.json
└── token.json
```

The `data/` directory contains downloaded documents, synchronization information, and generated vector-store files. These are application data and are not required to be committed to source control.

## Installation and Setup

### Prerequisites

Before running the application, make sure the following are available:

- Python 3
- pip
- Ollama
- A Google Cloud project with the Google Drive API enabled
- Google OAuth credentials for accessing Google Drive

### 1. Navigate to the project

```bash
cd highwatch-rag-drive
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Google Drive access

Set up Google Drive API access in Google Cloud and place the OAuth credentials file in the project root using the filename expected by the connector.

The application uses OAuth authentication to access the configured Drive folder. The generated authentication token is stored locally.

Keep both OAuth files private.

### 5. Configure environment variables

Create a `.env` file in the project root.

Add the required authentication variables:

```env
PUBLIC_USER_TOKEN=your_public_token
ADMIN_USER_TOKEN=your_admin_token
```

Use your own securely generated token values. Do not commit this file or share its contents.

### 6. Set up Ollama

Install Ollama and download the model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running and that the model is available locally before testing answer generation.

### 7. Start the application

Run the following command from the project root:

```bash
uvicorn api.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## API Endpoints

The application exposes the following main endpoints:

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/` | Check application health | Public |
| POST | `/sync-drive` | Synchronize documents from Google Drive | Admin |
| POST | `/ask` | Ask questions about available documents | Authenticated users |

### 1. Health Check

```http
GET /
```

Used to check whether the API is running.

### 2. Synchronize Google Drive

```http
POST /sync-drive
```

Example request:

```json
{
  "folder_id": "YOUR_GOOGLE_DRIVE_FOLDER_ID"
}
```

This endpoint downloads and processes documents from the specified folder.

Only authenticated administrators can access this endpoint.

### 3. Ask a Question

```http
POST /ask
```

Example request:

```json
{
  "question": "What is the annual employee learning budget?"
}
```

The request requires a valid Bearer token in the Authorization header.

Example response:

```json
{
  "question": "What is the annual employee learning budget?",
  "answer": "The annual employee learning budget is INR 25,000.",
  "sources": [
    {
      "file_name": "Employee_Handbook.pdf",
      "doc_id": "DOCUMENT_ID",
      "chunk_index": 53
    }
  ]
}
```

The actual answer and source information depend on the documents available in Google Drive.

## Testing and Validation

The project includes separate test scripts for different components, including document processing, PDF extraction, chunking, embedding generation, vector storage, retrieval, and answer generation.

During development, the following functionality was tested:

- Google Drive document synchronization.
- Incremental synchronization of unchanged and updated files.
- PDF and TXT text extraction.
- Handling of different text encodings.
- Chunk generation and embedding creation.
- FAISS and metadata consistency.
- Duplicate chunk removal.
- Semantic and BM25-based retrieval.
- Combining retrieval results using RRF.
- Answer generation using the local LLM.
- Source information in generated answers.
- Public and admin authentication.
- Restricted document access control.

Some example questions used during testing included:

- What is the annual employee learning budget?
- What is the laptop loss reporting procedure?
- When are deliveries made?
- What is the travel claim submission deadline?
- What is the leadership compensation?

The tests confirmed that the application could retrieve relevant documents, generate answers, and enforce the configured public/admin access restrictions.

## Current Limitations

There are a few areas that can be improved further:

1. **Scanned PDFs:** OCR is not enabled, so scanned PDFs without selectable text cannot currently be processed.
2. **Encrypted PDFs:** Password-protected or encrypted PDFs are skipped.
3. **Corrupted files:** Files that cannot be opened or read are skipped.
4. **Document permissions:** Restricted document classification currently uses configured filename-based rules. A more flexible permission system would be useful for larger deployments.
5. **Local LLM:** Answer generation currently depends on a locally running Ollama model.
6. **Document formats:** The current processing pipeline focuses on PDF and TXT files.

## Future Improvements

Possible improvements include:

- Adding OCR support for scanned documents.
- Supporting additional file formats.
- Introducing configurable document-level permissions.
- Improving retrieval evaluation using a larger test dataset.
- Adding more detailed logging and monitoring.
- Improving deployment and production security.
- Adding a user-facing interface for asking questions.

## Conclusion

Building Highwatch RAG Drive helped bring together document processing, vector search, keyword retrieval, and language-model-based answer generation into one application.

One of the important parts of the project was making retrieval more reliable by combining semantic search with keyword search. The addition of public and admin roles also made it possible to control which documents different users can access.

The project provides a working foundation for searching and asking questions about documents stored in Google Drive, with answers supported by retrieved source information.

---

**Note:** This README describes the current implementation. Some improvements listed above are future enhancements rather than existing features.
