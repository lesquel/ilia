"""Progressive achievement definitions (server mirror of the mobile catalog)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AchievementDefinition:
    id: str
    title: str
    criterion: str
    goal: int

    def earned_at(self, *, lessons: int, practices: int, finished_courses: int) -> bool:
        if self.id in ("primer-paso", "cinco-lecciones", "diez-lecciones"):
            return lessons >= self.goal
        if self.id in ("primera-practica", "tres-practicas"):
            return practices >= self.goal
        if self.id in ("curso-terminado", "dos-cursos"):
            return finished_courses >= self.goal
        return False


ACHIEVEMENT_CATALOG: tuple[AchievementDefinition, ...] = (
    AchievementDefinition("primer-paso", "Primer paso", "Completa tu primera lección", 1),
    AchievementDefinition("cinco-lecciones", "En marcha", "Completa 5 lecciones", 5),
    AchievementDefinition("diez-lecciones", "Ritmo sostenido", "Completa 10 lecciones", 10),
    AchievementDefinition(
        "primera-practica", "Llevado a la práctica", "Aprueba tu primera actividad", 1
    ),
    AchievementDefinition("tres-practicas", "En la práctica", "Aprueba 3 actividades", 3),
    AchievementDefinition(
        "curso-terminado", "Ruta completa", "Termina un curso y sus prácticas", 1
    ),
    AchievementDefinition("dos-cursos", "Dos rutas", "Termina 2 cursos", 2),
)


def definition_for(achievement_id: str) -> AchievementDefinition | None:
    return next((item for item in ACHIEVEMENT_CATALOG if item.id == achievement_id), None)
