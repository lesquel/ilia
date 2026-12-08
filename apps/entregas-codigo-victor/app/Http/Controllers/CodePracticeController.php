<?php

namespace App\Http\Controllers;

use App\Data\CodeSubmission;
use App\Services\AmbitoEjercicios;
use App\Services\Agenda\FlujoAgenda;
use App\Services\Agenda\LineaTiempo;
use App\Services\CursosIlia;
use App\Services\CursosEjercicios;
use Carbon\CarbonImmutable;
use App\Http\Requests\StoreCodeSubmission;
use App\Services\Runner\SubmissionPipeline;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\DB;

class CodePracticeController extends Controller
{
    public function csrf(): JsonResponse
    {
        return response()->json(['token' => csrf_token()])->header('Cache-Control', 'no-store');
    }

    public function login(Request $request): JsonResponse
    {
        abort_unless(config('ilia.practice_enabled'), 404);
        $credentials = $request->validate([
            'email' => ['required', 'email', 'max:254'],
            'password' => ['required', 'string', 'max:128'],
        ]);

        if (! Auth::attempt($credentials + ['ilia_user_id' => null])) {
            return response()->json(['message' => 'El correo o la contraseña del módulo son incorrectos.'], 422);
        }

        $request->session()->forget('ilia_identity');
        $request->session()->regenerate();

        return response()->json(['role' => $request->user()->role])->header('Cache-Control', 'no-store');
    }

    public function practiceForm()
    {
        abort_unless(config('ilia.practice_enabled'), 404);

        return view('practice-login');
    }

    public function practiceLogin(Request $request)
    {
        $response = $this->login($request);
        if ($response->getStatusCode() !== 200) {
            return back()->withErrors(['email' => 'El correo o la contraseña de práctica son incorrectos.']);
        }

        return redirect()->route('module.dashboard');
    }

    public function logout(Request $request)
    {
        Auth::logout();
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect()->away(rtrim(config('practica.ilia_origin'), '/').'/login');
    }

    public function dashboard(Request $request)
    {
        $user = $request->user();
        $exercises = $this->tareasVisibles($request);
        $reference = $this->referenciaSinFiltros($request, $exercises);
        $courses = app(CursosEjercicios::class)->agrupar($exercises, $reference);
        if ($user->role === 'instructor' && $user->ilia_user_id) {
            $courses = app(CursosEjercicios::class)->incluirCursos($courses, app(CursosIlia::class)->listar($request));
        }
        $notifications = collect();
        if ($user->role === 'student') {
            $notifications = DB::table('practice_notifications')
                ->where('user_id', $user->id)
                ->orderByDesc('id')
                ->limit(8)
                ->get();
        }

        return view($user->role === 'student' ? 'student-home' : 'instructor', [
            'studentName' => $user->name, 'instructorName' => $user->name,
            'exercises' => $exercises, 'courses' => $courses,
            'notifications' => $notifications,
        ]);
    }

    public function course(Request $request, string $course)
    {
        $all = $this->referenciaSinFiltros($request, $this->tareasVisibles($request));
        $selected = app(CursosEjercicios::class)->agrupar($all)->firstWhere('key', $course);
        if (! $selected && $request->user()->role === 'instructor' && $request->user()->ilia_user_id) {
            $selected = app(CursosEjercicios::class)->incluirCursos(collect(), app(CursosIlia::class)->listar($request))
                ->firstWhere('key', $course);
        }
        abort_unless($selected, 404);
        $perPage = 20;
        $page = max(1, (int) $request->query('page', 1));
        $allTasks = $selected->tasks;
        $selected->tasks = $allTasks->forPage($page, $perPage)->values();
        $taskPages = new \Illuminate\Pagination\LengthAwarePaginator(
            $selected->tasks,
            $allTasks->count(),
            $perPage,
            $page,
            ['path' => $request->url(), 'query' => $request->query()],
        );

        return view('course-exercises', [
            'course' => $selected,
            'instructor' => $request->user()->role === 'instructor',
            'taskPages' => $taskPages,
        ]);
    }

    public function newExercise(Request $request)
    {
        abort_unless($request->user()->role === 'instructor', 403);
        $selectedCourse = $request->validate(['curso' => ['nullable', 'string', 'max:80']])['curso'] ?? '';
        if ($selectedCourse !== '' && $request->user()->ilia_user_id) {
            abort_unless(collect(app(CursosIlia::class)->listar($request))->contains('id', $selectedCourse), 404);
        }
        return view('task-create', compact('selectedCourse'));
    }

