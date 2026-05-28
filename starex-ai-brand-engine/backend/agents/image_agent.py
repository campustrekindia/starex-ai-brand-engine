import os
import base64
import requests

class OpenAIImageAgent:
    """Calls OpenAI Images API to generate a cinematic student image."""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.endpoint = "https://api.openai.com/v1/images/generations"

    def generate_image(self, prompt: str) -> bytes:
        payload = {
            "prompt": prompt,
            "n": 1,
            "size": "1080x1350",
            "response_format": "b64_json",
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        response = requests.post(self.endpoint, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        data = response.json()
        image_data = data["data"][0]["b64_json"]
        return base64.b64decode(image_data)
