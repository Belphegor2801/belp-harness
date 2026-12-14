#!/usr/bin/env python3
"""
harness_cli.py - Global Command-Line Interface for Belp Harness
Enables any workspace or session to invoke harness evaluators and scaffolding:
  - harness check [path]       : Scan target directory with AST Safety Guard
  - harness ambiguity --text   : Evaluate requirement ambiguity with GSCA matrix
  - harness rules [file]       : Evaluate rule structure and precision
  - harness regression         : Run 10/10 Golden Regression Benchmarks
  - harness init [path]        : Scaffold standard harness structure in target project
  - harness slowtest           : Run slow loop benchmark audit
  - harness dashboard          : Launch live telemetry dashboard web UI
"""

import os
import sys
import json
import argparse
import shutil

REPO_ROOT = os.path.abspath(os.path.dirname(__file__))
EVAL_DIR = os.path.join(REPO_ROOT, "agy", "eval")
RULES_DIR = os.path.join(REPO_ROOT, "agy", "rules")
SLOWTEST_DIR = os.path.join(REPO_ROOT, "agy", "slowtest")
DASHBOARD_DIR = os.path.join(REPO_ROOT, "agy", "dashboard")

if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
if EVAL_DIR not in sys.path:
    sys.path.insert(0, EVAL_DIR)
if SLOWTEST_DIR not in sys.path:
    sys.path.insert(0, SLOWTEST_DIR)
if DASHBOARD_DIR not in sys.path:
    sys.path.insert(0, DASHBOARD_DIR)

def cmd_check(args):
    """Run AST Safety Guard and Code Quality Guard on target path (default: current working directory)."""
    from agy.eval.ast_safety_guard import check_target, load_ast_config
    from agy.eval.code_quality_guard import scan_path as scan_code_quality
    target = os.path.abspath(args.path or os.getcwd())
    cfg = load_ast_config()
    violations = check_target(target, cfg)
    cq_res = scan_code_quality(target)
    for cq_v in cq_res.get("violations", []):
        violations.append({
            "type": cq_v.get("rule", "CODE_QUALITY"),
            "file": cq_v.get("file", target),
            "line": cq_v.get("line", 0),
            "message": cq_v.get("message", "")
        })
    if args.json:
        print(json.dumps(violations, indent=2, ensure_ascii=False))
    else:
        print("\n=== BÁO CÁO KIỂM TRA AST & AN TOÀN MÃ NGUỒN ===")
        print(f"Đường dẫn quét: {target}")
        if not violations:
            print("✅ KHÔNG PHÁT HIỆN VI PHẠM: Mã nguồn an toàn tuyệt đối.")
        else:
            print(f"🛑 PHÁT HIỆN {len(violations)} VI PHẠM:")
            for v in violations:
                print(f"  [{v.get('type')}] {v.get('file', target)}:{v.get('line', 0)} -> {v.get('message')}")
            print("\nYêu cầu: Sửa sạch các vi phạm trên trước khi vượt qua Quality Gate!")
    return 0 if not violations else 1