    private function referenciaSinFiltros(Request $request, $exercises)
    {
        if (! $request->filled('q') && (! $request->filled('estado') || $request->input('estado') === 'todos')) return $exercises;
        $plain = clone $request;
        $plain->query->remove('q');
        $plain->query->remove('estado');
        return $this->tareasVisibles($plain);
    }

    private function tareasVisibles(Request $request)
    {
        $user = $request->user();
        $query = AmbitoEjercicios::query($user)->select('exercises.*')->orderBy('exercises.id');
        $submissionCount = DB::table('submissions')
            ->selectRaw('count(*)')
            ->whereColumn('submissions.exercise_id', 'exercises.id');

        if ($user->role === 'student') {
            $submissionCount->where('student_id', $user->id);

            return app(LineaTiempo::class)->tareas($user, $request);
        }

        abort_unless($user->role === 'instructor', 403);

        return $query->where('instructor_id', $user->id)
                ->selectSub($submissionCount, 'submission_count')
                ->get();
    }

    public function instructorExercise(Request $request, int $id)
    {
        $user = $request->user();
        abort_unless($user->role === 'instructor', 403);

        $exercise = DB::table('exercises')->where('instructor_id', $user->id)->find($id);
        abort_unless($exercise, 404);

        $filters = $request->validate([
            'q' => ['nullable', 'string', 'max:120'],
            'student' => ['nullable', 'integer', 'min:1'],
        ]);
        $q = trim($filters['q'] ?? '');
        $studentId = isset($filters['student']) ? (int) $filters['student'] : null;
        $students = DB::table('submissions')->join('users', 'users.id', '=', 'submissions.student_id')
            ->where('submissions.exercise_id', $exercise->id)
            ->when($q !== '', fn ($query) => $query->where(function ($search) use ($q) {
                $search->where('users.name', 'like', '%'.$q.'%')
                    ->orWhere('users.ilia_email', 'like', '%'.$q.'%')
                    ->orWhere('users.email', 'like', '%'.$q.'%');
            }))
            ->select('users.id', 'users.name', 'users.email', 'users.ilia_email')
            ->selectRaw('COUNT(submissions.id) AS attempts_count, MAX(submissions.submitted_at) AS last_submitted_at')
            ->groupBy('users.id', 'users.name', 'users.email', 'users.ilia_email')
            ->orderBy('users.name')->orderBy('users.id')->paginate(12, ['*'], 'students_page')->withQueryString();
        $selectedStudent = null;
        $submissions = collect();
        if ($studentId !== null) {
            $selectedStudent = DB::table('users')->where('id', $studentId)
                ->whereExists(fn ($query) => $query->selectRaw('1')->from('submissions')
                    ->whereColumn('submissions.student_id', 'users.id')->where('exercise_id', $exercise->id))->first();
            abort_unless($selectedStudent, 404);
            $submissions = DB::table('submissions')
                ->join('users', 'users.id', '=', 'submissions.student_id')
                ->leftJoin('submission_grades', 'submission_grades.submission_id', '=', 'submissions.id')
                ->where('submissions.exercise_id', $exercise->id)->where('submissions.student_id', $studentId)
                ->select('submissions.id', 'submissions.attempt_number', 'submissions.submitted_at',
                    'users.name', 'users.email', 'users.ilia_email',
                    'submission_grades.score as grade_score', 'submission_grades.decision as grade_decision')
                ->selectSub(DB::table('submission_ai_assessments')->select('band')
                    ->whereColumn('submission_id', 'submissions.id')->orderByDesc('id')->limit(1), 'ai_band')
                ->orderBy('submissions.id')->paginate(10, ['*'], 'attempts_page')->withQueryString();
        }
        return view('instructor-exercise', compact('exercise', 'submissions', 'students', 'selectedStudent', 'q'));
    }

