<?php

return [
    // http | process. Vacío en CODE_RUNNER_URL usa el proceso local.
    'url' => env('CODE_RUNNER_URL', ''),
    'token' => env('CODE_RUNNER_TOKEN', ''),
    'daily_runs' => (int) env('CODE_RUNNER_DAILY_RUNS', 40),
    'languages' => ['python', 'javascript', 'php'],
];
