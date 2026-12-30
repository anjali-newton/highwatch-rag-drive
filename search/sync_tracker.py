
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

TRACKER_FILE = BASE_DIR / "data" / "sync_state.json"

# Increment this whenever document metadata structure changes.
METADATA_VERSION = 2


def load_sync_state():
    if not TRACKER_FILE.exists():
        return {}

    try:
        with open(TRACKER_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return {}


def save_sync_state(state):
    TRACKER_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(TRACKER_FILE, "w", encoding="utf-8") as file:
        json.dump(state, file, indent=4)


def is_file_updated(file, state):
    file_id = file["id"]
    modified_time = file.get("modifiedTime")

    # New document
    if file_id not in state:
        return True

    old_file = state[file_id]

    # Reprocess if metadata structure has changed
    if old_file.get("metadata_version") != METADATA_VERSION:
        return True

    # Reprocess if document was modified
    old_modified_time = old_file.get("modifiedTime")

    return modified_time != old_modified_time


def update_file_state(file, state):
    state[file["id"]] = {
        "name": file["name"],
        "modifiedTime": file.get("modifiedTime"),
        "mimeType": file["mimeType"],
        "metadata_version": METADATA_VERSION
    }

    return state