    public function exercise(Request $request, int $id)
    {
        abort_unless($request->user()->role === 'student', 403);
        $exercise = AmbitoEjercicios::query($request->user())->where('exercises.id', $id)->first();

        abort_unless($exercise, 404);
        DB::table('exercise_views')->updateOrInsert(
            ['user_id' => $request->user()->id, 'exercise_id' => $exercise->id],
            ['opened_at' => now()],
        );

        $all = $this->referenciaSinFiltros($request, $this->tareasVisibles($request));
        $course = app(CursosEjercicios::class)->agrupar($all)->firstWhere('key', app(CursosEjercicios::class)->clave($exercise));

        $state = app(\App\Services\IntentosTarea::class)->estado($exercise, (int) $request->user()->id);
        $attempts = DB::table('submissions')
            ->leftJoin('submission_grades', 'submission_grades.submission_id', '=', 'submissions.id')
            ->where('submissions.exercise_id', $exercise->id)->where('student_id', $request->user()->id)
            ->select('submissions.id', 'submissions.attempt_number', 'submissions.submitted_at',
                'submission_grades.score as grade_score', 'submission_grades.decision as grade_decision')
            ->orderBy('submissions.id')->paginate(10)->withQueryString();
        $startAttempt = $request->boolean('nuevo') && $state['can_submit'];

        DB::table('practice_notifications')
            ->where('user_id', $request->user()->id)
            ->where('exercise_id', $exercise->id)
            ->whereNull('read_at')
            ->update(['read_at' => now()]);

        return view('student', [
            'exercise' => $exercise,
            'hasPublicTests' => DB::table('exercise_tests')->where('exercise_id', $exercise->id)->where('visibility', 'public')->exists(),
            'course' => $course,
            'grade' => $state['grade'],
            'gradedSubmissionId' => $state['latest']?->id,
            'lastCode' => $state['latest']?->code,
            'attemptsUsed' => $state['used'], 'attemptsLeft' => $state['left'],
            'maxAttempts' => $state['max'], 'canResubmit' => $state['can_submit'],
            'awaitingReview' => $state['awaiting'],
            'attempts' => $attempts, 'startAttempt' => $startAttempt,
        ]);
    }

    public function studentAttempt(Request $request, int $id, int $submissionId)
    {
        abort_unless($request->user()->role === 'student', 403);
        $exercise = AmbitoEjercicios::query($request->user())->where('exercises.id', $id)->first();
        abort_unless($exercise, 404);
        $submission = DB::table('submissions')->where('id', $submissionId)
            ->where('exercise_id', $id)->where('student_id', $request->user()->id)->first();
        abort_unless($submission, 404);
        $attemptNumber = $submission->attempt_number ?? DB::table('submissions')->where('exercise_id', $id)
            ->where('student_id', $request->user()->id)->where('id', '<=', $submissionId)->count();
        $history = json_decode($submission->history, true, flags: JSON_THROW_ON_ERROR);
        $grade = DB::table('submission_grades')->where('submission_id', $submissionId)->first();
        return view('student-attempt', compact('exercise', 'submission', 'attemptNumber', 'history', 'grade'));
    }

    public function updateAttemptLimit(Request $request, int $id)
    {
        abort_unless($request->user()->role === 'instructor', 403);
        $data = $request->validate(['max_attempts' => ['required', 'integer', 'between:1,5']]);
        DB::transaction(function () use ($request, $id, $data) {
            if (DB::connection()->getDriverName() === 'sqlite') {
                DB::table('exercises')->where('id', $id)->where('instructor_id', $request->user()->id)
                    ->update(['max_attempts' => DB::raw('max_attempts')]);
            }
            $exercise = DB::table('exercises')->where('id', $id)->where('instructor_id', $request->user()->id)
                ->lockForUpdate()->first();
            abort_unless($exercise, 404);
            $most = DB::table('submissions')->where('exercise_id', $id)->selectRaw('COUNT(*) AS total')
                ->groupBy('student_id')->orderByDesc('total')->first();
            if ((int) ($most->total ?? 0) > (int) $data['max_attempts']) {
                throw \Illuminate\Validation\ValidationException::withMessages([
                    'max_attempts' => 'El limite no puede ser menor que los intentos ya realizados.',
                ]);
            }
            DB::table('exercises')->where('id', $id)->update(['max_attempts' => (int) $data['max_attempts']]);
        });
        return back()->with('success', 'Límite de intentos actualizado.');
    }

