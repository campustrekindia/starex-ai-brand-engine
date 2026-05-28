import importlib.util
import logging
import os
import platform
import sys
from pathlib import Path
from typing import Any, Dict, List

from backend.db.database import engine
from backend.scheduler.jobs import JOB_ID, scheduler

logger = logging.getLogger("starex.deployment")

REQUIRED_ENV_VARS = [
    "CLAUDE_API_KEY",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
]
OPTIONAL_ENV_VARS = [
    "META_PAGE_ACCESS_TOKEN",
    "META_IG_USER_ID",
    "META_PAGE_ID",
]
CRITICAL_PACKAGES = [
    "fastapi",
    "uvicorn",
    "requests",
    "sqlalchemy",
    "pydantic",
    "apscheduler",
    "python_dotenv",
]
REQUIREMENTS_PATH = Path(__file__).resolve().parent.parent.parent / "requirements.txt"


def _mask_value(value: str) -> str:
    if not value:
        return "<missing>"
    if len(value) <= 6:
        return "******"
    return value[:3] + "..." + value[-3:]


def validate_env() -> Dict[str, Any]:
    env_status: Dict[str, Any] = {"required": {}, "optional": {}}
    missing_required: List[str] = []
    missing_optional: List[str] = []

    for var in REQUIRED_ENV_VARS:
        value = os.getenv(var)
        env_status["required"][var] = bool(value)
        if not value:
            missing_required.append(var)

    for var in OPTIONAL_ENV_VARS:
        value = os.getenv(var)
        env_status["optional"][var] = bool(value)
        if not value:
            missing_optional.append(var)

    env_status["missing_required"] = missing_required
    env_status["missing_optional"] = missing_optional
    env_status["valid"] = len(missing_required) == 0
    return env_status


def validate_requirements_file() -> Dict[str, Any]:
    if not REQUIREMENTS_PATH.exists():
        logger.error("requirements.txt not found at %s", REQUIREMENTS_PATH)
        return {"exists": False, "packages_count": 0}

    contents = REQUIREMENTS_PATH.read_text(encoding="utf-8")
    lines = [line.strip() for line in contents.splitlines() if line.strip() and not line.strip().startswith("#")]
    return {"exists": True, "packages_count": len(lines), "file_path": str(REQUIREMENTS_PATH)}


def validate_installed_packages() -> Dict[str, Any]:
    missing = []
    for package in CRITICAL_PACKAGES:
        if importlib.util.find_spec(package) is None:
            missing.append(package)
    return {"missing_packages": missing, "all_installed": len(missing) == 0}


def check_db_connection() -> Dict[str, Any]:
    try:
        with engine.connect() as connection:
            connection.execute("SELECT 1")
        return {"database": "ok"}
    except Exception as exc:
        logger.exception("Database connection check failed")
        return {"database": "error", "details": str(exc)}


def startup_diagnostics() -> Dict[str, Any]:
    env = validate_env()
    requirements = validate_requirements_file()
    packages = validate_installed_packages()
    db = check_db_connection()

    diagnostics = {
        "py_version": sys.version.split()[0],
        "platform": platform.platform(),
        "python_path": sys.executable,
        "environment": env,
        "requirements": requirements,
        "packages": packages,
        "database": db,
        "scheduler_job_id": JOB_ID,
        "scheduler_running": scheduler.running,
    }
    logger.info("Startup diagnostics: %s", diagnostics)
    return diagnostics


def check_readiness() -> Dict[str, Any]:
    env = validate_env()
    db = check_db_connection()
    scheduler_job = scheduler.get_job(JOB_ID)

    return {
        "status": "ok" if env["valid"] and db.get("database") == "ok" else "degraded",
        "env": env,
        "database": db,
        "scheduler": {
            "job_id": JOB_ID,
            "registered": scheduler_job is not None,
            "running": scheduler.running,
            "next_run_time": scheduler_job.next_run_time.isoformat() if scheduler_job else None,
            "paused": scheduler_job is not None and scheduler_job.next_run_time is None,
        },
    }
