
import io
from pathlib import Path

from googleapiclient.http import MediaIoBaseDownload
from .google_drive import authenticate_google_drive

BASE_DIR = Path(__file__).resolve().parent.parent
DOWNLOAD_DIR = BASE_DIR / "data"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def download_drive_files(files):
    service = authenticate_google_drive()
    downloaded_files = []

    for file in files:
        file_id = file["id"]
        file_name = Path(file["name"]).name
        mime_type = file["mimeType"]

        try:
            if mime_type == "application/vnd.google-apps.document":
                request = service.files().export_media(
                    fileId=file_id,
                    mimeType="application/pdf"
                )
                output_name = f"{file_id}_{file_name}.pdf"
            else:
                request = service.files().get_media(
                    fileId=file_id
                )
                output_name = f"{file_id}_{file_name}"

            output_path = DOWNLOAD_DIR / output_name

            file_buffer = io.BytesIO()
            downloader = MediaIoBaseDownload(
                file_buffer, request
            )

            done = False
            while not done:
                status, done = downloader.next_chunk()

            output_path.write_bytes(file_buffer.getvalue())

            downloaded_files.append({
                "path": str(output_path),
                "file": file
            })

            print(f"Downloaded: {file_name}")
            print(f"Drive File ID: {file_id}")
            print(f"Saved Path: {output_path}")

        except Exception as error:
            print(f"Failed to download {file_name}: {error}")



    return downloaded_files
