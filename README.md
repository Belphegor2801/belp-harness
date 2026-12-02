# Native Antigravity Harness
## Kho Tri Thức, Quy Chuẩn & Luồng Điều Phối Cho AI Agent Tự Hoàn Thiện

Kho lưu trữ chuẩn hóa Harness cho **Antigravity AI Agent**, kết hợp chặt chẽ giữa **Quy tắc bất biến (Semantic Rules)**, **Kỹ năng thủ tục (Procedural Skills)**, và **Luồng điều phối tự tiến hóa (Workflows)** mà không cần xây dựng thêm bất kỳ wrapper hay server bên ngoài nào.

> [!NOTE]
> **Tuyên bố minh bạch học thuật & nguồn gốc:**  
> Repo này là một bản tổng hợp, chuẩn hóa và đóng gói thực thi trên nền tảng **Google Antigravity**. Lõi tự học đệ quy và cơ chế Propose – Probe – Compose được kế thừa từ công trình nghiên cứu **Harness²** (Google Cloud AI Research & Northwestern University, 2026), kết hợp cùng các khung kiến trúc chuẩn mực như **CoALA** (TMLR 2024), **ACE** (2025) và **SWE-agent** (NeurIPS 2024).

---

## 1. Cơ Sở Lý Thuyết & Danh Mục Trích Dẫn Học Thuật (Literature Citations)

Toàn bộ các thành phần kiến trúc trong kho lưu trữ này được xây dựng trên các công trình nghiên cứu đã công bố:

