"""The production catalog seed is the real courses, not throwaway demo data.

`seed_demo` still exists for a local instructor login and a cohort code. The
target environment loads courses with `seed_catalog`, which must not invent a
password and must not refuse production — a fresh compose has no courses until
this runs.
"""

import inspect
from pathlib import Path
from uuid import UUID

from app.content.teacher_catalog import TEACHER_COURSES
from scripts.seed_catalog import (
    CANONICAL_RUBRIC_ID,
    CANONICAL_RUBRIC_NAME,
    CANONICAL_SLUGS,
    CATALOG_COURSES,
    CATALOG_DIMENSIONS,
)

EXPECTED_SLUGS = (
    "introduccion-ia-docentes",
    "ia-para-docentes",
    "prompting-para-docentes",
    "notebooklm-en-el-aula",
    "evaluacion-asistida-por-ia",
    "gemini-paso-a-paso",
    "notebooklm-paso-a-paso",
    "prueba-corta-en-forms",
    "lamina-en-canva",
    "python-para-docentes-demo",
)


def test_catalog_seed_path_publishes_the_canonical_slugs() -> None:
    assert CANONICAL_SLUGS == EXPECTED_SLUGS
    assert [course["slug"] for course in CATALOG_COURSES] == list(EXPECTED_SLUGS)


def test_catalog_seed_loads_teacher_catalog_not_a_copy() -> None:
    assert CATALOG_COURSES is TEACHER_COURSES


def test_catalog_seed_does_not_refuse_production() -> None:
    source = inspect.getsource(__import__("scripts.seed_catalog", fromlist=["run"]).run)
    assert "is_production" not in source
    assert "Refusing" not in source


def test_catalog_seed_has_no_demo_password() -> None:
    source = (
        Path(__file__)
        .resolve()
        .parents[1]
        .joinpath("scripts", "seed_catalog.py")
        .read_text(encoding="utf-8")
    )
    assert "una-clave-larga" not in source
    assert "eduardo@manta.gob.ec" not in source


def test_demo_seed_still_refuses_production() -> None:
    from scripts.seed_demo import main as seed_demo_main

    source = inspect.getsource(seed_demo_main)
    assert "is_production" in source
    assert "Refusing to seed demo data in production" in source


def test_demo_seed_exposes_admin_instructor_and_student() -> None:
    from scripts.seed_demo import DEMO_PASSWORD, DEMO_USERS

    by_role = {row["role"]: row["email"] for row in DEMO_USERS[:3]}
    assert by_role == {
        "admin": "admin@ilia.demo",
        "instructor": "instructor@ilia.demo",
        "student": "estudiante@ilia.demo",
    }
    assert DEMO_PASSWORD == "una-clave-larga"
    assert len(DEMO_PASSWORD) >= 12


def test_canonical_rubric_has_a_stable_identity() -> None:
    assert isinstance(CANONICAL_RUBRIC_ID, UUID)
    assert CANONICAL_RUBRIC_NAME == "Rúbrica base de prompting"
    keys = [row[0] for row in CATALOG_DIMENSIONS]
    assert keys == list(dict.fromkeys(keys))
    assert "deterministic" in keys


def test_demo_plan_copy_does_not_promise_a_download() -> None:
    from scripts.seed_demo import DEMO_PLANS

    banned = ("descargable", "descarga", "pdf")
    for plan in DEMO_PLANS:
        description = str(plan["description"]).lower()
        for word in banned:
            assert word not in description, plan["code"]
    pro = next(plan for plan in DEMO_PLANS if plan["code"] == "pro")
    assert "código" in str(pro["description"]).lower()
    assert "verific" in str(pro["description"]).lower()


def test_catalog_seed_does_not_take_the_first_rubric_in_the_database() -> None:
    source = (
        Path(__file__)
        .resolve()
        .parents[1]
        .joinpath("scripts", "seed_catalog.py")
        .read_text(encoding="utf-8")
    )
    assert "select(RubricModel).limit(1)" not in source
    assert "CANONICAL_RUBRIC_ID" in source
    assert "CANONICAL_RUBRIC_NAME" in source


def test_reseed_keeps_resource_ref_already_on_a_lesson() -> None:
    from types import SimpleNamespace

    from scripts.seed_catalog import _sync_modules

    attached = SimpleNamespace(
        position=1,
        title="t",
        kind="video",
        duration_seconds=1,
        body="b",
        resource_ref="lessons/abc/uploaded.mp4",
    )
    empty = SimpleNamespace(
        position=2, title="t", kind="video", duration_seconds=1, body="b", resource_ref=None
    )
    module = SimpleNamespace(position=1, title="m", lessons=[attached, empty])
    course = SimpleNamespace(modules=[module])

    _sync_modules(
        course,  # type: ignore[arg-type]
        [
            (
                "m",
                [
                    ("t", "video", 2, "b2", "cursos/x/a.mp4"),
                    ("t", "video", 2, "b2", "cursos/x/b.mp4"),
                ],
            )
        ],
    )

    assert attached.resource_ref == "lessons/abc/uploaded.mp4"
    assert empty.resource_ref == "cursos/x/b.mp4"
