
from google_drive import list_drive_files

# Your Google Drive test folder ID
FOLDER_ID = "139SfHgFWnHV_70RbRIN3KS4NjP1-F6M-"

try:
    files = list_drive_files(FOLDER_ID)

    print("\nGoogle Drive connection successful!")
    print("\nSupported files found in Highwatch_RAG_Test_Documents:")

    for file in files:
        print(f"- {file['name']} ({file['mimeType']})")

    print(f"\nTotal files found: {len(files)}")

except Exception as error:
    print("\nGoogle Drive connection failed!")
    print("Error:", error)
