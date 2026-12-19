from abc import ABC, abstractmethod
import asyncio
from datetime import datetime, timezone
import logging
from typing import Awaitable, Callable, Dict, Optional

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models.event_video import EventJob, EventProject
from app.models.media_production import VideoProject

logger = logging.getLogger("creatoros.jobs")

JobCoroutineFactory = Callable[[int, int, int, sessionmaker], Awaitable[None]]

ACTIVE_EVENT_STATUSES = (
    "queued",
    "extracting_scenes",
    "analyzing_footage",
    "planning_storyboard",
    "preparing_audio",
    "rendering",
    "finalizing",
)


class NonRetryableJobError(Exception):
    """Error raised for validation/input issues that should not be retried automatically."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class JobQueueBackend(ABC):
    """Queue backend abstraction allowing Redis/ARQ drop-in scaling without API route rewrites."""

    @abstractmethod
    async def enqueue_event_job(
        self,
        *,
        job_id: int,
        project_id: int,
        user_id: int,
        job_type: str,
        session_factory: sessionmaker,
        worker_fn: JobCoroutineFactory,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def active_counts(self) -> Dict[str, int]:
        raise NotImplementedError

    @abstractmethod
    def recover_interrupted_jobs(self, session_factory: sessionmaker) -> Dict[str, int]:
        raise NotImplementedError


class LocalDBJobRunner(JobQueueBackend):
    """
    Persistent SQL-backed async runner with bounded semaphores, retry support,
    and startup crash recovery.
    """

    def __init__(self) -> None:
        self._analysis_semaphore: Optional[asyncio.Semaphore] = None
        self._render_semaphore: Optional[asyncio.Semaphore] = None
        self._project_locks: Dict[int, asyncio.Lock] = {}
        self._active_tasks: Dict[int, asyncio.Task] = {}

    def _get_analysis_sem(self) -> asyncio.Semaphore:
        if self._analysis_semaphore is None:
            self._analysis_semaphore = asyncio.Semaphore(
                max(1, int(settings.EVENT_ANALYSIS_CONCURRENCY))
            )
        return self._analysis_semaphore

    def _get_render_sem(self) -> asyncio.Semaphore:
        if self._render_semaphore is None:
            self._render_semaphore = asyncio.Semaphore(
                max(1, int(settings.RENDER_CONCURRENCY))
            )
        return self._render_semaphore

    def _get_project_lock(self, project_id: int) -> asyncio.Lock:
        lock = self._project_locks.get(project_id)
        if lock is None:
            lock = asyncio.Lock()
            self._project_locks[project_id] = lock
        return lock

    def is_project_active(self, project_id: int) -> bool:
        task = self._active_tasks.get(project_id)
        return task is not None and not task.done()

    def active_counts(self) -> Dict[str, int]:
        running = sum(1 for t in self._active_tasks.values() if not t.done())
        return {
            "active_tasks": running,
            "analysis_concurrency_limit": max(1, int(settings.EVENT_ANALYSIS_CONCURRENCY)),
            "render_concurrency_limit": max(1, int(settings.RENDER_CONCURRENCY)),
        }

    async def enqueue_event_job(
        self,
        *,
        job_id: int,
        project_id: int,
        user_id: int,
        job_type: str,
        session_factory: sessionmaker,
        worker_fn: JobCoroutineFactory,
    ) -> None:
        sem = self._get_render_sem() if job_type == "render" else self._get_analysis_sem()
        proj_lock = self._get_project_lock(project_id)

        async def _runner() -> None:
            async with proj_lock:
                async with sem:
                    max_attempts = 2
                    with session_factory() as s:
                        job_row = s.get(EventJob, job_id)
                        if job_row:
                            max_attempts = max(1, int(job_row.max_attempts or 1))

                    for attempt in range(1, max_attempts + 1):
                        def _mark_attempt():
                            with session_factory() as s:
                                job = s.get(EventJob, job_id)
                                if job:
                                    job.status = "running"
                                    job.attempts = attempt
                                    if job.started_at is None:
                                        job.started_at = datetime.now(timezone.utc)
                                    job.error_message = ""
                                    s.commit()

                        await asyncio.to_thread(_mark_attempt)

                        try:
                            await worker_fn(job_id, project_id, user_id, session_factory)

                            def _mark_done():
                                with session_factory() as s:
                                    job = s.get(EventJob, job_id)
                                    if job and job.status != "failed":
                                        job.status = "completed"
                                        job.progress_percent = 100
                                        job.completed_at = datetime.now(timezone.utc)
                                        s.commit()

                            await asyncio.to_thread(_mark_done)
                            return
                        except NonRetryableJobError as exc:
                            logger.warning(
                                "EventJob %s (project=%s) non-retryable failure: %s",
                                job_id,
                                project_id,
                                exc.message,
                            )
                            self._persist_job_failure(
                                session_factory, job_id, project_id, exc.message
                            )
                            return
                        except Exception as exc:
                            err_text = str(getattr(exc, "message", None) or str(exc) or type(exc).__name__)
                            logger.warning(
                                "EventJob %s (project=%s) attempt=%d/%d failed: %s",
                                job_id,
                                project_id,
                                attempt,
                                max_attempts,
                                err_text[:240],
                            )
                            if attempt < max_attempts:
                                await asyncio.sleep(min(1.5 * attempt, 4.0))
                                continue
                            self._persist_job_failure(
                                session_factory, job_id, project_id, err_text[:1000]
                            )
                            return

        task = asyncio.create_task(_runner())
        self._active_tasks[project_id] = task
        task.add_done_callback(lambda _t: self._active_tasks.pop(project_id, None))

    def _persist_job_failure(
        self,
        session_factory: sessionmaker,
        job_id: int,
        project_id: int,
        error_message: str,
    ) -> None:
        with session_factory() as s:
            job = s.get(EventJob, job_id)
            if job:
                job.status = "failed"
                job.error_message = error_message[:1500]
                job.message = f"Failed: {error_message[:280]}"
                job.completed_at = datetime.now(timezone.utc)
            proj = s.get(EventProject, project_id)
            if proj:
                proj.status = "failed"
                proj.progress_stage = "failed"
                proj.progress_message = (
                    "Processing failed. Uploaded files and settings are preserved — review error and retry."
                )
                proj.error_message = error_message[:1500]
            s.commit()

    def recover_interrupted_jobs(self, session_factory: sessionmaker) -> Dict[str, int]:
        """
        Mark any jobs or projects left active after a backend crash/restart as recoverable
        failures so users never get stuck behind permanent 409 Conflict locks.
        """
        recovered_event_jobs = 0
        recovered_event_projects = 0
        recovered_video_projects = 0

        with session_factory() as s:
            stale_jobs = s.scalars(
                select(EventJob).where(EventJob.status.in_(("queued", "running")))
            ).all()
            for j in stale_jobs:
                j.status = "interrupted"
                j.error_message = "Job was interrupted by backend restart. You can safely retry."
                j.message = "Interrupted by restart — uploaded media preserved."
                j.completed_at = datetime.now(timezone.utc)
                recovered_event_jobs += 1

            stale_event_projects = s.scalars(
                select(EventProject).where(EventProject.status.in_(ACTIVE_EVENT_STATUSES))
            ).all()
            for p in stale_event_projects:
                has_storyboard = bool(
                    isinstance(p.storyboard_edl_json, dict)
                    and p.storyboard_edl_json.get("timeline_clips")
                )
                p.status = "failed"
                p.progress_stage = "interrupted"
                p.progress_percent = 0
                p.progress_message = (
                    "Interrupted by backend restart. Your uploaded files"
                    + (" and storyboard" if has_storyboard else "")
                    + " are preserved — click retry."
                )
                if not p.error_message:
                    p.error_message = "Previous background task was interrupted by server restart."
                recovered_event_projects += 1

            stale_video_projects = s.scalars(
                select(VideoProject).where(
                    VideoProject.status.in_(("queued", "downloading_clips", "rendering"))
                )
            ).all()
            for vp in stale_video_projects:
                vp.status = "failed"
                vp.progress_percent = 0
                vp.progress_message = (
                    "Rendering was interrupted by backend restart. Your selections are preserved."
                )
                if not vp.error_message:
                    vp.error_message = "Background assembly task interrupted by server restart."
                recovered_video_projects += 1

            if recovered_event_jobs or recovered_event_projects or recovered_video_projects:
                s.commit()

        return {
            "recovered_event_jobs": recovered_event_jobs,
            "recovered_event_projects": recovered_event_projects,
            "recovered_video_projects": recovered_video_projects,
        }


job_runner = LocalDBJobRunner()
