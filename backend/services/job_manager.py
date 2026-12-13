"""Background job lifecycle manager for asynchronous analysis and strategy workflows."""

import logging
import traceback
import uuid
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Optional

from sqlalchemy.orm import Session

from backend.database.session import SessionLocal
from backend.models.operations import AnalysisJob
from backend.services.llm_provider import MissingAIKeyError

logger = logging.getLogger(__name__)


def create_job(
    db: Session,
    *,
    user_id: int,
    job_type: str,
    business_id: Optional[int] = None,
) -> AnalysisJob:
    job = AnalysisJob(
        id=str(uuid.uuid4()),
        user_id=user_id,
        business_id=business_id,
        job_type=job_type,
        status="pending",
        current_stage="Queued",
        progress_percent=0,
        logs=[
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "stage": "Queued",
                "message": f"Job '{job_type}' queued for execution.",
            }
        ],
        result_summary={},
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def update_job_progress(
    db: Session,
    job_id: str,
    *,
    stage: str,
    progress_percent: int,
    message: str,
    status: str = "running",
) -> None:
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        return
    logs = list(job.logs or [])
    logs.append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "stage": stage,
            "message": message,
        }
    )
    job.status = status
    job.current_stage = stage
    job.progress_percent = progress_percent
    job.logs = logs
    db.commit()


def run_job_in_background(
    job_id: str,
    worker_fn: Callable[[Session, Callable[[str, int, str], None]], Dict[str, Any]],
) -> None:
    """Execute a background task with its own SQLAlchemy session and clean error capture."""
    db = SessionLocal()
    try:
        def _progress(stage: str, percent: int, message: str) -> None:
            update_job_progress(
                db,
                job_id,
                stage=stage,
                progress_percent=percent,
                message=message,
                status="running",
            )

        _progress("Starting", 5, "Initializing multi-agent execution...")
        summary = worker_fn(db, _progress)

        job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
        if job:
            logs = list(job.logs or [])
            logs.append(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "stage": "Completed",
                    "message": "Workflow finished successfully.",
                }
            )
            job.status = "completed"
            job.current_stage = "Completed"
            job.progress_percent = 100
            job.result_summary = summary or {}
            if summary and summary.get("business_id"):
                job.business_id = summary["business_id"]
            job.logs = logs
            db.commit()
    except MissingAIKeyError as exc:
        logger.warning("Background job %s stopped due to missing AI key: %s", job_id, exc)
        job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
        if job:
            job.status = "failed"
            job.current_stage = "Configuration Required"
            job.error_message = str(exc)
            db.commit()
    except Exception as exc:
        logger.error("Background job %s failed: %s\n%s", job_id, exc, traceback.format_exc())
        job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
        if job:
            job.status = "failed"
            job.current_stage = "Failed"
            job.error_message = str(exc)
            db.commit()
    finally:
        db.close()
