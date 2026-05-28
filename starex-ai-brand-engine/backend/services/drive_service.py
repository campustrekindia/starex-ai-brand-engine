import os
import tempfile
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

class DriveService:
    """Uploads generated images to Google Drive."""

    def __init__(self):
        self.folder_id = os.getenv("GOOGLE_DRIVE_FOLDER_ID")
        credentials = service_account.Credentials.from_service_account_file("./service-account.json", scopes=["https://www.googleapis.com/auth/drive.file"])
        self.service = build("drive", "v3", credentials=credentials)

    def upload_image(self, image_bytes: bytes) -> str:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp.write(image_bytes)
            tmp.flush()
            file_metadata = {
                "name": "starex_brand_image.png",
                "parents": [self.folder_id],
            }
            media_body = MediaFileUpload(tmp.name, mimetype="image/png")
            file = self.service.files().create(body=file_metadata, media_body=media_body, fields="id,webContentLink").execute()
            return f"https://drive.google.com/uc?id={file['id']}"
