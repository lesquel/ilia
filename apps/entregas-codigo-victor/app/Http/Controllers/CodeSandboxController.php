<?php

namespace App\Http\Controllers;

use App\Services\AiRisk\RubricAssistant;
use App\Services\AiRisk\WatermarkScanner;
use App\Services\AmbitoEjercicios;
use App\Services\Runner\SubmissionPipeline;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use ZipArchive;

class CodeSandboxController extends Controller
{
    public function upload(Request $request, int $id, WatermarkScanner $scanner): JsonResponse
    {
        abort_unless($request->user()->role === 'student', 403);
        $exercise = AmbitoEjercicios::query($request->user())->where('exercises.id', $id)->first();
        abort_unless($exercise, 404);

        $data = $request->validate([
            'file' => [
                'required',
                'file',
                'max:512',
                'extensions:txt,py,js,php,zip',
            ],
        ]);

        /** @var \Illuminate\Http\UploadedFile $file */
        $file = $data['file'];
        $extracted = $this->readSourceFile($file, (string) $exercise->language);
        if ($extracted['error'] !== null) {
            return response()->json(['message' => $extracted['error']], 422);
        }

        $code = mb_substr($extracted['code'], 0, 10000);
        $marks = DB::table('exercise_watermarks')
            ->where('exercise_id', $exercise->id)
            ->where('active', true)
            ->get(['kind', 'payload'])
            ->map(fn ($row) => ['kind' => $row->kind, 'payload' => $row->payload])
            ->all();

        $history = [['kind' => 'paste', 'code' => $code, 'pasted_chars' => mb_strlen($code)]];
        $hits = $scanner->scan($code, (string) $exercise->language, $history, $marks);
        $labels = [
            'watermark_canary_hit' => 'El archivo conserva una marca del enunciado (canario).',
            'watermark_tool_artifact' => 'Hay restos típicos de un chat o generador de IA.',
            'watermark_external' => 'Un detector externo marcó el texto.',
        ];
        $reasons = [];
        foreach ($hits as $hit) {
            $reasons[] = $labels[$hit['code']] ?? 'Señal de riesgo al escanear el archivo.';
        }

        return response()->json([
            'data' => [
                'filename' => $extracted['filename'],
                'code' => $code,
                'bytes' => strlen($code),
                'signals' => array_values(array_unique($reasons)),
                'canary_hit' => collect($hits)->contains(fn ($hit) => ($hit['code'] ?? '') === 'watermark_canary_hit'),
            ],
        ]);
    }

    public function run(Request $request, int $id, SubmissionPipeline $pipeline): JsonResponse
    {
        abort_unless($request->user()->role === 'student', 403);
        $exercise = AmbitoEjercicios::query($request->user())->where('exercises.id', $id)->first();
        abort_unless($exercise, 404);
        $data = $request->validate([
            'code' => ['required', 'string', 'max:10000'],
            'language' => ['required', 'in:python,javascript,php'],
        ]);
        if ($data['language'] !== $exercise->language) {
            return response()->json(['error' => 'language_mismatch', 'message' => 'Usa el lenguaje de la tarea.'], 422);
        }
        $full = $pipeline->run($exercise, $request->user()->id, $data['code'], null, false);
        if ($full['error'] === 'run_quota_exceeded') {
            return response()->json(['error' => 'run_quota_exceeded', 'message' => 'Llegaste al cupo de ejecuciones de hoy.'], 429);
        }
        $result = $full['result'];
        if (($result['error'] ?? null) === 'language_unsupported') {
            return response()->json(['error' => 'language_unsupported', 'message' => 'Este lenguaje no está disponible en el entorno de prueba.'], 400);
        }
        if (($result['error'] ?? null) === 'runtime_missing') {
            return response()->json([
                'error' => 'runtime_missing',
                'message' => 'No hay intérprete para ejecutar este lenguaje en el servidor. Avisa al equipo o usa el runner Docker.',
            ], 503);
        }
        if (($result['status'] ?? '') === 'error') {
            return response()->json([
                'error' => $result['error'] ?? 'run_failed',
                'message' => 'No se pudo ejecutar el código. Revisa la sintaxis o prueba de nuevo.',
                'data' => $result,
            ], 502);
        }

        return response()->json(['data' => $result]);
    }

    public function explain(Request $request, int $id): JsonResponse
    {
        abort_unless($request->user()->role === 'student', 403);
        $owns = DB::table('submissions')->where('id', $id)->where('student_id', $request->user()->id)->exists();
        abort_unless($owns, 404);
        $data = $request->validate([
            'body' => ['required', 'string', 'min:10', 'max:1000'],
        ], [
            'body.min' => 'Escribe al menos 10 caracteres explicando qué hace tu solución.',
            'body.required' => 'Escribe una explicación antes de guardar.',
        ]);

        DB::table('submission_explanations')->insert([
            'submission_id' => $id, 'body' => $data['body'], 'created_at' => now(),
        ]);

        return response()->json(['data' => ['saved' => true]], 201);
    }

