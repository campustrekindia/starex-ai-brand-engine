import os
from google.oauth2 import service_account
from googleapiclient.discovery import build

class SheetsService:
    """Logs generated posts to Google Sheets."""

    def __init__(self):
        self.spreadsheet_id = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID")
        credentials = service_account.Credentials.from_service_account_file("./service-account.json", scopes=["https://www.googleapis.com/auth/spreadsheets"])
        self.service = build("sheets", "v4", credentials=credentials)

    def log_post(self, content: dict, image_url: str) -> dict:
        values = [[
            content.get("hookline"),
            content.get("subheadline"),
            content.get("body"),
            content.get("cta"),
            content.get("seo_keywords"),
            content.get("hashtags"),
            image_url,
        ]]
        body = {"values": values}
        range_name = "Sheet1!A:G"
        result = self.service.spreadsheets().values().append(
            spreadsheetId=self.spreadsheet_id,
            range=range_name,
            valueInputOption="RAW",
            body=body
        ).execute()
        return result
