export interface CodeModuleDestination {
  courseId?: string;
  createTask?: boolean;
}

/** Fixed internal destinations only: never accepts a redirect URL. */
export function codeModulePath(destination: CodeModuleDestination = {}): string {
  const { courseId, createTask = false } = destination;
  if (!courseId) {
    if (createTask) throw new Error('Selecciona primero un curso.');
    return '/modulo';
  }
  if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(courseId)) {
    throw new Error('El curso seleccionado no es válido.');
  }
  return createTask
    ? `/instructor/tareas/nueva?curso=${encodeURIComponent(courseId)}`
    : `/modulo/cursos/${encodeURIComponent(courseId)}`;
}
