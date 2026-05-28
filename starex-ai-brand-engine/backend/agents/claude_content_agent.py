import json
import logging
import os
import random
import time
from pathlib import Path
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

load_dotenv()

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

PROMPT_FILE = Path(__file__).resolve().parent.parent / "prompts" / "content_prompt.txt"

class ClaudePostSchema(BaseModel):
    hookline: str = Field(..., min_length=10, max_length=140)
    subheadline: str = Field(..., min_length=10, max_length=180)
    body: str = Field(..., min_length=80, max_length=1200)
    cta: str = Field(..., min_length=10, max_length=120)
    seo_keywords: str = Field(...)
    hashtags: str = Field(...)

class ClaudeContentAgent:
    """Builds premium cinematic content using Anthropic Claude."""

    DEFAULT_TIMEOUT = 30
    MAX_RETRIES = 3
    BACKOFF_SECONDS = 2
    NARRATIVE_STYLES = [
        "visionary story",
        "transformational arc",
        "confident manifesto",
        "belonging journey",
        "innovation breakthrough",
        "leadership milestone",
        "independence awakening",
    ]
    HOOK_STRUCTURES = [
        "future promise",
        "cinematic contrast",
        "bold question",
        "confident manifesto",
        "personal identity reveal",
    ]
    CTA_VARIANTS = [
        "bold invitation",
        "aspirational challenge",
        "exclusive membership promise",
        "future-self affirmation",
        "confident next step",
    ]
    PROHIBITED_PHRASES = [
        "world-class education",
        "cutting-edge curriculum",
        "career-ready skills",
        "industry-leading",
        "next-generation",
        "future of education",
        "empowering students",
        "transformative journey",
    ]

    def __init__(self):
        self.api_key = os.getenv("CLAUDE_API_KEY")
        self.api_url = os.getenv("CLAUDE_API_URL", "https://api.anthropic.com/v1/claude-instant-1")
        if not self.api_key:
            raise EnvironmentError("CLAUDE_API_KEY is required in environment variables")
        self.prompt_template = self._load_prompt_template()

    def _load_prompt_template(self) -> str:
        if not PROMPT_FILE.exists():
            raise FileNotFoundError(f"Claude prompt file not found: {PROMPT_FILE}")
        return PROMPT_FILE.read_text(encoding="utf-8").strip()

    def generate_post(self, topic: str, emotion: str = "aspirational") -> Dict[str, Any]:
        """Generate one premium post payload for the given topic."""
        style = random.choice(self.NARRATIVE_STYLES)
        hook_structure = random.choice(self.HOOK_STRUCTURES)
        cta_style = random.choice(self.CTA_VARIANTS)

        payload = self._build_payload(topic, emotion, style, hook_structure, cta_style)
        response = self._call_claude(payload)
        raw_text = self._extract_text(response)
        parsed = self._parse_output(raw_text)
        self._validate_output(parsed)

        logger.info(
            "Generated Claude post emotion=%s narrative_style=%s hook_structure=%s cta_style=%s",
            emotion,
            style,
            hook_structure,
            cta_style,
        )

        parsed["_meta"] = {
            "emotion": emotion,
            "narrative_style": style,
            "hook_structure": hook_structure,
            "cta_style": cta_style,
        }
        return parsed

    create_content = generate_post

    def _build_payload(
        self,
        topic: str,
        emotion: str,
        narrative_style: str,
        hook_structure: str,
        cta_style: str,
    ) -> Dict[str, Any]:
        prompt = self.prompt_template.format(
            topic=topic,
            emotion=emotion,
            narrative_style=narrative_style,
            hook_structure=hook_structure,
            cta_style=cta_style,
        )
        return {
            "model": "claude-instant-1",
            "prompt": prompt,
            "max_tokens_to_sample": 800,
            "temperature": 0.6,
            "top_p": 0.85,
            "stop_sequences": ["\n\n"],
        }

    def _validate_output(self, parsed: Dict[str, Any]):
        if not parsed:
            raise ValueError("Claude returned an empty or invalid post payload")
        body_lower = parsed.get("body", "").lower()
        hook_lower = parsed.get("hookline", "").lower()
        cta_lower = parsed.get("cta", "").lower()

        for phrase in self.PROHIBITED_PHRASES:
            if phrase in body_lower or phrase in hook_lower or phrase in cta_lower:
                logger.error("Detected prohibited phrase in generated content: %s", phrase)
                raise ValueError(f"Generated content contains prohibited phrase: {phrase}")

        if len(parsed.get("hookline", "").split()) < 8:
            raise ValueError("Hookline is too short; it must be bold and cinematic")

        if any(parsed[key].strip().lower() == parsed["hookline"].strip().lower() for key in ["subheadline", "body", "cta"]):
            raise ValueError("Generated content is too repetitive across sections")

        if parsed.get("seo_keywords", "").count(",") < 4:
            raise ValueError("SEO keywords appear too generic or insufficient")

    def _call_claude(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
        }
        last_exception: Optional[Exception] = None
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                response = requests.post(self.api_url, json=payload, headers=headers, timeout=self.DEFAULT_TIMEOUT)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as exc:
                last_exception = exc
                logger.warning("Claude request failed on attempt %s: %s", attempt, exc)
                if attempt < self.MAX_RETRIES:
                    time.sleep(self.BACKOFF_SECONDS * attempt)
        logger.error("Claude API failed after %s attempts", self.MAX_RETRIES)
        raise RuntimeError("Failed to call Claude API") from last_exception

    def _extract_text(self, response: Dict[str, Any]) -> str:
        if not isinstance(response, dict):
            raise ValueError("Unexpected Claude API response format")
        raw = response.get("completion") or response.get("text") or ""
        if not raw:
            raise ValueError("Claude API response contained no text")
        return raw.strip()

    def _parse_output(self, raw_text: str) -> Dict[str, Any]:
        parsed = self._try_parse_json(raw_text)
        if parsed is None:
            parsed = self._parse_labeled_text(raw_text)
        if parsed is None:
            raise ValueError("Unable to parse Claude output into structured post data")
        try:
            validated = ClaudePostSchema(**parsed)
            return validated.dict()
        except ValidationError as exc:
            logger.error("Claude output validation failed: %s", exc)
            raise

    def _try_parse_json(self, raw_text: str) -> Optional[Dict[str, Any]]:
        raw_text = raw_text.strip()
        start = raw_text.find("{")
        end = raw_text.rfind("}")
        if start == -1 or end == -1:
            return None
        try:
            return json.loads(raw_text[start:end + 1])
        except json.JSONDecodeError:
            return None

    def _parse_labeled_text(self, raw_text: str) -> Optional[Dict[str, Any]]:
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        result: Dict[str, str] = {
            "hookline": "",
            "subheadline": "",
            "body": "",
            "cta": "",
            "seo_keywords": "",
            "hashtags": "",
        }
        current_key: Optional[str] = None
        for line in lines:
            lower = line.lower()
            if lower.startswith("hookline"):
                current_key = "hookline"
                result[current_key] = line.split(":", 1)[-1].strip()
            elif lower.startswith("sub-headline") or lower.startswith("subheadline"):
                current_key = "subheadline"
                result[current_key] = line.split(":", 1)[-1].strip()
            elif lower.startswith("body"):
                current_key = "body"
                result[current_key] = line.split(":", 1)[-1].strip()
            elif lower.startswith("cta"):
                current_key = "cta"
                result[current_key] = line.split(":", 1)[-1].strip()
            elif "[" in line and "]" in line and not result["seo_keywords"]:
                result["seo_keywords"] = line[line.find("["): line.rfind("]") + 1]
                current_key = None
            elif line.startswith("#") and not result["hashtags"]:
                result["hashtags"] = line
                current_key = None
            elif current_key:
                result[current_key] += " " + line
        if any(not value for value in result.values()):
            return None
        return result
