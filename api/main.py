
import os
import hmac
from pathlib import Path

from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    HTTPException,
    Depends
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

from connectors.google_drive import list_drive_files
from connectors.download_files import download_drive_files

from processing.document_processor import process_document
from embedding.embedder import generate_embeddings

from search.vector_store import update_embeddings
from search.sync_tracker import (
    load_sync_state,
    save_sync_state,
    is_file_updated,
    update_file_state
)

from search.retriever import retrieve_relevant_chunks
from api.llm import generate_answer


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

load_dotenv(BASE_DIR / ".env", override=True)


app = FastAPI(
    title="Highwatch RAG API",
    description="Google Drive powered Retrieval Augmented Generation",
    version="1.0.0"
)


# Authentication setup
security = HTTPBearer()

PUBLIC_USER_TOKEN = os.getenv("PUBLIC_USER_TOKEN")
ADMIN_USER_TOKEN = os.getenv("ADMIN_USER_TOKEN")


class SyncRequest(BaseModel):
    folder_id: str


class AskRequest(BaseModel):
    question: str


# Verify user identity using server-configured tokens
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    if not PUBLIC_USER_TOKEN or not ADMIN_USER_TOKEN:
        raise HTTPException(
            status_code=503,
            detail="Authentication is not configured."
        )

    if hmac.compare_digest(token, ADMIN_USER_TOKEN):
        return {
            "role": "admin"
        }

    if hmac.compare_digest(token, PUBLIC_USER_TOKEN):
        return {
            "role": "public"
        }

    raise HTTPException(
        status_code=401,
        detail="Invalid authentication token."
    )


# Admin-only permission check
def require_admin(
    current_user: dict = Depends(get_current_user)
):

    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required."
        )

    return current_user


@app.get("/")
def home():
    return {
        "message": "Highwatch RAG API is running!"
    }


@app.post("/sync-drive")
def sync_drive(
    request: SyncRequest,
    current_user: dict = Depends(require_admin)
):

    try:
        # 1. Find files in Google Drive
        files = list_drive_files(request.folder_id)

        # 2. Load previous sync information
        state = load_sync_state()

        # 3. Identify deleted files
        current_file_ids = {
            file["id"] for file in files
        }

        deleted_file_ids = [
            file_id
            for file_id in state
            if file_id not in current_file_ids
        ]

        # 4. Remove deleted files
        if deleted_file_ids:
            update_embeddings(
                [],
                [],
                deleted_file_ids
            )

            for file_id in deleted_file_ids:
                del state[file_id]

            save_sync_state(state)

            print("Deleted files removed:", deleted_file_ids)

        # 5. Identify new or modified files
        new_or_updated_files = [
            file for file in files
            if is_file_updated(file, state)
        ]

        unchanged_files = (
            len(files) - len(new_or_updated_files)
        )

        if not new_or_updated_files:
            return {
                "message": "Google Drive is already up to date!",
                "files_found": len(files),
                "files_downloaded": 0,
                "files_processed": 0,
                "chunks_processed": 0,
                "unchanged_files": unchanged_files,
                "deleted_files": len(deleted_file_ids)
            }

        # 6. Download files
        downloaded_files = download_drive_files(
            new_or_updated_files
        )

        all_chunks = []
        successful_file_ids = []
        attempted_file_ids = []

        # 7. Process documents
        for downloaded in downloaded_files:

            path = Path(downloaded["path"])
            original_file = downloaded["file"]

            chunks = process_document(
                file_path=path,
                doc_id=original_file["id"],
                file_name=original_file["name"]
            )

            attempted_file_ids.append(original_file["id"])

            if chunks:
                all_chunks.extend(chunks)
                successful_file_ids.append(original_file["id"])

        # 8. Generate embeddings
        if all_chunks:

            texts = [
                chunk["chunk_text"]
                for chunk in all_chunks
            ]

            embeddings = generate_embeddings(texts)

        else:
            embeddings = []

        # 9. Update vector store
        if attempted_file_ids:

            update_embeddings(
                all_chunks,
                embeddings,
                attempted_file_ids
            )

        # 10. Update sync tracker
        for file in new_or_updated_files:

            if file["id"] in attempted_file_ids:

                update_file_state(file, state)

                state[file["id"]]["processing_status"] = (
                    "processed"
                    if file["id"] in successful_file_ids
                    else "skipped_no_text"
                )

        save_sync_state(state)

        # 11. Return sync information
        return {
            "message": "Google Drive sync completed!",
            "files_found": len(files),
            "files_downloaded": len(downloaded_files),
            "files_processed": len(successful_file_ids),
            "chunks_processed": len(all_chunks),
            "unchanged_files": unchanged_files,
            "deleted_files": len(deleted_file_ids)
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.post("/ask")
def ask_question(
    request: AskRequest,
    current_user: dict = Depends(get_current_user)
):

    try:
        # Determine permissions from verified identity
        if current_user["role"] == "admin":

            allowed_access_levels = [
                "public",
                "restricted"
            ]

        else:

            allowed_access_levels = [
                "public"
            ]

        # Retrieve only permitted documents
        results = retrieve_relevant_chunks(
            request.question,
            top_k=3,
            allowed_access_levels=allowed_access_levels
        )

        if not results:
            return {
                "question": request.question,
                "answer": "No relevant information found.",
                "sources": []
            }

        # Build context
        context = "\n\n".join(
            result["chunk_text"]
            for result in results
        )

        # Generate answer
        answer = generate_answer(
            request.question,
            context
        )

        # Return sources
        sources = [
            {
                "file_name": result["metadata"]["file_name"],
                "doc_id": result["metadata"]["doc_id"],
                "chunk_index": result["metadata"]["chunk_index"]
            }
            for result in results
        ]

        return {
            "question": request.question,
            "answer": answer,
            "sources": sources
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
