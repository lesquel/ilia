import { describe, expect, it } from 'vitest';

import {
  CODE_MODULE_APP_HREF,
  courseCategory,
  matchesCourseCategory,
  practiceHref,
} from './course-category';

describe('courseCategory', () => {
  it('marks the Python demo course as Programación', () => {
    expect(
      courseCategory({
        id: '58a39533-f607-4a36-8f5f-9b089169d3c7',
        slug: 'python-para-docentes-demo',
        title: 'Python para practicar en clase',
      }),
    ).toBe('programacion');
  });

  it('sends Python practice to the code-module handoff', () => {
    expect(
      practiceHref(
        { id: '58a39533-f607-4a36-8f5f-9b089169d3c7', slug: 'python-para-docentes-demo' },
        'act-1',
      ),
    ).toBe(CODE_MODULE_APP_HREF);
    expect(practiceHref({ id: 'x', slug: 'prompting-para-docentes' }, 'act-1')).toBe('/lab/act-1');
  });

  it('marks IA courses by slug or title', () => {
    expect(
      courseCategory({
        id: '1',
        slug: 'introduccion-ia-docentes',
        title: 'Introducción a la IA',
      }),
    ).toBe('ia');
  });

  it('filters by category', () => {
    const course = {
      id: '1',
      slug: 'python-demo',
      title: 'Python',
    };
    expect(matchesCourseCategory(course, undefined)).toBe(true);
    expect(matchesCourseCategory(course, 'programacion')).toBe(true);
    expect(matchesCourseCategory(course, 'ia')).toBe(false);
  });
});
