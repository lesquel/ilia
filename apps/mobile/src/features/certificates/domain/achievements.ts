/** Progress credentials derived from saved server progress, never issued as certificates. */
export interface AchievementSource {
  completedLessons: number;
  passedActivityCount: number;
  isFinished: boolean;
}

export type AchievementId =
  | 'primer-paso'
  | 'cinco-lecciones'
  | 'diez-lecciones'
  | 'primera-practica'
  | 'tres-practicas'
  | 'curso-terminado'
  | 'dos-cursos';

export interface Achievement {
  id: AchievementId;
  title: string;
  criterion: string;
  progress: number;
  goal: number;
  earned: boolean;
}

export function summarizeProgress(courses: readonly AchievementSource[]): {
  completedLessons: number;
  passedActivities: number;
  finishedCourses: number;
} {
  const completedLessons = courses.reduce((total, course) => total + course.completedLessons, 0);
  const passedActivities = courses.reduce(
    (total, course) => total + course.passedActivityCount,
    0,
  );
  const finishedCourses = courses.filter((course) => course.isFinished).length;
  return { completedLessons, passedActivities, finishedCourses };
}

export function deriveAchievements(courses: readonly AchievementSource[]): Achievement[] {
  const { completedLessons: lessons, passedActivities: practices, finishedCourses: finished } =
    summarizeProgress(courses);

  const definitions: Omit<Achievement, 'earned'>[] = [
    { id: 'primer-paso', title: 'Primer paso', criterion: 'Completa tu primera lección', progress: Math.min(lessons, 1), goal: 1 },
    { id: 'cinco-lecciones', title: 'En marcha', criterion: 'Completa 5 lecciones', progress: Math.min(lessons, 5), goal: 5 },
    { id: 'diez-lecciones', title: 'Ritmo sostenido', criterion: 'Completa 10 lecciones', progress: Math.min(lessons, 10), goal: 10 },
    { id: 'primera-practica', title: 'Llevado a la práctica', criterion: 'Aprueba tu primera actividad', progress: Math.min(practices, 1), goal: 1 },
    { id: 'tres-practicas', title: 'En la práctica', criterion: 'Aprueba 3 actividades', progress: Math.min(practices, 3), goal: 3 },
    { id: 'curso-terminado', title: 'Ruta completa', criterion: 'Termina un curso y sus prácticas', progress: Math.min(finished, 1), goal: 1 },
    { id: 'dos-cursos', title: 'Dos rutas', criterion: 'Termina 2 cursos', progress: Math.min(finished, 2), goal: 2 },
  ];

  return definitions.map((achievement) => ({
    ...achievement,
    earned: achievement.progress >= achievement.goal,
  }));
}