def cmd_ambiguity(args):
    """Run GSCA Ambiguity Evaluator."""
    from agy.eval.evaluate_ambiguity import evaluate_gsca, load_eval_config
    goal = args.goal or args.text
    if not goal:
        print(json.dumps({"status": "ERROR", "message": "Vui lòng truyền --goal hoặc --text để đánh giá."}, ensure_ascii=False, indent=2))
        return 1
    eval_config = load_eval_config()
    result = evaluate_gsca(
        goal=goal,
        scope=args.scope,
        constraints=args.constraints,
        acceptance_criteria=args.ac,
        strict_mode=args.strict,
        config=eval_config
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("\n=== KẾT QUẢ ĐÁNH GIÁ ĐỘ MƠ HỒ (GSCA AMBIGUITY SCORE) ===")
        print(f"• Quyết định: {'✅ CHO PHÉP TRIỂN KHAI (PROCEED)' if result['decision'] == 'PROCEED' else '🛑 CẦN LÀM RÕ (CLARIFY)'}")
        print(f"• Điểm mơ hồ (Ambiguity Score): {result['ambiguity_score']} (Ngưỡng an toàn: <= {result['threshold']})")
        print(f"• Điểm rõ ràng (Clarity Score): {result['clarity_score'] * 100:.1f}%")
        if result['strengths']:
            print("\nĐiểm rõ ràng ghi nhận:")
            for s in result['strengths']:
                print(f"  + {s}")
        if result['feedback']:
            print("\nCảnh báo điểm thiếu sót / mơ hồ:")
            for f in result['feedback']:
                print(f"  - {f}")
        print(f"\nKhuyến nghị: {result['recommendation']}\n")
    return 0 if result["decision"] == "PROCEED" else 2

def cmd_rules(args):
    """Run Rule Evaluator on a file or all rules."""
    from agy.eval.rule_evaluator import evaluate_rule_text, evaluate_all_rules, load_config
    cfg = load_config()
    if args.file:
        target_file = os.path.abspath(args.file)
        if not os.path.exists(target_file):
            print(f"❌ Không tìm thấy tệp: {target_file}")
            return 1
        with open(target_file, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        report = evaluate_rule_text(target_file, content, cfg)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            icon = "✅" if report["passed"] else "❌"
            print(f"\n{icon} [{report['file']}] Điểm: {report['score']}/100 ({'ĐẠT' if report['passed'] else 'KHÔNG ĐẠT'})")
            for ax, sc in report["axes"].items():
                print(f"   • {ax}: {sc}")
            if report["violations"]:
                print("   Vi phạm:")
                for v in report["violations"]:
                    print(f"     - {v}")
            print()
        return 0 if report["passed"] else 1
    else:
        report = evaluate_all_rules(RULES_DIR, cfg)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print("\n=== BÁO CÁO KIỂM ĐỊNH QUY TẮC KIẾN TRÚC (RULE EVALUATOR) ===")
            print(f"• Trạng thái: {'✅ TẤT CẢ QUY TẮC ĐẠT CHUẨN (PASS)' if report.get('all_passed') else '🛑 PHÁT HIỆN QUY TẮC LỎNG LẺO / VI PHẠM (REJECT)'}")
            print(f"• Tổng số quy tắc quét: {report.get('total_rules', 0)}")
            print(f"• Điểm trung bình: {report.get('average_score', 0)}/100 (Điểm sàn yêu cầu: {report.get('min_score_required', 85.0)})\n")
            for r in report.get("results", []):
                icon = "✅" if r["passed"] else "❌"
                print(f"  {icon} [{r['file']}] Điểm: {r['score']}/100 ({r['line_count']} dòng)")
                if not r["passed"]:
                    for v in r["violations"]:
                        print(f"     ⚠️ {v}")
            print()
        return 0 if report.get("all_passed") else 1

def cmd_regression(args):
    """Run Golden Regression Benchmarks."""
    from agy.eval.regression_benchmarks import run_all_benchmarks, load_benchmark_config
    cfg = load_benchmark_config()
    report = run_all_benchmarks(REPO_ROOT, cfg=cfg)

    print("\n=== BÁO CÁO KIỂM CHUẨN HỒI QUY (GOLDEN REGRESSION BENCHMARKS) ===")
    print(f"• Quyết định: {'✅ CHO PHÉP THĂNG CẤP (PROMOTE)' if report['verdict'] == 'PROMOTE' else '🛑 TỪ CHỐI / ROLLBACK (REJECT)'}")
    print(f"• Tiêu chuẩn Zero-Regression: {'ĐẠT (100% Pass)' if report['zero_regression'] else 'KHÔNG ĐẠT'}")
    print(f"• Kết quả: {report['passed_count']}/{report['total_benchmarks']} benchmarks passed\n")

    for r in report["results"]:
        icon = "✅" if r["passed"] else "❌"
        print(f"  {icon} [{r['id']}] {r['name']} ({r.get('duration_sec', 0)}s)")
        if not r["passed"]:
            print(f"     Lỗi: Exit code {r.get('exit_code')} (Kỳ vọng: {r.get('expected_exit_code')})")
            if r.get("stderr"):
                print(f"     Stderr: {r['stderr']}")

    print(f"\nKhuyến nghị: {report['recommendation']}\n")
    return 0 if report["zero_regression"] else 1

def cmd_slowtest(args):
    """Run Slow Loop Orchestrator."""
    from agy.slowtest.orchestrator import run_slow_loop_cycle
    res = run_slow_loop_cycle(mode=args.mode)
    return 0 if res.get("status") == "COMPLETED" else 1

def cmd_sync_history(args):
    """Harvest and aggregate user corrections and records from all projects across workspace into central harness."""
    from agy.dashboard.harvester import harvest_all_history
    rep = harvest_all_history(dry_run=args.dry_run)
    print("\n=== BÁO CÁO THU GOM LỊCH SỬ ĐA DỰ ÁN (HARNESS HARVESTER) ===")
    print(f"• Số dự án phát hiện: {rep['scanned_projects_count']} ({', '.join(rep['scanned_projects'])})")
    print(f"• Tổng số file quét: {rep['total_files_scanned']}")
    print(f"• User Corrections: {rep['corrections_before']} -> {rep['corrections_after']} (+{rep['new_corrections_added']} mới)")
    print(f"• Milestone Records: {rep['records_before']} -> {rep['records_after']} (+{rep['new_records_added']} mới)")
    print(f"• 🌐 Tín hiệu đạt chuẩn GLOBAL TECHNICAL: {rep.get('global_candidates_count', 0)} bản ghi")
    if rep.get('global_candidates'):
        for gc in rep['global_candidates'][:10]:
            print(f"  + [{gc.get('project', 'Unknown')} | {gc.get('id', 'N/A')}] {gc.get('archetype')} -> {gc.get('target_rule_file')}")
            print(f"    Prompt: \"{gc.get('prompt', '')}\"")
    if args.dry_run:
        print("\nℹ️ Chế độ DRY-RUN: Không ghi xuống đĩa.\n")
    else:
        print("\n✅ Hoàn tất đồng bộ lịch sử vào agy/history/!\n")
    return 0

def cmd_dashboard(args):
    """Launch or generate Belp Harness Telemetry Dashboard."""
    # Proactively harvest history across all projects before launching/building dashboard
    try:
        from agy.dashboard.harvester import harvest_all_history
        harvest_all_history(dry_run=False)
    except Exception as e:
        sys.stderr.write(f"[WARN] Auto-harvest before dashboard failed: {e}\n")

    if args.build_only:
        from agy.dashboard.generate_dashboard import generate_dashboard_files
        path = generate_dashboard_files()
        print(f"✅ Dashboard generated successfully at: {path}")
        return 0
    
    from agy.dashboard.server import run_server
    run_server(host=args.host, port=args.port, open_browser=not args.no_browser)
    return 0

def cmd_audit_prompt(args):
    """Audit system prompt history for compliance tracking."""
    from agy.eval.prompt_auditor import audit_archived_prompts, audit_project, audit_all_projects
    if getattr(args, "all", False):
        rep = audit_all_projects()
        if args.json:
            print(json.dumps(rep, indent=2, ensure_ascii=False))
        else:
            print("\n=== BÁO CÁO HẬU KIỂM SYSTEM PROMPT CÁC DỰ ÁN LOCAL ===")
            print(f"• Trạng thái: {'✅ TẤT CẢ DỰ ÁN HỢP LỆ (PASS)' if rep['all_passed'] else '🛑 PHÁT HIỆN DỰ ÁN VI PHẠM (FAIL)'}")
            print(f"• Tổng số dự án quét: {rep['total_projects_audited']}")
            print(f"• Số dự án hợp lệ: {rep['valid_projects_count']}/{rep['total_projects_audited']}\n")
            for r in rep["results"]:
                icon = "✅" if r["passed"] else "❌"
                print(f"  {icon} [{r.get('project_name', 'Unknown')}] {r.get('history_file')} ({r['total_archived_prompts']} snapshots)")
            print()
        return 0 if rep["all_passed"] else 1

    if getattr(args, "project", ""):
        rep = audit_project(args.project)
    else:
        rep = audit_archived_prompts()

    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print("\n=== BÁO CÁO HẬU KIỂM SYSTEM PROMPT (PROMPT AUDITOR) ===")
        print(f"• Trạng thái: {'✅ TOÀN VẸN & HỢP LỆ (PASS)' if rep['passed'] else '🛑 PHÁT HIỆN VI PHẠM (FAIL)'}")
        print(f"• Tổng số System Prompt đã lưu trữ: {rep['total_archived_prompts']}")
        print(f"• Số bản ghi hợp lệ: {rep['valid_prompts_count']}/{rep['total_archived_prompts']}")
        if rep["violations"]:
            print("• Vi phạm phát hiện:")
            for v in rep["violations"]:
                print(f"  ❌ {v}")
        print(f"• Tệp nhật ký: {rep['history_file']}\n")
    return 0 if rep["passed"] else 1

def cmd_set_root(args):
    """Sets the persistent root pointer file."""
    pointer_file = os.path.expanduser("~/.gemini/harness_root.txt")
    target = os.path.abspath(args.path)
    if os.path.exists(os.path.join(target, "harness_cli.py")):
        os.makedirs(os.path.dirname(pointer_file), exist_ok=True)
        with open(pointer_file, "w", encoding="utf-8") as f:
            f.write(target)
        print(f"✅ Đã cập nhật con trỏ Harness Root về: {target}")
        return 0
    else:
        print(f"❌ Không tìm thấy harness_cli.py tại: {target}")
        return 1

def cmd_get_root(args):
    """Prints the currently resolved root."""
    pointer_file = os.path.expanduser("~/.gemini/harness_root.txt")
    if os.environ.get("HARNESS_ROOT"):
        print(f"{os.environ.get('HARNESS_ROOT')} [via $HARNESS_ROOT]")
        return 0
    if os.path.exists(pointer_file):
        with open(pointer_file, "r", encoding="utf-8") as f:
            print(f"{f.read().strip()} [via {pointer_file}]")
            return 0
    print(f"{REPO_ROOT} [via __file__]")
    return 0

def cmd_init(args):
    """Scaffolds standard Belp Harness structure in a target project."""
    target_dir = os.path.abspath(args.path or os.getcwd())
    print(f"🚀 Khởi tạo Belp Harness Scaffolding tại: {target_dir}")

    # 1. Tạo docs/ và docs/domain/rules/
    docs_dir = os.path.join(target_dir, "docs")
    domain_dir = os.path.join(docs_dir, "domain", "rules")
    os.makedirs(domain_dir, exist_ok=True)

    req_path = os.path.join(docs_dir, "REQUIREMENTS.md")
    if not os.path.exists(req_path):
        with open(req_path, "w", encoding="utf-8") as f:
            f.write("# Project Requirements Specification\n\n## 1. Functional Requirements\n- TBD\n")

    arch_path = os.path.join(docs_dir, "ARCHITECTURE.md")
    if not os.path.exists(arch_path):
        with open(arch_path, "w", encoding="utf-8") as f:
            f.write("# Project Technical Architecture\n\n## 1. Overview\n- Layered Architecture\n")

    tasks_path = os.path.join(docs_dir, "TASKS.md")
    if not os.path.exists(tasks_path):
        with open(tasks_path, "w", encoding="utf-8") as f:
            f.write("# Implementation Tasks\n\n## Backlog\n- [ ] Initial Scaffolding\n")

    # 2. Tạo tests/unit/
    tests_unit = os.path.join(target_dir, "tests", "unit")
    os.makedirs(tests_unit, exist_ok=True)
    invariants_path = os.path.join(tests_unit, "test_business_invariants.py")
    if not os.path.exists(invariants_path):
        src_inv = os.path.join(REPO_ROOT, "tests", "unit", "test_business_invariants.py")
        if os.path.exists(src_inv):
            shutil.copy2(src_inv, invariants_path)

    # 3. Sao chép AGENTS.md bundle
    agents_path = os.path.join(target_dir, "AGENTS.md")
    src_agents = os.path.join(REPO_ROOT, "AGENTS.md")
    if os.path.exists(src_agents) and not os.path.exists(agents_path):
        shutil.copy2(src_agents, agents_path)

    print("✅ Đã khởi tạo hoàn tất Scaffolding:")
    print("   • docs/REQUIREMENTS.md, ARCHITECTURE.md, TASKS.md")
    print("   • docs/domain/rules/")
    print("   • tests/unit/test_business_invariants.py")
    print("   • AGENTS.md (Quy chuẩn hệ thống đồng bộ)")
    return 0

def main():
    parser = argparse.ArgumentParser(description="Belp Harness Global CLI")
    subparsers = parser.add_subparsers(dest="subcommand", help="Harness command to run")

    # check
    p_check = subparsers.add_parser("check", help="Run AST Safety Guard on directory")
    p_check.add_argument("path", nargs="?", default="", help="Target directory or file to scan")
    p_check.add_argument("--json", action="store_true", help="Output JSON format")

    # ambiguity
    p_amb = subparsers.add_parser("ambiguity", help="Run GSCA Ambiguity Evaluator")
    p_amb.add_argument("--text", type=str, default="", help="Prompt text")
    p_amb.add_argument("--goal", type=str, default="")
    p_amb.add_argument("--scope", type=str, default="")
    p_amb.add_argument("--constraints", type=str, default="")
    p_amb.add_argument("--ac", type=str, default="")
    p_amb.add_argument("--strict", action="store_true")
    p_amb.add_argument("--json", action="store_true")

    # rules
    p_rules = subparsers.add_parser("rules", help="Run Rule Evaluator")
    p_rules.add_argument("--all", action="store_true")
    p_rules.add_argument("--file", type=str, default="")
    p_rules.add_argument("--json", action="store_true")

    # regression
    subparsers.add_parser("regression", help="Run 10/10 Golden Regression Benchmarks")

    # slowtest
    p_slow = subparsers.add_parser("slowtest", help="Run Slow Loop Orchestrator")
    p_slow.add_argument("--mode", choices=["full", "500_corpus", "golden"], default="full")
    p_slow.add_argument("--run-once", action="store_true")

    # dashboard
    p_dash = subparsers.add_parser("dashboard", help="Launch live telemetry dashboard web UI")
    p_dash.add_argument("--port", type=int, default=8505, help="Port to listen on (default: 8505)")
    p_dash.add_argument("--host", type=str, default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    p_dash.add_argument("--no-browser", action="store_true", help="Do not automatically open browser")
    p_dash.add_argument("--build-only", action="store_true", help="Generate docs/dashboard/index.html and exit")

    # sync-history / harvest
    p_sync = subparsers.add_parser("sync-history", aliases=["harvest"], help="Harvest user corrections and records from all projects in workspace")
    p_sync.add_argument("--dry-run", action="store_true", help="Scan only without writing")

    # audit-prompt / prompt-audit
    p_audit_p = subparsers.add_parser("audit-prompt", aliases=["prompt-audit"], help="Audit archived system prompts compliance")
    p_audit_p.add_argument("--project", type=str, default="", help="Audit specific project directory")
    p_audit_p.add_argument("--all", action="store_true", help="Audit all local projects in workspace")
    p_audit_p.add_argument("--json", action="store_true", help="Output in JSON format")

    # set-root
    p_sr = subparsers.add_parser("set-root", help="Set persistent pointer to harness root directory")
    p_sr.add_argument("path", help="New absolute path to harness root directory")

    # get-root
    subparsers.add_parser("get-root", help="Print currently resolved harness root directory")

    # init
    p_init = subparsers.add_parser("init", help="Scaffold harness in a target project")
    p_init.add_argument("path", nargs="?", default="", help="Target directory (default: CWD)")

    args = parser.parse_args()

    if not args.subcommand:
        parser.print_help()
        sys.exit(0)

    dispatch = {
        "check": cmd_check,
        "ambiguity": cmd_ambiguity,
        "rules": cmd_rules,
        "regression": cmd_regression,
        "slowtest": cmd_slowtest,
        "dashboard": cmd_dashboard,
        "sync-history": cmd_sync_history,
        "harvest": cmd_sync_history,
        "audit-prompt": cmd_audit_prompt,
        "prompt-audit": cmd_audit_prompt,
        "set-root": cmd_set_root,
        "get-root": cmd_get_root,
        "init": cmd_init
    }

    fn = dispatch.get(args.subcommand)
    if fn:
        sys.exit(fn(args))
    else:
        parser.print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()