    public function createExercise(Request $request)
    {
        abort_unless($request->user()->role === 'instructor', 403);
        $data = $request->validate([
            'title' => ['required', 'string', 'max:150'],
            'instructions' => ['required', 'string', 'max:4000'],
            'language' => ['required', 'in:python,javascript,php'],
            'max_attempts' => ['sometimes', 'required', 'integer', 'between:1,5'],
            'starter_code' => ['nullable', 'string', 'max:10000'],
            'public_tests' => ['nullable', 'string', 'max:8000'],
            'hidden_tests' => ['nullable', 'string', 'max:8000'],
            'ai_policy' => ['nullable', 'in:declare_ok,discourage'],
            'ilia_course_id' => ['nullable', 'uuid'],
            'due_at' => ['nullable', 'date_format:Y-m-d\TH:i'],
            'agenda_form' => ['sometimes', 'boolean'],
        ]);

        $agenda = ! empty($data['agenda_form']) || ! empty($data['ilia_course_id']) || ! empty($data['due_at']);
        if ($request->user()->ilia_user_id && ! empty($data['agenda_form']) && empty($data['ilia_course_id'])) {
            throw \Illuminate\Validation\ValidationException::withMessages(['ilia_course_id' => 'Selecciona un curso oficial.']);
        }
        $course = null;
        if (! empty($data['ilia_course_id'])) {
            $course = collect(app(CursosIlia::class)->listar($request))->firstWhere('id', $data['ilia_course_id']);
            abort_unless($course, 403, 'No puedes crear tareas para este curso.');
        }
        unset($data['agenda_form']);
        $publicTests = $this->parseTests($data['public_tests'] ?? '', 'public');
        $hiddenTests = $this->parseTests($data['hidden_tests'] ?? '', 'hidden');
        unset($data['public_tests'], $data['hidden_tests']);
        $data['ai_policy'] = $data['ai_policy'] ?? 'declare_ok';
        $data['max_attempts'] = (int) ($data['max_attempts'] ?? 3);
        $data['time_limit_ms'] = 3000;
        $data['memory_mb'] = 64;
        $data['course_title'] = $course['title'] ?? null;
        $data['due_at'] = empty($data['due_at']) ? null : CarbonImmutable::createFromFormat(
            'Y-m-d\TH:i', $data['due_at'], config('agenda.timezone'))->utc()->format('Y-m-d H:i:s');
        $data['agenda_version'] = $agenda ? 1 : 0;
        DB::transaction(function () use ($request, $data, $agenda, $publicTests, $hiddenTests) {
            $id = DB::table('exercises')->insertGetId($data + ['instructor_id' => $request->user()->id]);
            $sort = 0;
            foreach ([...$publicTests, ...$hiddenTests] as $test) {
                DB::table('exercise_tests')->insert($test + ['exercise_id' => $id, 'sort' => $sort++]);
            }
            $token = 'ILIA-CANARY-'.substr(bin2hex(random_bytes(4)), 0, 8);
            DB::table('exercise_watermarks')->insert([
                'exercise_id' => $id, 'kind' => 'canary_token', 'payload' => $token, 'active' => true,
            ]);
            DB::table('exercises')->where('id', $id)->update([
                'instructions' => $data['instructions']."\n".'Ejemplo de referencia '.$token,
            ]);
            if ($agenda) app(FlujoAgenda::class)->registrar('tarea.publicada', $request->user(), DB::table('exercises')->find($id));
        });

        if ($request->input('form_context') === 'course-page') {
            $key = $data['ilia_course_id'] ?? 'sin-curso';
            return redirect()->route('module.course', ['course' => $key])->with('success', 'Tarea creada.');
        }
        return back()->with('success', 'Tarea creada.');
    }