    public function label(Request $request, int $id): JsonResponse
    {
        abort_unless($request->user()->role === 'instructor', 403);
        abort_unless($this->ownsReview($request, $id), 404);
        $data = $request->validate([
            'agrees' => ['required', 'boolean'],
            'note' => ['nullable', 'string', 'max:500'],
        ]);
        DB::table('submission_ai_labels')->insert([
            'submission_id' => $id,
            'agrees' => $data['agrees'],
            'note' => $data['note'] ?? null,
            'actor_id' => $request->user()->id,
            'created_at' => now(),
        ]);

        return response()->json(['data' => ['saved' => true]], 201);
    }

    public function assist(Request $request, int $id, RubricAssistant $assistant): JsonResponse
    {
        abort_unless($request->user()->role === 'instructor', 403);
        abort_unless($this->ownsReview($request, $id), 404);
        $assessment = DB::table('submission_ai_assessments')->where('submission_id', $id)->latest('id')->first();
        $signals = $assessment ? json_decode($assessment->signals, true) : [];
        $run = DB::table('submission_runs')->where('submission_id', $id)->latest('id')->first();
        $suggestion = $assistant->suggest(
            ['band' => $assessment->band ?? 'low', 'signals' => $signals],
            $run ? $run->failed === 0 && $run->passed > 0 : false,
        );

        return response()->json(['data' => $suggestion]);
    }

    public function override(Request $request, int $id): JsonResponse
    {
        abort_unless($request->user()->role === 'instructor', 403);
        abort_unless($this->ownsReview($request, $id), 404);
        $data = $request->validate([
            'band' => ['required', 'in:low,medium,high'],
            'note' => ['required', 'string', 'min:5', 'max:500'],
        ]);
        DB::table('submission_ai_overrides')->insert([
            'submission_id' => $id,
            'band' => $data['band'],
            'note' => $data['note'],
            'actor_id' => $request->user()->id,
            'created_at' => now(),
        ]);

        return response()->json(['data' => ['saved' => true]], 201);
    }

    /** Nota del instructor sobre la entrega de código: solo 2, 3, 4 o 5. */
    public function grade(Request $request, int $id): JsonResponse
    {
        abort_unless($request->user()->role === 'instructor', 403);
        abort_unless($this->ownsReview($request, $id), 404);
        $data = $request->validate([
            'score' => ['required', 'integer', 'min:2', 'max:5'],
            'decision' => ['required', 'in:approved,revise'],
            'note' => ['nullable', 'string', 'max:500'],
        ], [
            'score.min' => 'La nota mínima es 2.',
            'score.max' => 'La nota máxima es 5.',
        ]);

        $submission = DB::table('submissions')->where('id', $id)->first();
        DB::table('submission_grades')->updateOrInsert(
            ['submission_id' => $id],
            [
                'score' => $data['score'],
                'decision' => $data['decision'],
                'note' => $data['note'] ?? null,
                'grader_id' => $request->user()->id,
                'created_at' => now(),
            ],
        );

        $student = DB::table('users')->where('id', $submission->student_id)->first();
        $exerciseTitle = DB::table('exercises')->where('id', $submission->exercise_id)->value('title');
        $attemptsUsed = (int) DB::table('submissions')
            ->where('exercise_id', $submission->exercise_id)
            ->where('student_id', $submission->student_id)
            ->count();
        $exercise = DB::table('exercises')->find($submission->exercise_id);
        $attemptsLeft = max(0, app(\App\Services\IntentosTarea::class)->limite($exercise) - $attemptsUsed);

        if ($data['decision'] === 'revise') {
            $title = 'Debes corregir tu entrega';
            $body = $attemptsLeft > 0
                ? "«{$exerciseTitle}»: nota {$data['score']}/5. Corrige o sube de nuevo (te quedan {$attemptsLeft} intento".($attemptsLeft === 1 ? '' : 's').').'
                : "«{$exerciseTitle}»: nota {$data['score']}/5. Ya no quedan intentos.";
            $kind = 'grade_revise';
        } else {
            $title = 'Tu entrega fue aprobada';
            $body = "«{$exerciseTitle}»: nota {$data['score']}/5.";
            $kind = 'grade_approved';
        }
        if (! empty($data['note'])) {
            $body .= ' Comentario: '.$data['note'];
        }

        DB::table('practice_notifications')->insert([
            'user_id' => $submission->student_id,
            'exercise_id' => $submission->exercise_id,
            'submission_id' => $id,
            'kind' => $kind,
            'title' => $title,
            'body' => mb_substr($body, 0, 500),
            'read_at' => null,
            'created_at' => now(),
        ]);

        $iliaNotified = false;
        if (! empty($student?->ilia_user_id)) {
            $iliaNotified = app(\App\Services\IdentidadIlia::class)->notificar(
                (string) $student->ilia_user_id,
                $title,
                mb_substr($body, 0, 500),
                [
                    'source' => 'code_module',
                    'kind' => $kind,
                    'exercise_id' => (int) $submission->exercise_id,
                    'submission_id' => (int) $id,
                    'decision' => $data['decision'],
                    'score' => (int) $data['score'],
                ],
            );
        }

        return response()->json([
            'data' => [
                'saved' => true,
                'score' => (int) $data['score'],
                'decision' => $data['decision'],
                'student_notified' => true,
                'ilia_notified' => $iliaNotified,
                'student_name' => $student->name ?? null,
                'attempts_left' => $attemptsLeft,
            ],
        ], 201);
    }

