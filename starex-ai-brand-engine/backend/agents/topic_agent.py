import random
from datetime import date

class TopicAgent:
    """Creates the next aspirational university branding topic."""

    aspirational_topics = [
        "future-ready leadership in higher education",
        "the new campus experience for ambitious learners",
        "transformative education for creative changemakers",
        "bold academic journeys for young women in India",
        "luxury student identity meets purpose-driven learning",
    ]

    emotional_themes = [
        "ambition",
        "transformation",
        "confidence",
        "future success",
        "belonging",
        "innovation",
        "leadership",
        "independence",
    ]

    def _rotate_emotion(self) -> str:
        index = date.today().toordinal() % len(self.emotional_themes)
        return self.emotional_themes[index]

    def next_topic(self):
        topic = random.choice(self.aspirational_topics)
        emotion = self._rotate_emotion()
        return topic, emotion
