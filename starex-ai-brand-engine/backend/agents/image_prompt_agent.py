import pathlib

PROMPT_FILE = pathlib.Path(__file__).resolve().parent / ".." / "prompts" / "image_prompt.txt"

class ImagePromptAgent:
    """Builds a visual prompt for OpenAI image generation."""

    def build_prompt(self, topic: str, content: dict) -> str:
        prompt_template = PROMPT_FILE.read_text().strip()
        prompt = (
            f"{prompt_template}\n\n"
            f"Topic: {topic}.\n"
            f"Hookline: {content.get('hookline', '')}.\n"
            f"Subheadline: {content.get('subheadline', '')}.\n"
            "Visual style: cinematic, premium, future-focused, editorial photography."
        )
        return prompt
