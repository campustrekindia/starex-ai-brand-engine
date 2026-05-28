class AnalyticsAgent:
    """Placeholder for analytics collection."""

    def collect(self, post_id: int) -> dict:
        # In Phase 1, analytics are a stub. Phase 4 will populate this with Meta Graph calls.
        return {
            "post_id": post_id,
            "reach": 0,
            "likes": 0,
            "comments": 0,
            "shares": 0,
            "saves": 0,
            "engagement_rate": "0%",
        }
