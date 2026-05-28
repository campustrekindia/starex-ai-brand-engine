import logging
import os
import re
import requests

logger = logging.getLogger("starex.telegram")
logger.setLevel(logging.INFO)

class TelegramService:
    """Handles Telegram notifications, commands, and approval button callbacks."""

    CALLBACK_ACTIONS = {"approve", "regen_caption", "regen_image", "skip"}

    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = int(os.getenv("TELEGRAM_CHAT_ID")) if os.getenv("TELEGRAM_CHAT_ID") else None
        self.base_url = f"https://api.telegram.org/bot{self.token}"

    @staticmethod
    def _escape_markdown(text: str) -> str:
        if text is None:
            return ""
        return re.sub(r"([_\*\[\]()~`>#+\-=|{}.!])", r"\\\1", str(text))

    @staticmethod
    def build_inline_keyboard(post_id: int) -> dict:
        return {
            "inline_keyboard": [
                [
                    {"text": "Approve", "callback_data": f"approve:{post_id}"},
                    {"text": "Regenerate Caption", "callback_data": f"regen_caption:{post_id}"},
                ],
                [
                    {"text": "Regenerate Image", "callback_data": f"regen_image:{post_id}"},
                    {"text": "Skip", "callback_data": f"skip:{post_id}"},
                ],
            ]
        }

    def format_preview_caption(self, post: dict) -> str:
        return (
            f"*{self._escape_markdown(post['hookline'])}*\n"
            f"_{self._escape_markdown(post['subheadline'])}_\n\n"
            f"{self._escape_markdown(post['body'])}\n\n"
            f"*CTA:* {self._escape_markdown(post['cta'])}\n"
            f"*SEO:* {self._escape_markdown(post['seo_keywords'])}\n"
            f"*Hashtags:* {self._escape_markdown(post['hashtags'])}"
        )

    def format_caption_preview(self, post: dict) -> str:
        return (
            f"*Preview caption for post {post.get('id')}*\n\n"
            f"*Hookline:* {self._escape_markdown(post['hookline'])}\n"
            f"*Subheadline:* {self._escape_markdown(post['subheadline'])}\n"
            f"*Body:* {self._escape_markdown(post['body'])}\n"
            f"*CTA:* {self._escape_markdown(post['cta'])}\n"
            f"*SEO Keywords:* {self._escape_markdown(post['seo_keywords'])}\n"
            f"*Hashtags:* {self._escape_markdown(post['hashtags'])}"
        )

    def send_post_preview(self, post: dict) -> dict:
        chat_id = self.chat_id
        if not chat_id:
            raise RuntimeError("TELEGRAM_CHAT_ID must be configured to send previews")

        keyboard = self.build_inline_keyboard(post["id"])
        caption = self.format_preview_caption(post)
        logger.info("Sending Telegram preview for post %s", post.get("id"))

        if post.get("image_url"):
            try:
                self._send_photo(chat_id, post["image_url"], caption, keyboard)
            except requests.RequestException as exc:
                logger.exception("Failed to send photo preview, falling back to text preview: %s", exc)
                self.send_message(chat_id, caption, reply_markup=keyboard)
        else:
            self.send_message(chat_id, caption, reply_markup=keyboard)

        self.send_caption_preview(post, chat_id)
        return {"status": "preview_sent", "post_id": post.get("id")}

    def send_caption_preview(self, post: dict, chat_id: int = None) -> dict:
        chat_id = chat_id or self.chat_id
        if not chat_id:
            raise RuntimeError("TELEGRAM_CHAT_ID must be configured to send caption previews")
        formatted_text = self.format_caption_preview(post)
        self.send_message(chat_id, formatted_text)
        return {"status": "caption_preview_sent", "post_id": post.get("id")}

    def _send_photo(self, chat_id: int, photo_url: str, caption: str, reply_markup: dict):
        payload = {
            "chat_id": chat_id,
            "photo": photo_url,
            "caption": caption,
            "parse_mode": "MarkdownV2",
            "reply_markup": reply_markup,
        }
        response = requests.post(f"{self.base_url}/sendPhoto", json=payload, timeout=20)
        response.raise_for_status()
        return response.json()

    def send_message(self, chat_id: int, text: str, reply_markup: dict = None) -> dict:
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "MarkdownV2",
        }
        if reply_markup:
            payload["reply_markup"] = reply_markup
        response = requests.post(f"{self.base_url}/sendMessage", json=payload, timeout=20)
        response.raise_for_status()
        return response.json()

    def handle_update(self, update: dict) -> dict:
        if "callback_query" in update:
            return self.handle_callback(update)
        if "message" in update:
            return self.handle_message(update["message"])
        return {"status": "ignored"}

    def handle_message(self, message: dict) -> dict:
        text = message.get("text", "").strip().lower()
        chat_id = message.get("chat", {}).get("id")
        if not chat_id:
            return {"status": "invalid_message"}
        if text.startswith("/start"):
            self.send_message(chat_id, "Welcome to Starex AI Brand Engine. Use /generate to create a new post.")
            return {"status": "start"}
        if text.startswith("/pause"):
            from backend.scheduler.jobs import pause_scheduler
            paused = pause_scheduler()
            message = "Automation paused. Daily generation is now disabled until resumed." if paused else "Unable to pause automation; scheduler job not found."
            self.send_message(chat_id, message)
            return {"status": "pause", "paused": paused}
        if text.startswith("/resume"):
            from backend.scheduler.jobs import resume_scheduler
            resumed = resume_scheduler()
            message = "Automation resumed. Daily generation is now active." if resumed else "Unable to resume automation."
            self.send_message(chat_id, message)
            return {"status": "resume", "resumed": resumed}
        if text.startswith("/generate"):
            from backend.graph.content_flow import ContentFlow
            flow = ContentFlow()
            post = flow.run_generation()
            if post:
                self.send_post_preview(post)
                return {"status": "generate", "post_id": post.get("id")}
            self.send_message(chat_id, "Failed to generate a new post. Please try again later.")
            return {"status": "generate_failed"}
        if text.startswith("/regenerate"):
            parts = text.split()
            if len(parts) >= 2 and parts[1].isdigit():
                post_id = int(parts[1])
                mode = parts[2] if len(parts) >= 3 else "caption"
                if mode == "image":
                    self.send_message(chat_id, f"Regenerating image for post {post_id}.")
                    return {"status": "regen_image", "post_id": post_id}
                self.send_message(chat_id, f"Regenerating caption for post {post_id}.")
                return {"status": "regen_caption", "post_id": post_id}
            self.send_message(chat_id, "Usage: /regenerate <post_id> [caption|image]. Example: /regenerate 42 image")
            return {"status": "regenerate_prompt"}
        if text.startswith("/analytics"):
            self.send_message(chat_id, "Analytics will be available once publishing is complete.")
            return {"status": "analytics"}
        self.send_message(chat_id, "Command not recognized. Use /start, /pause, /resume, /regenerate, or /analytics.")
        return {"status": "unknown_command"}

    def parse_callback_data(self, data: str):
        if not data or ":" not in data:
            return None, None
        action, payload = data.split(":", 1)
        post_id = int(payload) if payload and payload.isdigit() else None
        if action not in self.CALLBACK_ACTIONS:
            return None, None
        return action, post_id

    def handle_callback(self, update: dict) -> dict:
        callback = update.get("callback_query")
        if not callback:
            return {"status": "no_callback"}

        data = callback.get("data", "")
        action, post_id = self.parse_callback_data(data)
        chat_id = callback.get("message", {}).get("chat", {}).get("id") or self.chat_id

        if not action or post_id is None:
            self._answer_callback(callback, "Invalid approval action or missing post identifier.")
            return {"status": "invalid_callback", "chat_id": chat_id}

        self._answer_callback(callback, f"Processing {action.replace('_', ' ')} for post {post_id}.")
        return {"status": action, "post_id": post_id, "chat_id": chat_id}

    def _answer_callback(self, callback: dict, message: str):
        callback_id = callback.get("id")
        if callback_id:
            try:
                requests.post(
                    f"{self.base_url}/answerCallbackQuery",
                    json={"callback_query_id": callback_id, "text": message, "show_alert": False},
                    timeout=10,
                ).raise_for_status()
            except requests.RequestException as exc:
                logger.exception("Failed to answer callback query: %s", exc)
