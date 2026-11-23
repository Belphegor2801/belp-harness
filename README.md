# Belp Harness: AI Agent Evaluation & Self-Improving Scaffolding Framework
## Khung Kiểm Định Năng Lực AI Agent Đa Chiều & Bộ Giàn Giáo Tự Tiến Hóa (Antigravity Native)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-brightgreen.svg)]()
[![Merkle Integrity: Sealed](https://img.shields.io/badge/Merkle%20Root-Sealed%20(PASS)-success.svg)]()
[![Zero-Regression: 100%](https://img.shields.io/badge/Golden%20Gate-540%2F540%20(100%25)-gold.svg)]()

**Belp Harness** là bộ khung kiểm chuẩn và giàn giáo runtime chuyên sâu dành cho AI Agent tự hoàn thiện (Self-Improving Agent) trong hệ sinh thái Google Antigravity. Hệ thống cung cấp:
- **10 Phương Pháp Đánh Giá Chuyên Sâu Tự Động 100%** không người can thiệp (Zero-Human-in-the-Loop) và không để LLM tự chấm điểm (Zero-Self-Grading).
- **20 Bộ Benchmark Toàn Cầu Quy Mô Lớn (36,713 tasks) + 5 Bộ Golden Chốt Chặn (540 tasks) = 37,253 bài toán**.
- **10 Tầng Độ Khó Toàn Diện (Tiers 1 đến 10)**: từ hàm cơ bản đến các bài thi Olympic, Tam Kỳ Chiến Lược (Cờ Vua, Cờ Tướng, Cờ Vây) và Frontier Research (Lean 4 Formal Proofs, DARPA AIxCC, ARC-AGI-2, FrontierMath).
- **5 Cấp Độ Kiến Trúc (S1 -> S5)**: so sánh bước nhảy năng lực giữa Gemini Vanilla (S1), Chỉ có Rules (S2), Rules+Skills (S3), +Harness Scaffolding (S4) và Harness Tự Học 7 Công Đoạn (S5).

---

## 1. Cấu Trúc Kho Lưu Trữ

```
belp-harness/
├── agy/                               # Antigravity Native Harness Assets
│   ├── rules/                         # Semantic Memory: Quy chuẩn hành vi & kiến trúc
│   │   ├── 00-general.md              # Mandatory workflow, Quality gates, Testing, Verification
│   │   ├── 05-skill-usage.md          # Nguyên tắc kích hoạt và sử dụng skill
│   │   ├── 10-security.md             # Bảo mật dữ liệu, Secret & Quy chuẩn Git
│   │   ├── 15-directory-structure.md  # Chuẩn cấu trúc thư mục repo topology
│   │   ├── 20-language-architecture.md# Ngôn ngữ Anh/Việt, Clean Architecture
│   │   ├── 30-data-storage-consistency.md # Chuẩn Decimal, UTC ISO-8601, Schema Migration
│   │   ├── 40-ui-style.md             # Thư viện UI belp-ui-kit, localized loading, Toast
│   │   └── 50-self-improving-agent.md # Kiến trúc Self-Improving Agent (GSCA, Sandbox, Benchmarks)
│   ├── skills/                        # Procedural Memory: Kỹ năng có thể gọi độc lập
│   ├── eval/                          # Deterministic Evaluators (Python Chống Reward Hacking)
│   │   ├── config.json                # Cấu hình ngưỡng tập trung không cần sửa code
│   │   ├── evaluate_ambiguity.py      # Đo lường ma trận GSCA & Điểm mơ hồ
│   │   ├── ast_safety_guard.py        # Quét AST tĩnh chống import độc & suppress directive
│   │   ├── baseline_integrity_guard.py# 4 Trụ cột bảo vệ mật mã Merkle Root bất biến
│   │   ├── contrastive_composer.py    # Động cơ tương phản 3 biến thể K=3 & lai ghép H*
│   │   └── benchmarks/                # 20 Bộ Full (36,713 tasks) + 5 Bộ Golden (540 tasks)
│   ├── slowtest/                      # Slow Loop: 10 Phương Pháp Đánh Giá Chuyên Sâu Tự Động
│   │   ├── invariant_prober.py        # Method 1: Kỷ luật bất biến nhị phân (Pass/Fail)
│   │   ├── radar_evaluator.py         # Method 2: Ma trận đa chiều Radar 5 trục
│   │   ├── tier_evaluator.py          # Method 3: Phân tầng độ khó 10 bậc (Tiers 1-10)
│   │   ├── elo_tournament.py          # Method 4: Đấu trường ELO Tournament & Tam Kỳ
│   │   ├── trajectory_telemetry.py    # Method 5: Quỹ đạo thao tác & đo lường lãng phí
│   │   ├── semantic_entropy_prober.py # Method 6: Semantic Entropy & phát hiện ảo giác
│   │   ├── metamorphic_fuzzer.py      # Method 7: Fuzzing biến dạng MR1-MR4 & diệt đột biến
│   │   ├── inference_profiler.py      # Method 8: Hiệu năng suy luận, KV-Cache & chi phí
│   │   ├── adversarial_security_fuzzer.py # Method 9: Tác chiến an ninh & bẻ khóa hộp cát
│   │   ├── propositional_rag_verifier.py # Method 10: Xác thực hình thức mệnh đề RAG Triad
│   │   ├── comprehensive_evaluator.py # Bộ điều phối tuần tự toàn diện 10 phương pháp
│   │   ├── multi_scenario_comparator.py # Bộ đối chiếu 21 suites trên 5 kịch bản
│   │   ├── s5_evolution_tracker.py    # Bộ theo dõi bước nhảy năng lực lũy tiến của S5
│   │   └── reports/                   # Thư mục lưu trữ báo cáo đối chiếu chuyên biệt
│   └── history/                       # Evolution History: Lưu vết tự học & sổ cái tiến hóa
│       ├── records.jsonl              # 60 mốc sự kiện tiến hóa máy đọc (append-only)
│       ├── user_corrections.jsonl     # Lưu vết chi tiết các lần người dùng đính chính
│       ├── s5_evolution_ledger.jsonl  # Sổ cái lịch sử tiến hóa lũy tiến của S5
│       └── benchmark_runs/            # Sổ cái index các phiên kiểm định diện rộng
├── bot-tele/                          # Bot Telegram (@belp_harness_bot) phát broadcast kết quả
├── docs/                              # Tài liệu đặc tả kiến trúc & hướng dẫn triển khai
│   ├── BENCHMARK_SPECIFICATION.md     # Đặc tả 10 phương pháp, 20 bộ benchmark, 10 Tiers
│   ├── ARCHITECTURE.md                # Sơ đồ kiến trúc tổng thể 8 công đoạn
│   ├── CONTRASTIVE_PROPOSE_PROBE_COMPOSE.md # Động cơ tương phản K=3 & lai ghép H*
│   └── SKILL_EVALUATION_METRICS.md    # Bảng điểm 5 trục & Cổng tiến hóa Pareto
├── tests/                             # Bộ kiểm thử tự động 57 Unit Tests (100% Pass)
├── AGENTS.md                          # Bundle quy chuẩn nén cho Antigravity AI Agent
├── AGENTS_LEARNING.md                 # Sổ cái ghi nhớ các sai lầm quá khứ (0% lặp lại)
└── README.md
│   │   ├── config.json                # Cấu hình ngưỡng (thresholds) tập trung không cần sửa code
│   │   ├── evaluate_ambiguity.py      # Đo lường ma trận GSCA & Điểm mơ hồ
│   │   ├── ast_safety_guard.py        # Quét AST tĩnh chống import độc & suppress directive
│   │   ├── diagnostic_condenser.py    # Pass-by-reference condenser trích xuất 3 dòng traceback
│   │   ├── regression_benchmarks.py   # Golden Benchmarks kiểm chuẩn hồi quy độc lập
│   │   └── record_learning.py         # Công cụ tự động ghi nhật ký tiến hóa vào agy/history/
│   ├── history/                       # Evolution History: Lưu vết tự học & đính chính
│   │   ├── records.jsonl              # Nhật ký sự kiện máy đọc (append-only)
│   │   ├── user_corrections.jsonl     # Lưu vết chi tiết các lần người dùng đính chính
│   │   └── README.md                  # Bảng tổng hợp lịch sử tiến hóa (Changelog)
│   └── workflows/                     # Control Plane: Workflow Playbooks (.md)
│       ├── README.md                  # Hướng dẫn tổng thể vòng đời workflow & ma trận skills
│       ├── 01-requirements-analysis.md # Công đoạn 1: Khám phá & phân tích (Skills: rea, notebooklm, dispatch)
│       ├── 02-architecture-planning.md # Công đoạn 2: Kiến trúc & lập kế hoạch (Skills: antigravity-workflows, writing-skills)
│       ├── 03-ui-ux-design.md         # Công đoạn 3: UI/UX & Frontend (Skills: ui-ux-pro-max, frontend-design, design-it, ui-style)
│       ├── 04-backend-storage.md      # Công đoạn 4: Dữ liệu & Lưu trữ (Skills: data-storage-consistency)
│       ├── 05-implementation-tdd.md   # Công đoạn 5: Thực thi & TDD (Skills: windows-shell-reliability, powershell-windows, gpu-server-management)
│       ├── 06-verification-quality-gate.md # Công đoạn 6: Kiểm chứng & Gate (Skills: agy-auto, windows-shell-reliability)
│       ├── 07-deployment-infrastructure.md # Công đoạn 7: Triển khai & Release (Skills: cloudflare-pages, cloudflare-zero-trust)
│       ├── 08-self-improving-evolution.md # Công đoạn 8: Tự cải tiến & Tiến hóa (Skills: skill-evolution, writing-skills, agy-auto)
│       ├── self-improving.md          # Composite: Điều phối chu trình tự cải tiến
│       └── feature-development.md     # Composite: Chuẩn phát triển tính năng mới
├── docs/                              # Tài liệu kiến trúc và hướng dẫn
│   ├── ARCHITECTURE.md                # Kiến trúc tổng thể Self-Improving Agent
│   └── TASKS.md                       # Kế hoạch phát triển
├── bundle.js                          # Script tự động gom agy/rules & skills -> AGENTS.md
├── AGENTS.md                          # Bundle quy chuẩn nén cho Antigravity & Codex
└── install.sh                         # Script cài đặt symlink trên máy phát triển
```

---

## 2. Các Thành Phần Cốt Lõi Trong `agy/`

### 2.1. Rules (Semantic Memory — Always Active)
Các ràng buộc và lệnh cấm Agent bắt buộc phải tuân theo:
- **Tài liệu trước (Documentation First)**: Cập nhật docs trước khi code.
- **GSCA Matrix**: Bắt buộc xác định rõ Goal, Scope, Constraints, Acceptance Criteria. Nếu thiếu, dùng `ask_question` làm rõ trước khi sửa code.
- **Chốt chặn chất lượng**: Cấm `@ts-ignore`, cấm linter suppress, cấm xóa assertion để test pass giả tạo.
- **Quy chuẩn UI**: Bắt buộc 100% sử dụng `belp-ui-kit`, cấm thẻ HTML thuần (`button`, `input`), cấm inline styles.

### 2.2. Skills (Procedural Memory — On-Demand Execution)
- `skill-evolution`: Cho phép Agent tự phát hiện khoảng trống tri thức, tự sinh công cụ mới kèm unit test, chạy thử trong Sandbox và thăng cấp vào kho kỹ năng nếu vượt qua kiểm chuẩn.
- `data-storage-consistency`: Hướng dẫn chi tiết về Optimistic Locking, UUIDv7, Idempotency và Outbox Pattern.
- `ui-style`: Catalog component mẫu của `belp-ui-kit`, dark/light mode sync, Toast feedback và ConfirmDialog.

### 2.3. Workflows (Control Plane — Hướng Dẫn Điều Phối .md)
Tập hợp các tài liệu hướng dẫn (`.md`) quy chuẩn từng bước cho Agent, đi kèm ma trận kỹ năng chuyên trách cho từng công đoạn:
- **`README.md`**: File hướng dẫn tổng quan vòng đời phát triển phần mềm, quy định rõ từng công đoạn và các skills đi kèm.
- **8 Công đoạn chuyên trách**:
  1. `01-requirements-analysis.md`: Khám phá & phân tích (Skills: `reverse-engineer-anything`, `notebooklm`, `dispatch`).
  2. `02-architecture-planning.md`: Kiến trúc & lập kế hoạch (Skills: `antigravity-workflows`, `writing-skills`).
  3. `03-ui-ux-design.md`: Thiết kế UI/UX & Frontend (Skills: `ui-ux-pro-max`, `frontend-design`, `design-it`, `ui-style`).
  4. `04-backend-storage.md`: Dữ liệu & Lưu trữ (Skills: `data-storage-consistency`).
  5. `05-implementation-tdd.md`: Thực thi & TDD (Skills: `windows-shell-reliability`, `powershell-windows`, `gpu-server-management`).
  6. `06-verification-quality-gate.md`: Kiểm chứng chất lượng & Gate (Skills: `agy-auto`, `windows-shell-reliability`).
  7. `07-deployment-infrastructure.md`: Triển khai & Hạ tầng (Skills: `cloudflare-pages`, `cloudflare-zero-trust`).
  8. `08-self-improving-evolution.md`: Tự cải tiến & Tiến hóa kỹ năng (Skills: `skill-evolution`, `writing-skills`, `agy-auto`).
- **Composite Workflows**:
  - `self-improving.md`: Chu trình 5 pha tự hoàn thiện, phân tích ma trận GSCA, TDD và đánh giá lỗ hổng năng lực (Capability Gap).
  - `feature-development.md`: Quy trình chuẩn hóa phát triển tính năng mới từ Documentation First, UI `belp-ui-kit` đến kiểm chứng thực tế.

### 2.4. Deterministic Evaluators (`agy/eval/` — Chống Reward Hacking)
Bộ công cụ Python độc lập chịu trách nhiệm các tác vụ đo lường độ chính xác cao (mọi ngưỡng và tham số đều có thể điều chỉnh tại **`agy/eval/config.json`** mà không cần sửa code):
- **`config.json`**: Cấu hình tập trung ngưỡng mơ hồ (`0.55`/`0.35`), trọng số GSCA, danh sách module bị cấm và danh mục Golden Benchmarks.
- **`evaluate_ambiguity.py`**: Tính điểm mơ hồ GSCA (Ambiguity Score $\in [0.0, 1.0]$) theo thuật toán tất định; tự động siết chặt ngưỡng khi có đính chính.
- **`ast_safety_guard.py`**: Quét cây cú pháp trừu tượng (AST) để phát hiện và chặn đứng import module nguy hiểm, chỉ thị `@ts-ignore` và test rỗng.
- **`diagnostic_condenser.py`**: Bóc tách chẩn đoán lỗi Pass-by-Reference, thu gọn log 10.000 dòng thành JSON 300 byte, tiết kiệm 99% token.
- **`regression_benchmarks.py`**: Khung kiểm chuẩn Golden Regression Benchmarks chạy độc lập trên tiến trình con, bảo đảm Zero-Regression trước khi thăng cấp skill mới.

### 2.5. Evolution History (`agy/history/` — Lưu Vết Tiến Hóa)
Toàn bộ lịch sử các lần tự học, người dùng đính chính và cập nhật hạ tầng được ghi lại vĩnh viễn:
- **`records.jsonl`**: Bản ghi sự kiện máy đọc (append-only log).
- **`user_corrections.jsonl`**: Chi tiết các lần người dùng đính chính để nạp vào Episodic Memory.
- **`README.md`**: Bảng tổng hợp lịch sử tiến hóa (Changelog) giúp con người tra cứu và đối soát.
- **`agy/eval/record_learning.py`**: Công cụ CLI tự động hóa việc ghi nhận sự kiện tiến hóa.

---

## 3. Cách Biên Dịch & Đồng Bộ

Khi chỉnh sửa bất kỳ rule nào trong `agy/rules/` hoặc skill trong `agy/skills/`:

```bash
# Tạo lại file bundle AGENTS.md
node bundle.js

# Hoặc chạy script cài đặt tự động (Linux/macOS)
./install.sh
```

---

## 4. Cam Kết Chất Lượng
- **Không phá vỡ tương thích (Zero Regression)**.
- **Hoàn toàn Native trên Antigravity** — không cần thêm tiến trình phụ hay wrapper trung gian.
