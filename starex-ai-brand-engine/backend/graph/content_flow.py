import logging
import os
from datetime import date, datetime, timedelta
from backend.agents.topic_agent import TopicAgent
from backend.agents.claude_content_agent import ClaudeContentAgent
from backend.agents.image_prompt_agent import ImagePromptAgent
from backend.agents.image_agent import OpenAIImageAgent
from backend.agents.analytics_agent import AnalyticsAgent
from backend.services.drive_service import DriveService
from backend.services.sheets_service import SheetsService
from backend.services.supabase_service import SupabaseService
from backend.services.telegram_service import TelegramService
from backend.services.meta_service import MetaService
from backend.graph.langgraph_flow import LangGraphFlow
from backend.db.database import SessionLocal, PlannedPost, GeneratedPost, Analytics

logger = logging.getLogger("starex.content_flow")
logger.setLevel(logging.INFO)

class ContentFlow:
    """Orchestrates the end-to-end post generation pipeline using LangGraph-style steps."""

    def __init__(self):
        self.topic_agent = TopicAgent()
        self.claude_agent = ClaudeContentAgent()
        self.prompt_agent = ImagePromptAgent()
        self.image_agent = OpenAIImageAgent()
        self.drive = DriveService()
        self.sheets = SheetsService()
        self.supabase = SupabaseService()
        self.telegram = TelegramService()
        self.meta = MetaService()
        self.analytics_agent = AnalyticsAgent()
        self.queue_window = 7
        self.graph = self._build_graph()

    def _build_graph(self):
        graph = LangGraphFlow()
        graph.add_step("select_topic", self._select_or_create_planned_post)
        graph.add_step("generate_content", self._generate_content)
        graph.add_step("build_image_prompt", self._build_image_prompt)
        graph.add_step("generate_image", self._generate_image)
        graph.add_step("upload_image", self._upload_image)
        graph.add_step("log_sheet", self._log_sheet)
        graph.add_step("save_supabase", self._save_supabase)
        graph.add_step("store_post", self._store_post)
        graph.add_step("send_preview", self._send_preview)
        graph.add_step("replenish_queue", self._replenish_queue)
        return graph

    def run_generation(self):
        with SessionLocal() as session:
            self.session = session
            context = self.graph.execute({})
            return context.get("post_payload")

    def _select_or_create_planned_post(self, context: dict) -> dict:
        today = date.today()
        planned = self.session.query(PlannedPost).filter(PlannedPost.scheduled_date == today).first()
        if not planned:
            topic, emotion = self.topic_agent.next_topic()
            planned = PlannedPost(topic=topic, emotion=emotion, scheduled_date=today, status="planned")
            self.session.add(planned)
            self.session.commit()
            self.session.refresh(planned)
        context["planned_post"] = planned
        context["topic"] = planned.topic
        context["emotion"] = planned.emotion
        return context

    def _generate_content(self, context: dict) -> dict:
        content = self.claude_agent.create_content(context["topic"], context["emotion"])
        content["image_prompt"] = ""
        context["content"] = content
        return context

    def _build_image_prompt(self, context: dict) -> dict:
        prompt = self.prompt_agent.build_prompt(context["topic"], context["content"])
        context["content"]["image_prompt"] = prompt
        return context

    def _generate_image(self, context: dict) -> dict:
        context["image_bytes"] = self.image_agent.generate_image(context["content"]["image_prompt"])
        return context

    def _upload_image(self, context: dict) -> dict:
        context["image_url"] = self.drive.upload_image(context["image_bytes"])
        return context

    def _log_sheet(self, context: dict) -> dict:
        self.sheets.log_post(context["content"], context["image_url"])
        return context

    def _save_supabase(self, context: dict) -> dict:
        self.supabase.save_post(context["content"], context["image_url"], context["topic"], context["emotion"])
        return context

    def _store_post(self, context: dict) -> dict:
        content = context["content"]
        post = GeneratedPost(
            planned_post_id=context["planned_post"].id,
            hookline=content["hookline"],
            subheadline=content["subheadline"],
            body=content["body"],
            cta=content["cta"],
            seo_keywords=content["seo_keywords"],
            hashtags=content["hashtags"],
            image_prompt=content["image_prompt"],
            image_url=context["image_url"],
            approval_status="pending",
        )
        self.session.add(post)
        self.session.commit()
        self.session.refresh(post)
        context["generated_post"] = post
        context["post_payload"] = {
            "id": post.id,
            "hookline": post.hookline,
            "subheadline": post.subheadline,
            "body": post.body,
            "cta": post.cta,
            "seo_keywords": post.seo_keywords,
            "hashtags": post.hashtags,
            "image_url": post.image_url,
        }
        return context

    def _send_preview(self, context: dict) -> dict:
        self.telegram.send_post_preview(context["post_payload"])
        return context

    def _load_generated_post(self, session, post_id: int) -> GeneratedPost:
        post = session.query(GeneratedPost).filter(GeneratedPost.id == post_id).first()
        if not post:
            raise ValueError(f"Generated post {post_id} not found")
        return post

    def approve_post(self, post_id: int) -> dict:
        with SessionLocal() as session:
            post = self._load_generated_post(session, post_id)
            post.approval_status = "approved"
            session.commit()
            logger.info("Post %s approved for publishing", post_id)
            return self.publish_post(post_id, session=session)

    def approve_and_publish(self, post_id: int) -> dict:
        return self.approve_post(post_id)

    def skip_post(self, post_id: int) -> dict:
        with SessionLocal() as session:
            post = self._load_generated_post(session, post_id)
            if post.published_at is not None:
                raise ValueError("Cannot skip a post that has already been published")
            post.approval_status = "skipped"
            session.commit()
            logger.info("Post %s skipped", post_id)
            return {"status": "skipped", "post_id": post.id}

    def publish_post(self, post_id: int, session=None) -> dict:
        own_session = False
        if session is None:
            session = SessionLocal()
            own_session = True
        try:
            post = session.query(GeneratedPost).filter(GeneratedPost.id == post_id).first()
            if not post:
                raise ValueError("Post not found")
            if post.approval_status != "approved":
                raise ValueError("Post must be approved before publishing")
            caption = f"{post.hookline}\n\n{post.body}\n\n{post.cta}"
            publish_metadata = self.meta.publish_post(post.image_url, caption)
            post.published_at = datetime.utcnow()
            post.approval_status = "published"
            session.commit()
            analytics = self.analytics_agent.collect(post.id)
            self._store_analytics(session, post.id, analytics)
            logger.info("Post %s published with metadata %s", post_id, publish_metadata)
            return {"publish": publish_metadata, "analytics": analytics}
        finally:
            if own_session:
                session.close()

    def regenerate_caption(self, post_id: int) -> dict:
        with SessionLocal() as session:
            post = self._load_generated_post(session, post_id)
            topic = post.planned_post.topic
            emotion = post.planned_post.emotion
            logger.info("Regenerating caption for post %s", post_id)
            content = self.claude_agent.generate_post(topic, emotion)
            post.hookline = content["hookline"]
            post.subheadline = content["subheadline"]
            post.body = content["body"]
            post.cta = content["cta"]
            post.seo_keywords = content["seo_keywords"]
            post.hashtags = content["hashtags"]
            if post.approval_status == "approved":
                post.approval_status = "pending"
            session.commit()
            session.refresh(post)
            preview = {
                "id": post.id,
                "hookline": post.hookline,
                "subheadline": post.subheadline,
                "body": post.body,
                "cta": post.cta,
                "seo_keywords": post.seo_keywords,
                "hashtags": post.hashtags,
                "image_url": post.image_url,
            }
            self.telegram.send_post_preview(preview)
            return preview

    def regenerate_image(self, post_id: int) -> dict:
        with SessionLocal() as session:
            post = self._load_generated_post(session, post_id)
            logger.info("Regenerating image for post %s", post_id)
            prompt = post.image_prompt
            if not prompt:
                prompt = self.prompt_agent.build_prompt(post.planned_post.topic, {
                    "hookline": post.hookline,
                    "subheadline": post.subheadline,
                })
            image_bytes = self.image_agent.generate_image(prompt)
            image_url = self.drive.upload_image(image_bytes)
            post.image_url = image_url
            post.image_prompt = prompt
            if post.approval_status == "approved":
                post.approval_status = "pending"
            session.commit()
            session.refresh(post)
            preview = {
                "id": post.id,
                "hookline": post.hookline,
                "subheadline": post.subheadline,
                "body": post.body,
                "cta": post.cta,
                "seo_keywords": post.seo_keywords,
                "hashtags": post.hashtags,
                "image_url": post.image_url,
            }
            self.telegram.send_post_preview(preview)
            return preview

    def _store_analytics(self, session, post_id: int, analytics: dict):
        record = Analytics(
            post_id=post_id,
            reach=analytics.get("reach", 0),
            likes=analytics.get("likes", 0),
            comments=analytics.get("comments", 0),
            shares=analytics.get("shares", 0),
            saves=analytics.get("saves", 0),
            engagement_rate=str(analytics.get("engagement_rate", "0%")),
        )
        session.add(record)
        session.commit()

    def _replenish_queue(self, context: dict) -> dict:
        now = date.today()
        existing = {
            plan.scheduled_date
            for plan in self.session.query(PlannedPost).filter(PlannedPost.scheduled_date >= now).all()
        }
        for offset in range(1, self.queue_window):
            next_date = now + timedelta(days=offset)
            if next_date not in existing:
                topic, emotion = self.topic_agent.next_topic()
                planned = PlannedPost(topic=topic, emotion=emotion, scheduled_date=next_date, status="planned")
                self.session.add(planned)
        self.session.commit()
        return context
