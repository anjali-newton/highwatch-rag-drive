
from google_drive import list_drive_files
from download_files import download_drive_files


FOLDER_ID = "139SfHgFWnHV_70RbRIN3KS4NjP1-F6M-"


try:
    print("\nFetching Google Drive files...")

    files = list_drive_files(FOLDER_ID)

    print(f"\nFound {len(files)} supported files.")

    print("\nStarting downloads...")

    downloaded = download_drive_files(files)

    print("\nDownload process completed!")
    print(f"Successfully downloaded: {len(downloaded)} files")

except Exception as error:
    print("\nDownload process failed!")
    print("Error:", error)
