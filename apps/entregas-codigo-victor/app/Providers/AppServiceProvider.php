<?php

namespace App\Providers;

use App\Services\Runner\CodeRunner;
use App\Services\Runner\HttpCodeRunner;
use App\Services\Runner\ProcessCodeRunner;
use Illuminate\Support\ServiceProvider;

class AppServiceProvider extends ServiceProvider
{
    /**
     * Register any application services.
     */
    public function register(): void
    {
        $this->app->bind(CodeRunner::class, function () {
            return config('code_runner.url') ? new HttpCodeRunner : new ProcessCodeRunner;
        });
    }

    /**
     * Bootstrap any application services.
     */
    public function boot(): void
    {
        //
    }
}
