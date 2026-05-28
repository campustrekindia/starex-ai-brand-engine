from datetime import datetime
from sqlalchemy import Column, Date, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy import create_engine
import os

Base = declarative_base()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./starex_brand_engine.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

class PlannedPost(Base):
    __tablename__ = "planned_posts"
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(256), nullable=False)
    emotion = Column(String(128), nullable=False)
    scheduled_date = Column(Date, nullable=False)
    status = Column(String(64), nullable=False, default="pending")
    generated_posts = relationship("GeneratedPost", back_populates="planned_post")

class GeneratedPost(Base):
    __tablename__ = "generated_posts"
    id = Column(Integer, primary_key=True, index=True)
    planned_post_id = Column(Integer, ForeignKey("planned_posts.id"), nullable=False)
    hookline = Column(String(512), nullable=False)
    subheadline = Column(String(512), nullable=False)
    body = Column(Text, nullable=False)
    cta = Column(String(256), nullable=False)
    seo_keywords = Column(Text, nullable=False)
    hashtags = Column(Text, nullable=False)
    image_prompt = Column(Text, nullable=False)
    image_url = Column(String(1024), nullable=True)
    approval_status = Column(String(64), nullable=False, default="pending")
    published_at = Column(DateTime, nullable=True)
    planned_post = relationship("PlannedPost", back_populates="generated_posts")

class Analytics(Base):
    __tablename__ = "analytics"
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("generated_posts.id"), nullable=False)
    reach = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    saves = Column(Integer, default=0)
    engagement_rate = Column(String(32), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)
