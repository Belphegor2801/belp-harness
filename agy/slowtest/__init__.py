"""
agy.slowtest - Dedicated Slow-Loop Testing, Benchmarking & Evolution Subsystem
Contains the System 2 slow-loop engine:
  - orchestrator: Orchestrates large-scale 5,251 benchmark audits, token accounting, and evolution cycles.
  - comparator: Compares Before vs After performance across all 5 full benchmarks.
  - swe_runner: Runs SWE-bench Full dataset audits and Docker container pytest execution.
  - simulation_logger: Generates rich Markdown simulation journals and append-only traces.
"""

from .orchestrator import (
    run_slow_loop_cycle,
    run_open_world_audit,
    run_full_benchmarks_audit,
    estimate_tokens,
    get_gemini_pro_weekly_limit,
    calculate_weekly_token_metrics,
    audit_historical_corrections,
    format_slow_loop_telegram_report
)

from .comparator import (
    evaluate_extended_500_comparison,
    evaluate_human_eval_comparison,
    evaluate_mbpp_comparison,
    evaluate_gsm8k_comparison,
    evaluate_swe_bench_comparison,
    run_all_benchmarks_comparison,
    run_swe_bench_docker_test,
    format_full_benchmarks_telegram_report,
    load_json_file,
    FILE_EXTENDED_500,
    FILE_HUMAN_EVAL,
    FILE_MBPP,
    FILE_GSM8K,
    FILE_SWE_BENCH
)

from .swe_runner import (
    load_swe_bench_full,
    run_docker_container_test,
    run_swe_bench_full_audit,
    format_swe_bench_telegram_report
)

from .simulation_logger import (
    generate_simulation_diary_markdown,
    record_simulation_run
)

__all__ = [
    "run_slow_loop_cycle",
    "run_open_world_audit",
    "run_full_benchmarks_audit",
    "estimate_tokens",
    "get_gemini_pro_weekly_limit",
    "calculate_weekly_token_metrics",
    "audit_historical_corrections",
    "format_slow_loop_telegram_report",
    "evaluate_extended_500_comparison",
    "evaluate_human_eval_comparison",
    "evaluate_mbpp_comparison",
    "evaluate_gsm8k_comparison",
    "evaluate_swe_bench_comparison",
    "run_all_benchmarks_comparison",
    "run_swe_bench_docker_test",
    "format_full_benchmarks_telegram_report",
    "load_json_file",
    "FILE_EXTENDED_500",
    "FILE_HUMAN_EVAL",
    "FILE_MBPP",
    "FILE_GSM8K",
    "FILE_SWE_BENCH",
    "load_swe_bench_full",
    "run_docker_container_test",
    "run_swe_bench_full_audit",
    "format_swe_bench_telegram_report",
    "generate_simulation_diary_markdown",
    "record_simulation_run"
]
