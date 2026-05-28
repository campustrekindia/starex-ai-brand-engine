import logging
import time
from zoneinfo import ZoneInfo

from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.schedulers.background import BackgroundScheduler

from backend.graph.content_flow import ContentFlow

logger = logging.getLogger("starex.scheduler")
logger.setLevel(logging.INFO)

SCHEDULER_TIMEZONE = ZoneInfo("Asia/Kolkata")
JOB_ID = "daily_generation"
DAILY_HOUR = 9
DAILY_MINUTE = 0
MAX_RETRIES = 3
BACKOFF_SECONDS = 5

scheduler = BackgroundScheduler(
    jobstores={"default": MemoryJobStore()},
    executors={"default": ThreadPoolExecutor(10)},
    job_defaults={"coalesce": False, "max_instances": 1},
    timezone=SCHEDULER_TIMEZONE,
)


def _run_daily_generation():
    logger.info("Running daily generation job")
    flow = ContentFlow()
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            post = flow.run_generation()
            if post:
                logger.info("Daily generation completed successfully for post %s", post.get("id"))
            else:
                logger.warning("Daily generation completed with no post produced")
            return post
        except Exception as exc:
            logger.exception("Daily generation attempt %s failed", attempt)
            if attempt < MAX_RETRIES:
                time.sleep(BACKOFF_SECONDS * attempt)
            else:
                logger.error("Daily generation failed after %s retries", MAX_RETRIES)
                raise


def start_scheduler():
    if scheduler.get_job(JOB_ID) is not None:
        logger.info("Scheduler already has job %s registered", JOB_ID)
    else:
        scheduler.add_job(
            _run_daily_generation,
            trigger="cron",
            id=JOB_ID,
            hour=DAILY_HOUR,
            minute=DAILY_MINUTE,
            timezone=SCHEDULER_TIMEZONE,
            misfire_grace_time=3600,
            max_instances=1,
        )
        logger.info("Scheduled daily generation job %s at %02d:%02d %s", JOB_ID, DAILY_HOUR, DAILY_MINUTE, SCHEDULER_TIMEZONE)

    if not scheduler.running:
        scheduler.start()
        logger.info("Scheduler started")
    else:
        logger.info("Scheduler is already running")

    job = scheduler.get_job(JOB_ID)
    if job:
        logger.info("Next daily generation run at %s", job.next_run_time)
    return job


def shutdown_scheduler(wait: bool = True):
    if scheduler.running:
        logger.info("Shutting down scheduler")
        scheduler.shutdown(wait=wait)
        logger.info("Scheduler shutdown complete")
    else:
        logger.info("Scheduler is not running")


def pause_scheduler() -> bool:
    job = scheduler.get_job(JOB_ID)
    if job is None:
        logger.warning("Cannot pause scheduler: job %s not found", JOB_ID)
        return False
    scheduler.pause_job(JOB_ID)
    logger.info("Paused daily generation job %s", JOB_ID)
    return True


def resume_scheduler() -> bool:
    job = scheduler.get_job(JOB_ID)
    if job is None:
        logger.warning("Daily generation job %s not found; scheduling fresh job", JOB_ID)
        start_scheduler()
        return True
    scheduler.resume_job(JOB_ID)
    logger.info("Resumed daily generation job %s", JOB_ID)
    return True


def is_scheduler_paused() -> bool:
    job = scheduler.get_job(JOB_ID)
    return job is not None and job.next_run_time is None


def get_scheduler_status() -> dict:
    job = scheduler.get_job(JOB_ID)
    return {
        "job_id": JOB_ID,
        "scheduler_running": scheduler.running,
        "job_registered": job is not None,
        "next_run_time": job.next_run_time.isoformat() if job else None,
        "paused": job is not None and job.next_run_time is None,
    }
