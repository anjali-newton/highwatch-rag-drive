
import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

# Read-only access to Google Drive
SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


def authenticate_google_drive():
    """Authenticate the application with Google Drive."""

    credentials = None

    # Reuse an existing login token if available
    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    # Refresh expired credentials or start OAuth login
    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                raise FileNotFoundError("credentials.json was not found.")

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )
            credentials = flow.run_local_server(port=0)

        # Save token for future use
        TOKEN_FILE.write_text(credentials.to_json())

    return build("drive", "v3", credentials=credentials)



def list_drive_files(folder_id):
    service = authenticate_google_drive()

    files = []
    page_token = None

    supported_types = {
        "application/pdf",
        "application/vnd.google-apps.document",
        "text/plain",
    }

    while True:
        results = service.files().list(
            q=f"'{folder_id}' in parents and trashed = false",
            pageSize=100,
            pageToken=page_token,
            fields=(
                "nextPageToken,"
                "files(id,name,mimeType,modifiedTime,md5Checksum)"
            )
        ).execute()

        for file in results.get("files", []):
            if file.get("mimeType") in supported_types:
                files.append(file)

        page_token = results.get("nextPageToken")

        if not page_token:
            break

    return files
