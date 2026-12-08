from typing import Annotated

import structlog
from fastapi import Depends, Request

from app.core.config import Settings
from app.core.database import Database
from app.features.auth.infrastructure.security import SystemClock
from app.features.evaluation.application.use_cases import RunEvaluation
from app.features.evaluation.domain.ports import (
    ActivityRepository,
    EvaluationEngine,
    EvaluationQueue,
    EvaluationRepository,
    PromptExecutor,
    PromptJudge,
    QuotaPolicy,
    SubmissionRepository,
)
from app.features.evaluation.infrastructure.llm import (
    STUB_LLM_NAME,
    LlmPromptExecutor,
    LlmPromptJudge,
    build_fallback_llm_client,
    build_llm_client,
    selected_fallback_llm_name,
    selected_llm_name,
)
from app.features.evaluation.infrastructure.local_provider import (
    LocalPromptExecutor,
    LocalPromptJudge,
)
from app.features.evaluation.infrastructure.memory_repository import (
    InMemoryActivityRepository,
    InMemoryEvaluationRepository,
    InMemorySubmissionRepository,
    InMemoryUsageRecorder,
    UnlimitedQuota,
)
from app.features.evaluation.infrastructure.redis_queue import build_evaluation_queue
from app.features.evaluation.infrastructure.sql_repository import (
    SqlAlchemyActivityRepository,
    SqlAlchemyEvaluationRepository,
    SqlAlchemySubmissionRepository,
    SqlAlchemyUsageRecorder,
)


def build_evaluation_container(
    settings: Settings, database: Database | None = None
) -> dict[str, object]:
    if database is not None:
        activities: ActivityRepository = SqlAlchemyActivityRepository(database)
        submissions: SubmissionRepository = SqlAlchemySubmissionRepository(database)
        evaluations: EvaluationRepository = SqlAlchemyEvaluationRepository(database)
        usage: object = SqlAlchemyUsageRecorder(database, settings)
    else:
        structlog.get_logger().warning(
            "evaluation_using_in_memory_repositories",
            detail="ILIA_DATABASE_URL is not set; submissions will be lost on restart",
        )
        activities = InMemoryActivityRepository()
        submissions = InMemorySubmissionRepository()
        evaluations = InMemoryEvaluationRepository()
        usage = InMemoryUsageRecorder()

    # A configured provider grades for real; without one the pipeline runs
    # against the local stub, which produces schema-valid output and grades
    # nothing — and says so out loud in the feedback the teacher reads.
    client = build_llm_client(settings)
    executor: PromptExecutor
    judge: PromptJudge
    if client is not None:
        executor = LlmPromptExecutor(client)
        judge = LlmPromptJudge(client)
        llm_name = selected_llm_name(settings)
    else:
        structlog.get_logger().warning(
            "evaluation_using_local_stub",
            detail="ILIA_LLM_PROVIDER is not set; submissions are not really graded",
        )
        executor = LocalPromptExecutor()
        judge = LocalPromptJudge()
        llm_name = STUB_LLM_NAME

    # Optional second provider for when the primary is down. Built (and
    # validated) at startup like the primary, never lazily during an outage.
    fallback_client = build_fallback_llm_client(settings)
    fallback: EvaluationEngine | None = None
    if fallback_client is not None:
        fallback = EvaluationEngine(
            executor=LlmPromptExecutor(fallback_client),
            judge=LlmPromptJudge(fallback_client),
        )

    run = RunEvaluation(
        activities=activities,
        submissions=submissions,
        evaluations=evaluations,
        executor=executor,
        judge=judge,
        usage=usage,  # type: ignore[arg-type]
        clock=SystemClock(),
        fallback=fallback,
    )

    return {
        "activities": activities,
        "submissions": submissions,
        "evaluations": evaluations,
        "usage": usage,
        # Unlimited by default. `create_app` swaps in the plan-backed policy at
        # startup when billing is configured, so neither feature has to import
        # the other's container.
        "quota": UnlimitedQuota(),
        "run": run,
        "queue": build_evaluation_queue(settings, run.execute),
        # What `/health/ready` reports. The name evaluation actually selected,
        # not the raw env string — whitespace is the stub.
        "llm": llm_name,
        "llm_fallback": selected_fallback_llm_name(settings) if fallback else None,
    }


def get_activities(request: Request) -> ActivityRepository:
    return request.app.state.evaluation["activities"]  # type: ignore[no-any-return]


def get_submissions(request: Request) -> SubmissionRepository:
    return request.app.state.evaluation["submissions"]  # type: ignore[no-any-return]


def get_evaluations(request: Request) -> EvaluationRepository:
    return request.app.state.evaluation["evaluations"]  # type: ignore[no-any-return]


def get_quota(request: Request) -> QuotaPolicy:
    return request.app.state.evaluation["quota"]  # type: ignore[no-any-return]


def get_queue(request: Request) -> EvaluationQueue:
    return request.app.state.evaluation["queue"]  # type: ignore[no-any-return]


ActivitiesDep = Annotated[ActivityRepository, Depends(get_activities)]
SubmissionsDep = Annotated[SubmissionRepository, Depends(get_submissions)]
EvaluationsDep = Annotated[EvaluationRepository, Depends(get_evaluations)]
QuotaDep = Annotated[QuotaPolicy, Depends(get_quota)]
QueueDep = Annotated[EvaluationQueue, Depends(get_queue)]
