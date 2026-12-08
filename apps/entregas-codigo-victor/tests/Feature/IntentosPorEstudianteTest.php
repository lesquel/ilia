<?php

namespace Tests\Feature;

use App\Models\User;
use App\Services\Runner\CodeRunner;
use Illuminate\Database\QueryException;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class IntentosPorEstudianteTest extends TestCase
{
    use RefreshDatabase;

    private User $teacher;
    private User $student;

    protected function setUp(): void
    {
        parent::setUp();
        $this->teacher = User::factory()->create(['role'=>'instructor']);
        $this->student = User::factory()->create(['role'=>'student']);
        $this->app->instance(CodeRunner::class, new class implements CodeRunner {
            public function execute(string $language, string $code, array $tests, int $timeLimitMs): array
            {
                return ['status'=>'passed','language'=>$language,'timed_out'=>false,
                    'duration_ms'=>1,'passed'=>0,'failed'=>0,'results'=>[]];
            }
        });
    }

    private function task(int $max = 3): int
    {
        return DB::table('exercises')->insertGetId(['instructor_id'=>$this->teacher->id,
            'title'=>'Tarea de intentos','instructions'=>'Resuelve el ejercicio.','language'=>'python',
            'max_attempts'=>$max]);
    }

    private function payload(int $task, string $code = "print('respuesta')"): array
    {
        return ['exercise_id'=>$task,'language'=>'python','code'=>$code,
            'history'=>[['kind'=>'typing','code'=>$code,'pasted_chars'=>0]],'ai_usage'=>'none'];
    }

    private function grade(int $submission): void
    {
        DB::table('submission_grades')->insert(['submission_id'=>$submission,'grader_id'=>$this->teacher->id,
            'score'=>2,'decision'=>'revise','created_at'=>now()]);
    }

    public function test_un_intento_configurado_bloquea_un_segundo_envio_aunque_se_pida_correccion(): void
    {
        $task=$this->task(1);
        $first=$this->actingAs($this->student)->postJson(route('module.submit'),$this->payload($task))
            ->assertCreated()->assertJsonPath('data.attempts_left',0)->assertJsonPath('data.max_attempts',1)
            ->json('data.submission_id');
        $this->actingAs($this->teacher)->postJson('/api/practica/entregas/'.$first.'/nota',
            ['score'=>2,'decision'=>'revise'])->assertCreated()->assertJsonPath('data.attempts_left',0);
        $this->actingAs($this->student)->postJson(route('module.submit'),$this->payload($task))
            ->assertUnprocessable()->assertJsonValidationErrors('code');
        $this->assertDatabaseCount('submissions',1);
    }

    public function test_cinco_intentos_independientes_y_sexto_rechazado_sin_perder_historial(): void
    {
        $task=$this->task(5);
        for ($number=1;$number<=5;$number++) {
            $id=$this->actingAs($this->student)->postJson(route('module.submit'),
                $this->payload($task,"print('v".$number."')"))->assertCreated()
                ->assertJsonPath('data.attempts_used',$number)->assertJsonPath('data.attempts_left',5-$number)
                ->json('data.submission_id');
            $this->assertDatabaseHas('submissions',['id'=>$id,'attempt_number'=>$number]);
            $this->grade($id);
        }
        $this->postJson(route('module.submit'),$this->payload($task))->assertUnprocessable();
        $this->assertDatabaseCount('submissions',5);
        $this->get('/tareas/'.$task)->assertOk()->assertSee('Mis intentos')->assertSee('Sin intentos');
    }

    public function test_espera_revision_y_aprobacion_siguen_bloqueando_envios(): void
    {
        $task=$this->task(5);
        $id=$this->actingAs($this->student)->postJson(route('module.submit'),$this->payload($task))
            ->assertCreated()->json('data.submission_id');
        $this->postJson(route('module.submit'),$this->payload($task))->assertUnprocessable();
        $this->actingAs($this->teacher)->postJson('/api/practica/entregas/'.$id.'/nota',
            ['score'=>5,'decision'=>'approved'])->assertCreated();
        $this->actingAs($this->student)->postJson(route('module.submit'),$this->payload($task))->assertUnprocessable();
        $this->get('/tareas/'.$task.'?nuevo=1')->assertOk()->assertDontSee('name="code"',false);
        $this->assertDatabaseCount('submissions',1);
    }

    public function test_creacion_y_edicion_solo_admiten_de_uno_a_cinco_y_respetan_propietario(): void
    {
        $base=['title'=>'Nueva tarea','instructions'=>'Resuelve.','language'=>'python'];
        $this->actingAs($this->teacher);
        foreach ([0,6,2.5] as $invalid) $this->postJson('/tareas',$base+['max_attempts'=>$invalid])
            ->assertUnprocessable()->assertJsonValidationErrors('max_attempts');
        foreach ([1,5] as $valid) $this->post('/tareas',$base+['max_attempts'=>$valid])->assertRedirect();
        $task=$this->task(3);
        $this->post('/instructor/tareas/'.$task.'/intentos',['max_attempts'=>4])->assertRedirect();
        $this->assertDatabaseHas('exercises',['id'=>$task,'max_attempts'=>4]);
        $other=User::factory()->create(['role'=>'instructor']);
        $this->actingAs($other)->post('/instructor/tareas/'.$task.'/intentos',['max_attempts'=>5])->assertNotFound();
        $this->actingAs($this->student)->post('/instructor/tareas/'.$task.'/intentos',['max_attempts'=>5])->assertForbidden();
    }

    public function test_no_se_reduce_limite_por_debajo_de_intentos_realizados(): void
    {
        $task=$this->task(3);
        for($i=1;$i<=2;$i++) {
            $id=$this->actingAs($this->student)->postJson(route('module.submit'),$this->payload($task))->assertCreated()
                ->json('data.submission_id');
            $this->grade($id);
        }
        $this->actingAs($this->teacher)->postJson('/instructor/tareas/'.$task.'/intentos',['max_attempts'=>1])
            ->assertUnprocessable()->assertJsonValidationErrors('max_attempts');
        $this->assertDatabaseHas('exercises',['id'=>$task,'max_attempts'=>3]);
        $this->assertDatabaseCount('submissions',2);
    }

    public function test_instructor_agrupa_estudiantes_y_filtra_sus_intentos_sin_mezclarlos(): void
    {
        $task=$this->task();
        $this->student->update(['name'=>'Alicia Unica']);
        $first=$this->actingAs($this->student)->postJson(route('module.submit'),$this->payload($task))
            ->assertCreated()->json('data.submission_id');
        $this->grade($first);
        $this->postJson(route('module.submit'),$this->payload($task,"print('dos')"))->assertCreated();
        $other=User::factory()->create(['role'=>'student','name'=>'Bruno Distinto']);
        $otherId=$this->actingAs($other)->postJson(route('module.submit'),$this->payload($task))
            ->assertCreated()->json('data.submission_id');
        $this->actingAs($this->teacher)->get('/instructor/tareas/'.$task)->assertOk()
            ->assertSee('Alicia Unica')->assertSee('Bruno Distinto')->assertSee('2 intentos')
            ->assertDontSee(route('module.review',$first));
        $this->get('/instructor/tareas/'.$task.'?q=Alicia')->assertOk()
            ->assertSee('Alicia Unica')->assertDontSee('Bruno Distinto');
        $this->get('/instructor/tareas/'.$task.'?student='.$this->student->id)->assertOk()
            ->assertSee(route('module.review',$first))->assertDontSee(route('module.review',$otherId));
        $this->get('/instructor/tareas/'.$task.'?student='.$this->teacher->id)->assertNotFound();
    }

    public function test_estudiante_ve_solo_su_historial_y_abre_editor_de_forma_explicita(): void
    {
        $task=$this->task(5);
        $this->actingAs($this->student)->get('/tareas/'.$task)->assertOk()
            ->assertSee('Comenzar primer intento')->assertDontSee('name="code"',false);
        $this->get('/tareas/'.$task.'?nuevo=1')->assertOk()->assertSee('name="code"',false);
        $id=$this->postJson(route('module.submit'),$this->payload($task,"print('propio')"))
            ->assertCreated()->json('data.submission_id');
        $this->grade($id);
        $this->get('/tareas/'.$task)->assertOk()->assertSee('Realizar otro intento');
        $url='/tareas/'.$task.'/intentos/'.$id;
        $this->get($url)->assertOk()->assertSee("print('propio')")->assertSee('Historial de este intento');
        $other=User::factory()->create(['role'=>'student']);
        $this->actingAs($other)->get($url)->assertNotFound();
        $this->actingAs($this->teacher)->get($url)->assertForbidden();
        $this->actingAs($this->student)->get('/tareas/'.$this->task().'/intentos/'.$id)->assertNotFound();
    }

    public function test_la_base_impide_repetir_numero_de_intento_para_la_misma_tarea_y_estudiante(): void
    {
        $task=$this->task();
        $row=['exercise_id'=>$task,'student_id'=>$this->student->id,'attempt_number'=>1,
            'code'=>'print(1)','history'=>'[]','ai_usage'=>'none','submitted_at'=>now()];
        DB::table('submissions')->insert($row);
        $this->expectException(QueryException::class);
        DB::table('submissions')->insert($row);
    }
    public function test_reentrega_propia_no_se_compara_como_copia_de_otro_estudiante(): void
    {
        $task=$this->task(5);
        $code="def suma_pares(numeros):\n    return sum(n for n in numeros if n % 2 == 0)\n";
        $first=$this->actingAs($this->student)->postJson(route('module.submit'),$this->payload($task,$code))
            ->assertCreated()->json('data.submission_id');
        $this->grade($first);
        $second=$this->postJson(route('module.submit'),$this->payload($task,$code))
            ->assertCreated()->json('data.submission_id');
        $signals=json_decode(DB::table('submission_ai_assessments')->where('submission_id',$second)->value('signals'),true);
        $this->assertNotContains('structural_clone',array_column($signals,'code'));
        $other=User::factory()->create(['role'=>'student']);
        $third=$this->actingAs($other)->postJson(route('module.submit'),$this->payload($task,$code))
            ->assertCreated()->json('data.submission_id');
        $peerSignals=json_decode(DB::table('submission_ai_assessments')->where('submission_id',$third)->value('signals'),true);
        $this->assertContains('structural_clone',array_column($peerSignals,'code'));
    }

    public function test_migracion_numera_y_conserva_entregas_anteriores_y_sus_notas(): void
    {
        $task=$this->task();
        $row=['exercise_id'=>$task,'student_id'=>$this->student->id,'code'=>'print(1)',
            'history'=>'[{"kind":"typing","code":"print(1)","pasted_chars":0}]',
            'ai_usage'=>'none','submitted_at'=>now()];
        $first=DB::table('submissions')->insertGetId($row);
        $second=DB::table('submissions')->insertGetId($row);
        $this->grade($first);
        $migration=require database_path('migrations/2026_12_08_160000_configure_exercise_attempts.php');
        $migration->down();
        $migration->up();
        $this->assertDatabaseCount('submissions',2);
        $this->assertDatabaseHas('submissions',['id'=>$first,'attempt_number'=>1,'code'=>'print(1)']);
        $this->assertDatabaseHas('submissions',['id'=>$second,'attempt_number'=>2,'code'=>'print(1)']);
        $this->assertDatabaseHas('submission_grades',['submission_id'=>$first,'decision'=>'revise']);
        $this->assertDatabaseHas('exercises',['id'=>$task,'max_attempts'=>3]);
    }
    public function test_formulario_contextual_solo_preselecciona_un_curso_autorizado(): void
    {
        $this->teacher->forceFill(['ilia_user_id'=>'22222222-2222-4222-8222-222222222222'])->save();
        $course='33333333-3333-4333-8333-333333333333';
        $this->withoutMiddleware(\App\Http\Middleware\ValidarIdentidadIlia::class);
        $this->mock(\App\Services\CursosIlia::class,function ($mock) use ($course) {
            $mock->shouldReceive('listar')->andReturn([['id'=>$course,'title'=>'Curso propio','slug'=>'propio']]);
        });
        $this->actingAs($this->teacher)->get('/instructor/tareas/nueva?curso='.$course)
            ->assertOk()->assertSee('data-selected="'.$course.'"',false);
        $this->get('/instructor/tareas/nueva?curso=44444444-4444-4444-8444-444444444444')->assertNotFound();
    }
}
