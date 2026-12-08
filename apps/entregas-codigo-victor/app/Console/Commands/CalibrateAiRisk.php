<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\DB;

class CalibrateAiRisk extends Command
{
    protected $signature = 'ai-risk:calibrate';

    protected $description = 'Propone pesos nuevos a partir de las etiquetas del instructor, sin aplicarlos.';

    public function handle(): int
    {
        $labels = DB::table('submission_ai_labels')->get();
        if ($labels->count() < 5) {
            $this->warn('Hacen falta más etiquetas (idealmente unas 30) antes de proponer pesos.');
        }
        $weights = config('ai_risk.weights');
        $disagree = $labels->where('agrees', false)->count();
        $agree = $labels->where('agrees', true)->count();
        if ($disagree > $agree && $agree + $disagree > 0) {
            foreach (['style_llm', 'watermark_tool_artifact', 'watermark_external'] as $code) {
                $weights[$code] = max(5, (int) floor($weights[$code] * 0.8));
            }
        }
        $path = storage_path('app/ai-risk-weights.proposed.json');
        file_put_contents($path, json_encode([
            'version' => config('ai_risk.version').'-proposed',
            'labels' => $labels->count(),
            'weights' => $weights,
            'applied' => false,
        ], JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR));
        $this->info('Propuesta escrita en '.$path.'. No se aplicó sola.');

        return self::SUCCESS;
    }
}
