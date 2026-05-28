import os
from supabase import create_client

class SupabaseService:
    """Persists generated post metadata to Supabase."""

    def __init__(self):
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_KEY")
        self.client = create_client(self.url, self.key)

    def save_post(self, content: dict, image_url: str, topic: str, emotion: str):
        payload = {
            "topic": topic,
            "emotion": emotion,
            "hookline": content.get("hookline"),
            "subheadline": content.get("subheadline"),
            "body": content.get("body"),
            "cta": content.get("cta"),
            "seo_keywords": content.get("seo_keywords"),
            "hashtags": content.get("hashtags"),
            "image_prompt": content.get("image_prompt", ""),
            "image_url": image_url,
            "approval_status": "pending",
        }
        self.client.table("generated_posts").insert(payload).execute()
        return payload
