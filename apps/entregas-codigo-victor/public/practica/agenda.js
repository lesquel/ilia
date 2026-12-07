(() => {
  const form = document.querySelector('[data-task-form]');
  if (!form) return;
  const select = form.querySelector('[data-courses-url]');
  const button = form.querySelector('[data-create-task]');
  const message = form.querySelector('[data-courses-message]');
  let loading = false;
  const loadCourses = async () => {
    if (!select || loading) return;
    loading = true;
    button.disabled = true;
    message.textContent = 'Buscando tus cursos…';
    try {
      const response = await fetch(select.dataset.coursesUrl, {
        credentials: 'same-origin', headers: { Accept: 'application/json' },
        signal: AbortSignal.timeout(10000),
      });
      if (!response.ok) throw new Error('No pudimos cargar los cursos. Revisa tu sesión y vuelve a intentar.');
      const body = await response.json();
      if (!Array.isArray(body.courses) || body.courses.some(course =>
        typeof course.id !== 'string' || typeof course.title !== 'string')) {
        throw new Error('No recibimos una lista válida de cursos.');
      }
      const chosen = select.value || select.dataset.selected || '';
      select.replaceChildren(new Option('Selecciona un curso', ''));
      for (const course of body.courses) select.add(new Option(course.title, course.id));
      select.value = chosen;
      message.textContent = body.courses.length ? '' : 'Todavía no tienes cursos disponibles para asignar tareas.';
      button.disabled = body.courses.length === 0;
    } catch (error) {
      select.replaceChildren(new Option('Cursos no disponibles', ''));
      message.textContent = error instanceof Error && error.name !== 'TypeError'
        ? error.message : 'No pudimos conectar con ILIA.';
    } finally { loading = false; }
  };
  form.querySelector('[data-retry-courses]')?.addEventListener('click', () => void loadCourses());
  form.addEventListener('submit', () => { button.disabled = true; });
  window.addEventListener('pageshow', () => {
    if (!loading && (!select || select.options.length > 1)) button.disabled = false;
  });
  if (select) void loadCourses();
})();
