import type { CourseSummary } from '@/features/catalog/domain/entities';

/** Soft UI categories — no new Postgres taxonomy. */
export const COURSE_CATEGORIES = ['programacion', 'ia'] as const;
export type CourseCategory = (typeof COURSE_CATEGORIES)[number];

export const COURSE_CATEGORY_LABELS: Record<CourseCategory, string> = {
  programacion: 'Programación',
  ia: 'IA para docentes',
};

/** Curso demo de código enlazado al módulo Laravel. */
export const PYTHON_CODE_COURSE_ID = '58a39533-f607-4a36-8f5f-9b089169d3c7';

/** Ruta in-app que hace el handoff SSO al laboratorio de Victor. */
export const CODE_MODULE_APP_HREF = '/codigo';

export function isPythonCodeCourse(
  course: Pick<CourseSummary, 'id' | 'slug'> | { id?: string; slug: string },
): boolean {
  const slug = course.slug.toLowerCase();
  return course.id === PYTHON_CODE_COURSE_ID || slug.includes('python');
}

/** Práctica del temario: módulo Victor en cursos Python; lab de prompts en el resto. */
export function practiceHref(
  course: Pick<CourseSummary, 'id' | 'slug'> | { id?: string; slug: string },
  activityId: string,
): string {
  return isPythonCodeCourse(course) ? CODE_MODULE_APP_HREF : `/lab/${activityId}`;
}

export function courseCategory(course: Pick<CourseSummary, 'id' | 'slug' | 'title'>): CourseCategory | 'otros' {
  const slug = course.slug.toLowerCase();
  const title = course.title.toLowerCase();
  if (
    isPythonCodeCourse(course)
    || title.includes('python')
    || title.includes('programación')
    || title.includes('programacion')
    || slug.includes('codigo')
    || title.includes('código')
  ) {
    return 'programacion';
  }
  if (
    slug.includes('ia')
    || slug.includes('gemini')
    || slug.includes('notebooklm')
    || slug.includes('prompt')
    || title.includes('ia ')
    || title.startsWith('ia')
    || title.includes('gemini')
    || title.includes('notebooklm')
    || title.includes('prompt')
  ) {
    return 'ia';
  }
  return 'otros';
}

export function matchesCourseCategory(
  course: Pick<CourseSummary, 'id' | 'slug' | 'title'>,
  category: CourseCategory | undefined,
): boolean {
  if (!category) return true;
  return courseCategory(course) === category;
}
