from app.features.notifications.domain.achievements import ACHIEVEMENT_CATALOG


class TestAchievementCatalog:
    def test_keeps_progressive_ids_and_goals(self) -> None:
        by_id = {item.id: item.goal for item in ACHIEVEMENT_CATALOG}
        assert by_id["primer-paso"] == 1
        assert by_id["cinco-lecciones"] == 5
        assert by_id["diez-lecciones"] == 10
        assert by_id["primera-practica"] == 1
        assert by_id["tres-practicas"] == 3
        assert by_id["curso-terminado"] == 1
        assert by_id["dos-cursos"] == 2

    def test_earned_at_respects_counters(self) -> None:
        definition = next(item for item in ACHIEVEMENT_CATALOG if item.id == "diez-lecciones")
        assert definition.earned_at(lessons=9, practices=0, finished_courses=0) is False
        assert definition.earned_at(lessons=10, practices=0, finished_courses=0) is True