    public function store(StoreCodeSubmission $request): JsonResponse
    {
        $submission = CodeSubmission::fromValidated($request->validated());
        $time = now();
        $exercise = DB::table('exercises')->find($submission->exerciseId);
        $pipeline = app(SubmissionPipeline::class);
        $id = DB::transaction(function () use ($request, $submission, $time) {
            // SQLite necesita una escritura inicial para serializar tambien dos POST simultaneos.
            if (DB::connection()->getDriverName() === 'sqlite') {
                DB::table('exercises')->where('id', $submission->exerciseId)
                    ->update(['max_attempts' => DB::raw('max_attempts')]);
            }
            $locked = DB::table('exercises')->where('id', $submission->exerciseId)->lockForUpdate()->first();
            abort_unless($locked, 404);
            $state = app(\App\Services\IntentosTarea::class)->comprobar($locked, (int) $request->user()->id);
            $id = DB::table('submissions')->insertGetId([
                'exercise_id' => $submission->exerciseId, 'student_id' => $request->user()->id,
                'attempt_number' => $state['used'] + 1,
                'code' => $submission->code,
                'history' => json_encode($submission->history, JSON_THROW_ON_ERROR),
                'ai_usage' => $submission->aiUsage, 'submitted_at' => $time,
            ]);
            app(FlujoAgenda::class)->registrar('entrega.registrada', $request->user(),
                DB::table('exercises')->find($submission->exerciseId), ['entrega_id' => $id]);
            return $id;
        });
        $full = $pipeline->run($exercise, $request->user()->id, $submission->code, $id, true);
        $run = $full['result'] ?? ['passed' => 0, 'failed' => 0, 'timed_out' => false, 'status' => 'error'];
        $assessment = $pipeline->assess(
            $id,
            $exercise,
            $submission->code,
            $submission->history,
            $submission->aiUsage,
            $request->user()->id,
            $time,
            [
                'passed' => $run['passed'] ?? $run['passed_count'] ?? 0,
                'failed' => $run['failed'] ?? 0,
                'timed_out' => $run['timed_out'] ?? false,
            ],
            $submission->enunciadoCopied,
        );

        $attemptsUsed = (int) DB::table('submissions')
            ->where('exercise_id', $submission->exerciseId)
            ->where('student_id', $request->user()->id)
            ->count();

        return response()->json(['data' => [
            'submission_id' => $id,
            'exercise_id' => $submission->exerciseId,
            'submitted_at' => $time->toISOString(),
            ...CodeSubmission::summary($submission->history),
            'run_summary' => $run,
            'ai_risk' => $pipeline->publicRisk($assessment),
            'attempts_used' => $attemptsUsed,
            'attempts_left' => max(0, app(\App\Services\IntentosTarea::class)->limite($exercise) - $attemptsUsed),
            'max_attempts' => app(\App\Services\IntentosTarea::class)->limite($exercise),
        ]], 201);
    }

    public function review(Request $request, int $id)
    {
        abort_unless($request->user()->role === 'instructor', 403);
        $submission = DB::table('submissions')
            ->join('exercises', 'exercises.id', '=', 'submissions.exercise_id')
            ->join('users', 'users.id', '=', 'submissions.student_id')
            ->where('submissions.id', $id)
            ->where('exercises.instructor_id', $request->user()->id)
            ->select(
                'submissions.*',
                'exercises.title',
                'users.name',
                'users.email',
                'users.ilia_email',
            )
            ->first();

        abort_unless($submission, 404);
        $history = json_decode($submission->history, true, flags: JSON_THROW_ON_ERROR);

        $assessment = DB::table('submission_ai_assessments')->where('submission_id', $id)->latest('id')->first();
        $signals = $assessment ? json_decode($assessment->signals, true) : [];
        $run = DB::table('submission_runs')->where('submission_id', $id)->orderByDesc('id')->first();
        $explanation = DB::table('submission_explanations')->where('submission_id', $id)->orderByDesc('id')->value('body');
        $grade = DB::table('submission_grades')->where('submission_id', $id)->first();
        $signalLabels = app(\App\Services\Runner\SubmissionPipeline::class)->publicRisk([
            'band' => $assessment->band ?? 'low',
            'signals' => $signals ?: [],
        ])['reasons'] ?? [];

        return view('review', [
            'submission' => $submission,
            'history' => $history,
            'summary' => CodeSubmission::summary($history),
            'assessment' => $assessment,
            'signals' => $signals,
            'signalLabels' => $signalLabels,
            'run' => $run,
            'explanation' => $explanation,
            'grade' => $grade,
            'publicTests' => DB::table('exercise_tests')->where('exercise_id', $submission->exercise_id)->where('visibility', 'public')->orderBy('sort')->get(),
        ]);
    }

    private function parseTests(string $raw, string $visibility): array
    {
        $tests = [];
        foreach (preg_split('/\r\n|\n|\r/', trim($raw)) ?: [] as $line) {
            if (! str_contains($line, '=>')) {
                continue;
            }
            [$stdin, $expected] = array_map('trim', explode('=>', $line, 2));
            $tests[] = [
                'name' => $visibility === 'hidden' ? 'caso oculto' : 'caso '.($tests === [] ? 1 : count($tests) + 1),
                'visibility' => $visibility,
                'stdin' => $stdin,
                'expected_stdout' => $expected,
                'weight' => 1,
            ];
        }

        return $tests;
    }
}
