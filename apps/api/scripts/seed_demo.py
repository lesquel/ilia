"""Seed local demo accounts, cohort, plans and catalog.

Canonical courses live in `scripts.seed_catalog` and are safe for the target
environment. This script is the leftover that must not reach production: known
logins and a cohort code for local development / demos entre el equipo.

    uv run python -m scripts.seed_demo
    docker compose run --rm api python -m scripts.seed_demo
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import select

from app.content.teacher_catalog import TEACHER_ACTIVITIES
from app.core.config import get_settings
from app.core.database import Database
from app.features.auth.domain.entities import Email, Role
from app.features.auth.domain.entities import User as AuthUser
from app.features.auth.infrastructure.models import CohortModel
from app.features.auth.infrastructure.security import Argon2PasswordHasher
from app.features.auth.infrastructure.sql_repository import SqlAlchemyUserRepository
from app.features.billing.infrastructure.models import PlanModel
from app.features.catalog.infrastructure.models import CourseModel
from app.features.enrollment.infrastructure.models import EnrollmentModel
from scripts.seed_catalog import publish_catalog

DEMO_COHORT_CODE = "MANTA-SEP-01"
DEMO_PASSWORD = "una-clave-larga"

# Cuentas que el equipo puede compartir en demos locales (nunca producción).
DEMO_USERS: tuple[dict[str, str], ...] = (
    {
        "email": "admin@ilia.demo",
        "full_name": "Admin Demo",
        "role": Role.ADMIN.value,
    },
    {
        "email": "instructor@ilia.demo",
        "full_name": "Instructor Demo",
        "role": Role.INSTRUCTOR.value,
    },
    {
        "email": "estudiante@ilia.demo",
        "full_name": "Estudiante Demo",
        "role": Role.STUDENT.value,
    },
    # Compatibilidad con seeds/tests anteriores.
    {
        "email": "eduardo@manta.gob.ec",
        "full_name": "Eduardo Calvache",
        "role": Role.INSTRUCTOR.value,
    },
)

DEMO_INSTRUCTOR_EMAIL = "instructor@ilia.demo"
PYTHON_COURSE_SLUG = "python-para-docentes-demo"
PYTHON_COURSE_ID = UUID("58a39533-f607-4a36-8f5f-9b089169d3c7")

# **[A confirmar]** — PRD pregunta abierta 4 deja el cupo del tier gratuito y el
# precio del pago sin definir. Estos números son un punto de partida para poder
# probar el flujo, NO una decisión: viven como filas editables justamente para
# que cambiarlos no necesite un deploy. El precio va en null a propósito.
# Production keeps the migration rows; this is only so a local database without
# that migration can still answer entitlements.
DEMO_PLANS = [
    {
        "code": "free",
        "name": "Gratis",
        "description": ("Ruta básica completa, cupo mensual de evaluaciones y lectura del foro."),
        "monthly_evaluations": 10,
        "allowed_levels": ["beginner"],
        "can_issue_certificates": False,
        "can_post_in_forum": False,
        "price_cents": 0,
        "is_default": True,
    },
    {
        "code": "pro",
        "name": "Completo",
        "description": (
            "Todas las rutas, cupo amplio de evaluaciones, certificado con código "
            "de verificación y participación en el foro."
        ),
        "monthly_evaluations": 200,
        "allowed_levels": ["beginner", "intermediate", "expert"],
        "can_issue_certificates": True,
        "can_post_in_forum": True,
        # Sin precio: mostrar uno que nadie acordó es peor que no mostrarlo.
        "price_cents": None,
        "is_default": False,
    },
]


async def _ensure_user(
    users: SqlAlchemyUserRepository,
    *,
    email: str,
    full_name: str,
    role: Role,
    password_hash: str,
) -> AuthUser:
    existing = await users.get_by_email(Email(email))
    if existing is None:
        user = AuthUser.register(
            email=Email(email),
            full_name=full_name,
            password_hash=password_hash,
            role=role,
            created_at=datetime.now(UTC),
        )
        # register() siempre arranca como student; fijamos el rol pedido.
        user.role = role
        await users.add(user)
        return user

    existing.full_name = full_name
    existing.password_hash = password_hash
    existing.role = role
    await users.update(existing)
    return existing


async def _ensure_python_enrollment(database: Database, student: AuthUser) -> None:
    async with database.session() as session:
        course = (
            await session.execute(
                select(CourseModel).where(
                    (CourseModel.slug == PYTHON_COURSE_SLUG) | (CourseModel.id == PYTHON_COURSE_ID)
                )
            )
        ).scalar_one_or_none()
        if course is None:
            return
        already = (
            await session.execute(
                select(EnrollmentModel).where(
                    EnrollmentModel.user_id == student.id,
                    EnrollmentModel.course_id == course.id,
                )
            )
        ).scalar_one_or_none()
        if already is not None:
            return
        session.add(
            EnrollmentModel(
                id=uuid4(),
                user_id=student.id,
                course_id=course.id,
                enrolled_at=datetime.now(UTC),
            )
        )


async def main() -> None:
    settings = get_settings()

    if settings.is_production:
        raise SystemExit("Refusing to seed demo data in production")

    if settings.database_url is None:
        raise SystemExit("ILIA_DATABASE_URL is not set")

    database = Database(settings)
    password_hash = Argon2PasswordHasher().hash(DEMO_PASSWORD)
    created: dict[str, AuthUser] = {}

    try:
        users = SqlAlchemyUserRepository(database)
        for row in DEMO_USERS:
            user = await _ensure_user(
                users,
                email=row["email"],
                full_name=row["full_name"],
                role=Role(row["role"]),
                password_hash=password_hash,
            )
            created[row["email"]] = user

        instructor = created[DEMO_INSTRUCTOR_EMAIL]

        # A cohort, so the enrollment flow has a real code to attribute against.
        async with database.session() as session:
            existing_cohort = await session.execute(
                select(CohortModel).where(CohortModel.code == DEMO_COHORT_CODE)
            )
            if existing_cohort.scalar_one_or_none() is None:
                session.add(
                    CohortModel(
                        id=uuid4(),
                        name="Charla Manta — septiembre 2026",
                        code=DEMO_COHORT_CODE,
                    )
                )

        count = await publish_catalog(database, instructor)
        await _ensure_python_enrollment(database, created["estudiante@ilia.demo"])

        async with database.session() as session:
            for plan in DEMO_PLANS:
                existing = (
                    await session.execute(select(PlanModel).where(PlanModel.code == plan["code"]))
                ).scalar_one_or_none()
                if existing is None:
                    session.add(PlanModel(id=uuid4(), **plan))
                    continue
                # Re-runs must overwrite “certificado descargable” left by older seeds.
                existing.description = str(plan["description"])
    finally:
        await database.dispose()

    print(f"Seeded {count} courses for {instructor.full_name}")
    print(f"Cohort code: {DEMO_COHORT_CODE}")
    print(f"Activities: {', '.join(a['title'] for a in TEACHER_ACTIVITIES)}")
    print(f"Plans: {', '.join(str(p['code']) for p in DEMO_PLANS)} (cupos [A confirmar])")
    print("Demo logins (local only):")
    for row in DEMO_USERS[:3]:
        print(f"  {row['role']:10}  {row['email']}  /  {DEMO_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