| Thành Phần Kiến Trúc | Bài Báo Gốc & Tác Giả | Đơn Vị Công Bố / Kỷ Yếu | Đóng Góp Được Kế Thừa |
| :--- | :--- | :--- | :--- |
| **Lõi Tự Học Đệ Quy (Scaffolding Evolution)** | **"Harness²: Recursive Agent Harnessing for an Open World"**<br/>*Ruiyao Xu, Yanfei Chen, ..., Chen-Yu Lee, Tomas Pfister* | [arXiv:2610.14224](https://arxiv.org/abs/2610.14224) (2026)<br/>Google Cloud AI Research & Northwestern Univ | Giữ nguyên trọng số mô hình (Frozen Weights), tiến hóa giàn giáo qua chu trình **Propose ➔ Probe ➔ Compose**, tối ưu Pareto đa mục tiêu. |
| **Tam Giác Điều Phối Ngữ Cảnh (Context Triad)** | **"Agentic Context Engineering (ACE)"** | ACE Architecture (2025) | Bộ ba tác tử điều phối ngữ cảnh nhận thức: **Context Generator** (nạp ngữ cảnh), **Context Reflector** (soi chiếu lỗi), **Context Curator** (chắt lọc & thăng cấp tri thức). |
| **Hệ Thống 3 Tầng Bộ Nhớ Phân Cấp** | **"Cognitive Architectures for Language Agents (CoALA)"**<br/>*Sumers, Yao, Narasimhan, Griffiths* | [TMLR 2024 / arXiv:2309.02427](https://arxiv.org/abs/2309.02427)<br/>Princeton University | Phân vùng nhận thức rõ ràng: **Working Memory** (ngữ cảnh tức thời), **Episodic Memory** (lịch sử đính chính), **Semantic Memory** (quy tắc tĩnh), **Procedural Memory** (kỹ năng thao tác). |
| **Giao Diện Tác Nhân & Giàn Giáo Thực Thi** | **"SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering"**<br/>*Yang, Jimenez, Wettig, et al.* | [NeurIPS 2024 / arXiv:2405.15793](https://arxiv.org/abs/2405.15793)<br/>Princeton University | Giàn giáo ACI: Bắt lỗi cú pháp tại chỗ, linter-in-the-loop, giới hạn phạm vi thư mục, kiểm soát shell thực thi tin cậy. |
| **Tự Học Qua Phản Tư & Thư Viện Kỹ Năng** | **"Reflexion: Language Agents with Verbal Reinforcement Learning"** (Shinn et al., NeurIPS 2023)<br/>**"Voyager: An Open-Ended Embodied Agent with LLMs"** (Wang et al., NeurIPS 2023) | [arXiv:2303.11366](https://arxiv.org/abs/2303.11366)<br/>[arXiv:2305.16291](https://arxiv.org/abs/2305.16291) | Chuyển đổi lỗi môi trường thành phản tư bằng lời (Verbal Reflection) và kết tinh thành thư viện kỹ năng có khả năng kiểm thử. |
| **Mở Rộng Tính Toán Khi Suy Luận** | **"Scaling LLM Test-Time Compute Optimally"** (Snell et al., DeepMind 2024)<br/>**"Large Language Monkeys: Repeated Sampling"** (Brown et al., 2024) | [arXiv:2408.03314](https://arxiv.org/abs/2408.03314)<br/>[arXiv:2407.21787](https://arxiv.org/abs/2407.21787) | Tăng cường tính toán tại thời điểm suy luận thông qua tìm kiếm có kiểm định (search against verifiers) và lấy mẫu đa biến thể đối trọng. |
| **Chống Hiện Tượng LLM Tự Chấm Điểm Ảo** | **"Scaling Laws for Reward Model Overoptimization"**<br/>*Gao, Schulman, Hilton (OpenAI)* | [ICML 2023 / arXiv:2210.10760](https://arxiv.org/abs/2210.10760) | Hiện tượng Reward Hacking (Định luật Goodhart): Bắt buộc dùng trình kiểm định tất định bằng Python / AST / Exit Code 0 thay cho LLM tự chấm điểm. |

---

## 2. Phần Đóng Góp Thực Tế Của Repo

Repo tập trung giải quyết việc đưa các lý thuyết trên vào vận hành thực tế hàng ngày trên Google Antigravity:

1. **Khung 3 Trục Đột Biến Trực Giao Khi Bế Tắc:**
   - Khi gặp bế tắc (≥ 2 lần lỗi liên tiếp), chia thành 3 biến thể độc lập:
     * **Semantic Axis (Trục 1):** Bổ sung luật cấm hoặc checklist trong `agy/rules/`.
     * **Procedural Axis (Trục 2):** Viết tool/script Python kiểm tra tĩnh tất định trong `agy/skills/`.
     * **Structural Axis (Trục 3):** Tách pha điều phối (Maker ≠ Checker) trong workflow.
   - Thử nghiệm trên nhánh sandbox cách ly (`workspace="branch"`) và chọn biến thể gọn gàng nhất theo nguyên lý Dao cạo Ockham.
2. **Hai Phép Thử Phân Định Local vs. Global Memory:**
   - *Phép thử 1 (Nghiệp vụ vs. Kỹ thuật):* Đổi ngôn ngữ/framework mà luật vẫn đúng $\to$ **Nghiệp vụ** (`docs/domain/rules/`); ngược lại $\to$ **Kỹ thuật** (`agy/rules/`).
   - *Phép thử 2 (Phạm vi):* Chỉ đúng cho dự án hiện tại $\to$ **Local**; đúng cho mọi dự án $\to$ **Global**.
   - *Nguyên tắc an toàn cục bộ (Local-First):* Khi chưa chắc chắn, mặc định lưu vào Local để bảo vệ Global Memory khỏi bị ô nhiễm.
3. **Cổng Kiểm Định Chất Lượng Cho Chính Các Rule:**
   - Cấm từ ngữ mơ hồ, chung chung trong quy tắc ("optimal", "reasonable", "maybe"...).
   - Bắt buộc mỗi rule mới phải đi kèm ít nhất một cơ chế kiểm chứng chạy được trên máy (lệnh test, ràng buộc DB, script Python).

---

## 3. Cấu Trúc Kho Lưu Trữ

```
harness/
├── agy/                               # Antigravity Native Harness Assets
│   ├── rules/                         # Semantic Memory: Quy chuẩn hành vi & kiến trúc
│   │   ├── 00-general.md              # Mandatory workflow, Quality gates, Testing, Verification
│   │   ├── 05-skill-usage.md          # Nguyên tắc kích hoạt và sử dụng skill
│   │   ├── 10-security.md             # Bảo mật dữ liệu, Secret & Quy chuẩn Git
│   │   ├── 20-language-architecture.md# Ngôn ngữ Anh/Việt, SOLID, Clean Architecture
│   │   ├── 30-data-storage-consistency.md # Chuẩn số thập phân, UTC, Schema Migration
│   │   ├── 40-ui-style.md             # Thư viện UI belp-ui-kit, localized loading, Toast
│   │   └── 50-self-improving-agent.md # Kiến trúc Self-Improving Agent (GSCA, Sandbox, Benchmarks)
│   ├── skills/                        # Procedural Memory: Kỹ năng có thể gọi độc lập
│   │   ├── data-storage-consistency/  # Chi tiết kiểm soát nhất quán dữ liệu
│   │   ├── ui-style/                  # Quy chuẩn thiết kế component Belp UI Kit
│   │   └── skill-evolution/           # Kỹ năng tự sinh và thẩm định skill mới
│   ├── eval/                          # Deterministic Evaluators (Python Chống Reward Hacking)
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

### 4.5. Evolution History (`agy/history/` — Lưu Vết Tiến Hóa)
Toàn bộ lịch sử các lần tự học, người dùng đính chính và cập nhật hạ tầng được ghi lại vĩnh viễn:
- **`records.jsonl`**: Bản ghi sự kiện máy đọc (append-only log).
- **`user_corrections.jsonl`**: Chi tiết các lần người dùng đính chính để nạp vào Episodic Memory.
- **`README.md`**: Bảng tổng hợp lịch sử tiến hóa (Changelog) giúp con người tra cứu và đối soát.
- **`agy/eval/record_learning.py`**: Công cụ CLI tự động hóa việc ghi nhận sự kiện tiến hóa.

---

## 5. Đo Lường Thực Nghiệm: Phân Định Giữa Giả Lập & Chạy Thật (Live Execution)

Để đảm bảo tính trung thực khoa học tuyệt đối, hệ thống phân định rõ hai trạng thái đo lường:

1. **Bản Mô Phỏng Cũ (`benchmark_runner.py` / `multi_scenario_comparator.py`):**
   - *Bản chất:* Trả chuỗi giả lập viết sẵn theo `task_id` hoặc tính điểm dựa trên hàm băm giả định (Deterministic Synthetic Projection).
   - *Mục đích:* Dùng để kiểm thử chức năng hiển thị báo cáo hoặc chạy CI nhanh mà không tốn token/chi phí API.
   - *Cảnh báo:* Các con số từ bản mô phỏng này **không phản ánh năng lực thực tế** của mô hình AI.

2. **Hệ Thống Kiểm Chuẩn Chạy Thật (`live_benchmark_runner.py`):**
   - *Bản chất:* 100% gọi mô hình thật qua Antigravity CLI (`agy -p --output-format json --model gemini-3.8-flash-low`), chạy kiểm thử Python thật, parse kết quả và bắt token trực tiếp từ metadata API (`usage.input_tokens`, `usage.output_tokens`).
   - *Bảo đảm an toàn tài nguyên:* Tự động xóa sạch test session tạm ngay sau mỗi bài toán, có cơ chế backoff khi chạm giới hạn tần suất API, hỗ trợ resume từ checkpoint để không lãng phí token.
   - *Vị trí báo cáo thật:* Toàn bộ kết quả chạy thực nghiệm được lưu bất biến theo từng run ID tại `agy/history/live_runs/live_<run_id>.jsonl` và `report_<run_id>.md`.

---

## 6. Cách Biên Dịch & Đồng Bộ

Khi chỉnh sửa bất kỳ rule nào trong `agy/rules/` hoặc skill trong `agy/skills/`:

```bash
# Tạo lại file bundle AGENTS.md
node bundle.js

# Hoặc chạy script cài đặt tự động (Linux/macOS)
./install.sh
```

---

## 7. Cam Kết Chất Lượng
- **Không phá vỡ tương thích (Zero Regression)**.
- **Hoàn toàn Native trên Antigravity** — không cần thêm tiến trình phụ hay wrapper trung gian.
