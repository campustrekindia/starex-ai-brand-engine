import logging
import os
from dotenv import load_dotenv
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
from backend.db.database import init_db
from backend.graph.content_flow import ContentFlow
from backend.services.telegram_service import TelegramService
from backend.scheduler.jobs import get_scheduler_status, shutdown_scheduler, start_scheduler
from backend.utils.deployment import check_readiness, startup_diagnostics
from backend.utils.logging import setup_logging

setup_logging()
logger = logging.getLogger("starex")

load_dotenv()
app = FastAPI(title="Starex AI Brand Engine")

@app.on_event("startup")
def startup_event():
    init_db()
    diagnostics = startup_diagnostics()
    if not diagnostics["environment"]["valid"]:
        missing = diagnostics["environment"]["missing_required"]
        logger.error("Startup failed because required env vars are missing: %s", missing)
        raise RuntimeError(f"Missing required environment variables: {missing}")

    start_scheduler()
    logger.info("Application startup completed", extra={"diagnostics": diagnostics})

@app.on_event("shutdown")
def shutdown_event():
    shutdown_scheduler()
    logger.info("Application shutdown completed")

@app.get("/health")
def health_check():
    status = check_readiness()
    if status["status"] != "ok":
        raise HTTPException(status_code=503, detail="Service degraded")
    return status

@app.get("/scheduler/status")
def scheduler_status():
    return get_scheduler_status()

@app.post("/generate")
def generate_post(background_tasks: BackgroundTasks):
    flow = ContentFlow()
    result = flow.run_generation()
    if not result:
        raise HTTPException(status_code=500, detail="Unable to generate post")
    background_tasks.add_task(TelegramService().send_post_preview, result)
    return JSONResponse(content={"message": "Post generated and preview queued", "post_id": result.get("id")})

@app.post("/telegram/update")
def telegram_update(update: dict):
    service = TelegramService()
    result = service.handle_update(update)
    action = result.get("status")
    post_id = result.get("post_id")
    chat_id = result.get("chat_id")

    if action in {"approve", "regen_caption", "regen_image", "skip"} and post_id is not None:
        flow = ContentFlow()
        try:
            if action == "approve":
                flow.approve_post(post_id)
            elif action == "regen_caption":
                flow.regenerate_caption(post_id)
            elif action == "regen_image":
                flow.regenerate_image(post_id)
            elif action == "skip":
                flow.skip_post(post_id)
        except Exception as exc:
            logger.exception("Telegram callback action failed: %s for post %s", action, post_id)
            if chat_id:
                service.send_message(chat_id, f"Unable to complete {action.replace('_', ' ')} for post {post_id}: {exc}")
            return {"status": "error", "detail": str(exc)}

    return {"status": "ok", "result": result}

@app.post("/publish/{post_id}")
def publish_post(post_id: int):
    flow = ContentFlow()
    try:
        publish_response = flow.publish_post(post_id)
        return {"status": "published", "post_id": post_id, "meta": publish_response}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
