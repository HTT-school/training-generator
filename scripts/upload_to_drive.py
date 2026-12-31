import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from pathlib import Path

# Load credentials from environment variable
SERVICE_ACCOUNT_FILE = 'service_account.json'
CREDENTIALS_JSON = os.environ.get('GDRIVE_SERVICE_ACCOUNT_KEY')
FOLDER_ID = os.environ.get('GDRIVE_FOLDER_ID')

def setup_credentials():
    if not CREDENTIALS_JSON:
        print("GDRIVE_SERVICE_ACCOUNT_KEY not set. Skipping upload.")
        return None
    
    with open(SERVICE_ACCOUNT_FILE, 'w') as f:
        f.write(CREDENTIALS_JSON)
    
    return service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=['https://www.googleapis.com/auth/drive.file']
    )

def upload_files(creds):
    if not creds or not FOLDER_ID:
        return

    service = build('drive', 'v3', credentials=creds)
    audio_dir = Path("public/audio")
    
    for audio_file in audio_dir.glob("*.mp3"):
        print(f"Uploading {audio_file.name} to Drive...")
        
        file_metadata = {
            'name': audio_file.name,
            'parents': [FOLDER_ID]
        }
        media = MediaFileUpload(str(audio_file), mimetype='audio/mpeg')
        
        # Check if file exists to update instead of duplicate
        results = service.files().list(
            q=f"name='{audio_file.name}' and '{FOLDER_ID}' in parents and trashed=false",
            spaces='drive',
            fields='files(id, name)',
            supportsAllDrives=True,
            includeItemsFromAllDrives=True
        ).execute()
        items = results.get('files', [])

        if items:
            # Update existing
            file_id = items[0]['id']
            service.files().update(
                fileId=file_id, 
                media_body=media,
                supportsAllDrives=True
            ).execute()
        else:
            # Create new
            service.files().create(
                body=file_metadata, 
                media_body=media, 
                fields='id',
                supportsAllDrives=True
            ).execute()
        
        # SECURE: Delete from local after upload
        audio_file.unlink()

    # Also upload manifest.json
    manifest_path = Path("public/audio/manifest.json")
    if manifest_path.exists():
        media = MediaFileUpload(str(manifest_path), mimetype='application/json')
        service.files().create(
            body={'name': 'manifest.json', 'parents': [FOLDER_ID]}, 
            media_body=media,
            supportsAllDrives=True
        ).execute()
        manifest_path.unlink()

if __name__ == "__main__":
    creds = setup_credentials()
    if creds:
        upload_files(creds)
        if os.path.exists(SERVICE_ACCOUNT_FILE):
            os.remove(SERVICE_ACCOUNT_FILE)
