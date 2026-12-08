import { describe, expect, it } from 'vitest';

import { deriveAchievements, summarizeProgress } from './achievements';

describe('deriveAchievements', () => {
  it('starts with every achievement locked and an honest zero progress', () => {
    expect(deriveAchievements([]).map(({ earned, progress }) => ({ earned, progress }))).toEqual([
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
    ]);
  });

  it('unlocks achievements only from saved lessons, passed practices, and finished courses', () => {
    const achievements = deriveAchievements([
      { completedLessons: 3, passedActivityCount: 0, isFinished: false },
      { completedLessons: 2, passedActivityCount: 1, isFinished: true },
    ]);

    expect(achievements.map(({ id, earned, progress }) => ({ id, earned, progress }))).toEqual([
      { id: 'primer-paso', earned: true, progress: 1 },
      { id: 'cinco-lecciones', earned: true, progress: 5 },
      { id: 'diez-lecciones', earned: false, progress: 5 },
      { id: 'primera-practica', earned: true, progress: 1 },
      { id: 'tres-practicas', earned: false, progress: 1 },
      { id: 'curso-terminado', earned: true, progress: 1 },
      { id: 'dos-cursos', earned: false, progress: 1 },
    ]);
  });

  it('summarizes progress for the server sync payload', () => {
    expect(
      summarizeProgress([
        { completedLessons: 4, passedActivityCount: 2, isFinished: false },
        { completedLessons: 1, passedActivityCount: 0, isFinished: true },
      ]),
    ).toEqual({
      completedLessons: 5,
      passedActivities: 2,
      finishedCourses: 1,
    });
  });
});