    public function metrics(Request $request): JsonResponse
    {
        abort_unless($request->user()->role === 'instructor', 403);
        $bands = DB::table('submission_ai_assessments')
            ->join('submissions', 'submissions.id', '=', 'submission_ai_assessments.submission_id')
            ->join('exercises', 'exercises.id', '=', 'submissions.exercise_id')
            ->where('exercises.instructor_id', $request->user()->id)
            ->selectRaw('band, count(*) as total')
            ->groupBy('band')
            ->pluck('total', 'band');
        $runs = DB::table('submission_runs')
            ->join('exercises', 'exercises.id', '=', 'submission_runs.exercise_id')
            ->where('exercises.instructor_id', $request->user()->id)
            ->selectRaw('count(*) as runs, sum(case when timed_out then 1 else 0 end) as timeouts')
            ->first();

        return response()->json(['data' => [
            'bands' => $bands,
            'runs' => (int) ($runs->runs ?? 0),
            'timeouts' => (int) ($runs->timeouts ?? 0),
        ]]);
    }

    private function ownsReview(Request $request, int $id): bool
    {
        return DB::table('submissions')
            ->join('exercises', 'exercises.id', '=', 'submissions.exercise_id')
            ->where('submissions.id', $id)
            ->where('exercises.instructor_id', $request->user()->id)
            ->exists();
    }

    /** @return array{code:string, filename:string, error:?string} */
    private function readSourceFile(\Illuminate\Http\UploadedFile $file, string $language): array
    {
        $name = $file->getClientOriginalName() ?: 'archivo';
        $ext = strtolower($file->getClientOriginalExtension() ?: '');
        $preferred = match ($language) {
            'python' => ['py', 'txt'],
            'javascript' => ['js', 'txt'],
            'php' => ['php', 'txt'],
            default => ['txt'],
        };

        if ($ext === 'zip') {
            if (! class_exists(ZipArchive::class)) {
                return ['code' => '', 'filename' => $name, 'error' => 'Este servidor no puede abrir ZIP. Sube el .'.$preferred[0].' directamente.'];
            }
            $zip = new ZipArchive;
            $path = $file->getRealPath();
            if ($path === false || $zip->open($path) !== true) {
                return ['code' => '', 'filename' => $name, 'error' => 'No se pudo abrir el ZIP.'];
            }
            $chosen = null;
            for ($i = 0; $i < $zip->numFiles; $i++) {
                $entry = $zip->getNameIndex($i);
                if ($entry === false || str_ends_with($entry, '/')) {
                    continue;
                }
                $base = basename($entry);
                if (str_starts_with($base, '.')) {
                    continue;
                }
                $entryExt = strtolower(pathinfo($base, PATHINFO_EXTENSION));
                if (in_array($entryExt, $preferred, true) || in_array($entryExt, ['py', 'js', 'php', 'txt'], true)) {
                    $chosen = $entry;
                    if (in_array($entryExt, $preferred, true)) {
                        break;
                    }
                }
            }
            if ($chosen === null) {
                $zip->close();

                return ['code' => '', 'filename' => $name, 'error' => 'El ZIP no trae un archivo de código (.'.implode(', .', $preferred).').'];
            }
            $raw = $zip->getFromName($chosen);
            $zip->close();
            if ($raw === false) {
                return ['code' => '', 'filename' => $name, 'error' => 'No se pudo leer el archivo dentro del ZIP.'];
            }

            return ['code' => $this->normalizeUpload((string) $raw), 'filename' => basename($chosen), 'error' => null];
        }

        if (! in_array($ext, ['py', 'js', 'php', 'txt'], true)) {
            return ['code' => '', 'filename' => $name, 'error' => 'Formato no permitido. Usa .py, .js, .php, .txt o .zip.'];
        }

        $raw = @file_get_contents($file->getRealPath() ?: '');
        if ($raw === false || $raw === '') {
            return ['code' => '', 'filename' => $name, 'error' => 'El archivo está vacío o no se pudo leer.'];
        }

        return ['code' => $this->normalizeUpload($raw), 'filename' => $name, 'error' => null];
    }

    private function normalizeUpload(string $raw): string
    {
        if (str_starts_with($raw, "\xEF\xBB\xBF")) {
            $raw = substr($raw, 3);
        }

        return str_replace("\r\n", "\n", $raw);
    }
}
