import { describe, expect, it } from 'vitest';

import { deriveAchievements } from './achievements';

describe('deriveAchievements', () => {
  it('starts with every achievement locked and an honest zero progress', () => {
    expect(deriveAchievements([]).map(({ earned, progress }) => ({ earned, progress }))).toEqual([
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
      { earned: false, progress: 0 },
    ]);
  });

  it('unlocks achievements only from saved lessons, passed practices, and a finished course', () => {
    const achievements = deriveAchievements([
      { completedLessons: 3, passedActivityCount: 0, isFinished: false },
      { completedLessons: 2, passedActivityCount: 1, isFinished: true },
    ]);

    expect(achievements.map(({ id, earned, progress }) => ({ id, earned, progress }))).toEqual([
      { id: 'primer-paso', earned: true, progress: 1 },
      { id: 'cinco-lecciones', earned: true, progress: 5 },
      { id: 'primera-practica', earned: true, progress: 1 },
      { id: 'curso-terminado', earned: true, progress: 1 },
    ]);
  });
});
