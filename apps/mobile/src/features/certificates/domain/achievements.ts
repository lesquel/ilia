/** Progress credentials derived from saved server progress, never issued as certificates. */
export interface AchievementSource {
  completedLessons: number;
  passedActivityCount: number;
  isFinished: boolean;
}

export interface Achievement {
  id: 'primer-paso' | 'cinco-lecciones' | 'primera-practica' | 'curso-terminado';
  title: string;
  criterion: string;
  progress: number;
  goal: number;
  earned: boolean;
}

export function deriveAchievements(courses: readonly AchievementSource[]): Achievement[] {
  const lessons = courses.reduce((total, course) => total + course.completedLessons, 0);
  const practices = courses.reduce((total, course) => total + course.passedActivityCount, 0);
  const finished = courses.filter((course) => course.isFinished).length;

  const definitions: Omit<Achievement, 'earned'>[] = [
    { id: 'primer-paso', title: 'Primer paso', criterion: 'Completa tu primera lección', progress: Math.min(lessons, 1), goal: 1 },
    { id: 'cinco-lecciones', title: 'En marcha', criterion: 'Completa 5 lecciones', progress: Math.min(lessons, 5), goal: 5 },
    { id: 'primera-practica', title: 'Llevado a la práctica', criterion: 'Aprueba tu primera actividad', progress: Math.min(practices, 1), goal: 1 },
    { id: 'curso-terminado', title: 'Ruta completa', criterion: 'Termina un curso y sus prácticas', progress: Math.min(finished, 1), goal: 1 },
  ];

  return definitions.map((achievement) => ({
    ...achievement,
    earned: achievement.progress >= achievement.goal,
  }));
}
