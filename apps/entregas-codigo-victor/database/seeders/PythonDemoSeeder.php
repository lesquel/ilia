<?php

namespace Database\Seeders;

use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;

/**
 * Tareas Python de demo ligadas al curso ILIA python-para-docentes-demo.
 */
class PythonDemoSeeder extends Seeder
{
    public const ILIA_COURSE_ID = \App\Services\CursosEjercicios::CURSO_PYTHON_ID;

    public function run(): void
    {
        $instructorId = User::whereNotNull('ilia_user_id')->where('role', 'instructor')->orderBy('id')->value('id')
            ?? User::where('email', 'instructor@practica.test')->value('id');
        if (! $instructorId) {
            return;
        }

        $tasks = [
            [
                'title' => 'Suma de una lista (Python)',
                'instructions' => "Lee una línea con enteros separados por espacio y muestra su suma.\nSi la línea viene vacía, muestra 0.\nEjemplo: entrada `1 2 3` → salida `6`.",
                'starter_code' => "import sys\n\nlinea = sys.stdin.readline().strip()\nif not linea:\n    print(0)\nelse:\n    numeros = [int(x) for x in linea.split()]\n    # completa la suma\n    print(0)\n",
                'cases' => [
                    ['name' => 'tres', 'visibility' => 'public', 'stdin' => "1 2 3\n", 'expected_stdout' => "6\n"],
                    ['name' => 'vacia', 'visibility' => 'public', 'stdin' => "\n", 'expected_stdout' => "0\n"],
                    ['name' => 'negativos', 'visibility' => 'hidden', 'stdin' => "-1 4\n", 'expected_stdout' => "3\n"],
                ],
            ],
            [
                'title' => 'Máximo de una lista (Python)',
                'instructions' => "Lee enteros en una línea y muestra el mayor.\nLa lista no estará vacía.",
                'starter_code' => "import sys\n\nnumeros = [int(x) for x in sys.stdin.readline().split()]\n# encuentra el máximo\nprint(numeros[0])\n",
                'cases' => [
                    ['name' => 'simple', 'visibility' => 'public', 'stdin' => "1 8 3\n", 'expected_stdout' => "8\n"],
                    ['name' => 'negativos', 'visibility' => 'hidden', 'stdin' => "-5 -2 -9\n", 'expected_stdout' => "-2\n"],
                ],
            ],
            [
                'title' => 'Promedio (Python)',
                'instructions' => "Lee números en una línea y muestra el promedio (float).\nSi no hay números, muestra `0`.",
                'starter_code' => "import sys\n\nlinea = sys.stdin.readline().strip()\nif not linea:\n    print(0)\nelse:\n    nums = [float(x) for x in linea.split()]\n    # calcula el promedio\n    print(0)\n",
                'cases' => [
                    ['name' => 'enteros', 'visibility' => 'public', 'stdin' => "2 4 6\n", 'expected_stdout' => "4.0\n"],
                    ['name' => 'vacia', 'visibility' => 'hidden', 'stdin' => "\n", 'expected_stdout' => "0\n"],
                ],
            ],
        ];

        foreach ($tasks as $task) {
            $existing = DB::table('exercises')
                ->where('title', $task['title'])
                ->where('ilia_course_id', self::ILIA_COURSE_ID)
                ->value('id');

            $canary = 'ILIA-CANARY-py'.substr(md5($task['title']), 0, 6);
            $payload = [
                'instructor_id' => $instructorId,
                'title' => $task['title'],
                'instructions' => $task['instructions']."\nEjemplo de referencia ".$canary,
                'language' => 'python',
                'starter_code' => $task['starter_code'],
                'time_limit_ms' => 3000,
                'memory_mb' => 64,
                'ai_policy' => 'declare_ok',
                'ilia_course_id' => self::ILIA_COURSE_ID,
                'course_title' => 'Python para practicar en clase',
                'agenda_version' => 0,
                'due_at' => null,
            ];

            if ($existing) {
                DB::table('exercises')->where('id', $existing)->update($payload);
                $id = (int) $existing;
                DB::table('exercise_tests')->where('exercise_id', $id)->delete();
                DB::table('exercise_watermarks')->where('exercise_id', $id)->delete();
            } else {
                $id = (int) DB::table('exercises')->insertGetId($payload);
            }

            $sort = 0;
            foreach ($task['cases'] as $case) {
                DB::table('exercise_tests')->insert([
                    'exercise_id' => $id,
                    'name' => $case['name'],
                    'visibility' => $case['visibility'],
                    'stdin' => $case['stdin'],
                    'expected_stdout' => $case['expected_stdout'],
                    'weight' => 1,
                    'sort' => $sort++,
                ]);
            }

            DB::table('exercise_watermarks')->insert([
                'exercise_id' => $id,
                'kind' => 'canary_token',
                'payload' => $canary,
                'active' => true,
            ]);
        }
    }
}
