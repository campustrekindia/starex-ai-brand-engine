import logging
import os
import time
from typing import Any, Dict, Optional

import requests

logger = logging.getLogger("starex.meta")
logger.setLevel(logging.INFO)

class MetaService:
    """Publishes content to Meta channels using Graph API."""

    GRAPH_BASE = "https://graph.facebook.com/v17.0"
    MAX_RETRIES = 3
    BACKOFF_SECONDS = 2

    def __init__(self):
        self.access_token = os.getenv("META_PAGE_ACCESS_TOKEN")
        self.ig_user_id = os.getenv("META_IG_USER_ID")
        self.page_id = os.getenv("META_PAGE_ID")
        if not self.access_token:
            logger.warning("META_PAGE_ACCESS_TOKEN not configured; Meta publishing will be disabled.")

    def _request_with_retries(self, method: str, url: str, params: dict = None, data: dict = None, timeout: int = 30) -> dict:
        params = params or {}
        data = data or {}
        params["access_token"] = self.access_token
        last_exception: Optional[Exception] = None

        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                response = requests.request(method, url, params=params, data=data, timeout=timeout)
                response.raise_for_status()
                payload = response.json()
                if "error" in payload:
                    raise RuntimeError(payload["error"])
                return payload
            except Exception as exc:
                last_exception = exc
                logger.warning("Meta API request failed (attempt %s/%s) %s %s: %s", attempt, self.MAX_RETRIES, method, url, exc)
                if attempt < self.MAX_RETRIES:
                    time.sleep(self.BACKOFF_SECONDS * attempt)
        logger.error("Meta API requests failed after %s attempts: %s %s", self.MAX_RETRIES, method, url)
        raise RuntimeError("Meta Graph API error") from last_exception

    def upload_image(self, image_url: str, caption: str) -> dict:
        if not self.ig_user_id:
            return {"status": "skipped", "reason": "META_IG_USER_ID not configured"}
        logger.info("Creating Instagram media container for image %s", image_url)
        container = self.create_media_container(image_url, caption)
        if container.get("status") != "created":
            return container
        return self.publish_media(container["creation_id"])

    def create_media_container(self, image_url: str, caption: str) -> dict:
        if not self.access_token or not self.ig_user_id:
            return {"status": "error", "reason": "Instagram configuration missing"}
        endpoint = f"{self.GRAPH_BASE}/{self.ig_user_id}/media"
        logger.info("Creating Instagram media container at %s", endpoint)
        payload = {"image_url": image_url, "caption": caption}
        response = self._request_with_retries("POST", endpoint, data=payload)
        creation_id = response.get("id")
        if not creation_id:
            logger.error("Instagram media container creation returned no id: %s", response)
            return {"status": "error", "response": response}
        logger.info("Instagram media container created: %s", creation_id)
        return {"status": "created", "creation_id": creation_id, "response": response}

    def publish_media(self, creation_id: str) -> dict:
        if not self.access_token or not self.ig_user_id:
            return {"status": "error", "reason": "Instagram configuration missing"}
        endpoint = f"{self.GRAPH_BASE}/{self.ig_user_id}/media_publish"
        logger.info("Publishing Instagram media container %s", creation_id)
        response = self._request_with_retries("POST", endpoint, data={"creation_id": creation_id})
        publish_id = response.get("id")
        if not publish_id:
            logger.error("Instagram media publish returned no id: %s", response)
            return {"status": "error", "response": response}
        logger.info("Instagram post published: %s", publish_id)
        return {"status": "published", "publish_id": publish_id, "response": response}

    def publish_instagram_post(self, image_url: str, caption: str) -> dict:
        logger.info("Publishing Instagram post for business account %s", self.ig_user_id)
        if not self.ig_user_id:
            return {"status": "skipped", "reason": "META_IG_USER_ID not configured"}
        if not self.access_token:
            return {"status": "error", "reason": "META_PAGE_ACCESS_TOKEN not configured"}
        return self.upload_image(image_url, caption)

    def publish_facebook_post(self, image_url: str, caption: str) -> dict:
        if not self.page_id:
            return {"status": "skipped", "reason": "META_PAGE_ID not configured"}
        if not self.access_token:
            return {"status": "error", "reason": "META_PAGE_ACCESS_TOKEN not configured"}

        if image_url:
            endpoint = f"{self.GRAPH_BASE}/{self.page_id}/photos"
            payload = {"url": image_url, "caption": caption}
        else:
            endpoint = f"{self.GRAPH_BASE}/{self.page_id}/feed"
            payload = {"message": caption}

        logger.info("Publishing Facebook page post to page %s", self.page_id)
        response = self._request_with_retries("POST", endpoint, data=payload)
        publish_id = response.get("id")
        if not publish_id:
            logger.error("Facebook publish returned no id: %s", response)
            return {"status": "error", "response": response}
        logger.info("Facebook post published: %s", publish_id)
        return {"status": "published", "publish_id": publish_id, "response": response}

    def publish_post(self, image_url: str, caption: str) -> dict:
        result: Dict[str, Any] = {}
        result["instagram"] = self.publish_instagram_post(image_url, caption)
        result["facebook"] = self.publish_facebook_post(image_url, caption)
        return result
