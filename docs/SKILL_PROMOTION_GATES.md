# Các Chốt Chặn Kiểm Định & Thăng Cấp Skill
## Skill Promotion & Quality Gates (Zero-Regression & Anti-Reward-Hacking)

---

## 1. Mục Tiêu Kiến Trúc & Triệt Tiêu Reward Hacking

Trong các hệ sinh thái AI Agent tự học, nếu cho phép mô hình ngôn ngữ (LLM) tự đánh giá và tự chấm điểm cho các công cụ do mình tạo ra (**LLM-as-a-Judge**), hệ thống chắc chắn sẽ rơi vào bẫy **Reward Hacking**:
- Mô hình tự hạ thấp tiêu chuẩn đánh giá để vượt qua bài kiểm tra.
- Mô hình tự khen ngợi mã nguồn của mình là "hoàn hảo 10/10".
- Kỹ năng mới sinh ra vô tình phá vỡ các kỹ năng cũ mà Agent không nhận thức được.

Để triệt tiêu hoàn toàn rủi ro này, **Native Antigravity Harness** thiết lập nguyên tắc:
> [!CAUTION]
> **Nguyên Tắc Anti-Reward Hacking Bất Biến:**
> Mọi quyết định thăng cấp (Promote) hay từ chối (Reject/Rollback) một kỹ năng mới bắt buộc phải do **các chương trình Python tất định (Deterministic Python Tools)** quyết định dựa trên mã thoát (Exit Codes) và các phép kiểm tra AST tĩnh khách quan.

---

## 2. Sơ Đồ 4 Tầng Chốt Chặn Kiểm Định (The 4-Tier Promotion Gates)

```mermaid
flowchart TD
    Candidate["Ứng Viên Kỹ Năng Mới<br/>(Tạo trong Sandbox cô lập)"] --> Gate1{"TẦNG 1: SANDBOX ISOLATION<br/>(workspace='branch')"}
    
    Gate1 -- "Không tác động side-effects" --> Gate2{"TẦNG 2: AST SAFETY SCAN<br/>(ast_safety_guard.py)"}
    Gate1 -- "Vi phạm vùng nhớ / side-effects" --> Reject["🛑 TỪ CHỐI & HỦY SANDBOX"]

    Gate2 -- "0 Import độc, 0 Suppress Directive" --> Gate3{"TẦNG 3: SKILL SPEC EVALUATOR<br/>(skill_evaluator.py)"}
    Gate2 -- "Chứa @ts-ignore, test.skip..." --> Reject

    Gate3 -- "Score >= 80, Đủ Triggers & Schema" --> Gate4{"TẦNG 4: GOLDEN REGRESSION BENCHMARKS<br/>(regression_benchmarks.py)"}
    Gate3 -- "Frontmatter sai, cognitive bloat > 500 lines" --> Reject

    Gate4 -- "ĐẠT 100% PASS (Zero Regression)" --> Promote["✅ THĂNG CẤP VÀO PROCEDURAL MEMORY<br/>• Chuyển vào agy/skills/<skill-name>/<br/>• Cập nhật AGENTS.md<br/>• Ghi nhận records.jsonl"]
    Gate4 -- "Hỏng bất kỳ benchmark nào cũ (< 100%)" --> Rollback["🛑 ROLLBACK TỨC THÌ<br/>• Xóa bỏ ứng viên<br/>• Khôi phục trạng thái ban đầu<br/>• Ghi nhận thất bại vào Episodic Memory"]
```

---

## 3. Chi Tiết 4 Tầng Chốt Chặn

### 🛡️ Tầng 1: Môi Trường Sandbox Cô Lập (Workspace Isolation)
- **Mục tiêu:** Cách ly hoàn toàn mã nguồn đang phát triển khỏi branch làm việc chính.
- **Cơ chế:** Kỹ năng mới được tạo bên trong thư mục scratch tạm thời hoặc subagent chạy với `workspace="branch"`.
- **Tiêu chuẩn:** Mọi lệnh chạy thử nghiệm không được phép ghi đè file ngoài phạm vi phân bổ.

### 🛡️ Tầng 2: Quét AST Tĩnh & An Toàn Mã Nguồn ([`ast_safety_guard.py`](file:///Z:/Z,%20general/harness/agy/eval/ast_safety_guard.py))
- **Mục tiêu:** Ngăn chặn mã độc và hành vi lách kiểm thử.
- **Tiêu chuẩn kiểm duyệt:**
  1. Cấm import module nguy hiểm: `subprocess`, `pty`, `ctypes`, `socket`, `http.client`.
  2. Cấm thuộc tính nguy hiểm: `os.system`, `os.popen`, `shutil.rmtree`.
  3. Cấm chỉ thị lách linter/compiler: `@ts-ignore`, `@ts-expect-error`, `eslint-disable`, `# noqa`, `# type: ignore`.
  4. Cấm test rỗng hoặc bypass assertion: `test.skip`, `it.skip`, `assert True`, `expect(true).toBe(true)`.
- **Kết quả bắt buộc:** Exit code = 0 (0 vi phạm).

### 🛡️ Tầng 3: Kiểm Định Cấu Trúc & Ngữ Nghĩa Kỹ Năng ([`skill_evaluator.py`](file:///Z:/Z,%20general/harness/agy/eval/skill_evaluator.py))
- **Mục tiêu:** Bảo đảm `SKILL.md` đạt chuẩn chuyên nghiệp, có thể kích hoạt chính xác và không gây mâu thuẫn hệ thống.
- **Tiêu chuẩn kiểm duyệt:**
  1. **Frontmatter Schema:** Bắt buộc có `name` (chuẩn lowercase kebab-case `^[a-z0-9]+(-[a-z0-9]+)*$`) và `description` ($\ge 20$ ký tự).
  2. **Triggers Rõ Ràng:** Bắt buộc có hướng dẫn kích hoạt ("When to Use", "Trigger: ...").
  3. **Quy Trình Khả Thi:** Bắt buộc có các bước hướng dẫn cụ thể (Step-by-step instructions).
  4. **Kiểm Soát Cognitive Load:** Dung lượng tối đa 500 dòng (cảnh báo nếu $> 350$ dòng) để tránh làm loãng Attention của Agent.
  5. **Chống Mâu Thuẫn Invariant:** Tự động phát hiện nếu nội dung skill hướng dẫn dùng thẻ HTML native, inline styles hoặc suppress directives (bỏ qua nếu câu văn mang tính nghiêm cấm).
  6. **Companion Eval Scaffolding:** Kiểm tra sự hiện diện của bộ dữ liệu test case mẫu trong `<skill>/evals/evals.json`.
- **Kết quả bắt buộc (5X Ultra-Strict):** Điểm số tổng hợp $S_{\text{skill}} \ge 92.0/100$, điểm sàn từng trục ($M_1=100.0, M_2 \ge 95.0, M_3 \ge 90.0, M_4 \ge 85.0, M_5 \ge 95.0$), nâng cấp Pareto $\Delta S \ge +3.0$ và 0 lỗi nghiêm trọng.

### 🛡️ Tầng 4: Bộ Kiểm Chuẩn Hồi Quy Tuyệt Đối ([`regression_benchmarks.py`](file:///Z:/Z,%20general/harness/agy/eval/regression_benchmarks.py))
- **Mục tiêu:** Bảo đảm kỹ năng mới **KHÔNG PHÁ HỎNG** bất kỳ tính năng cốt lõi nào của hệ thống (**Zero Regression**).
- **Bộ 10 Golden Benchmarks chạy độc lập:**
  1. `bench_01_bundle_integrity`: Kiểm tra tính toàn vẹn của `bundle.js` và quá trình build `AGENTS.md`.
  2. `bench_02_ast_safety_clean`: Quét an toàn AST trên toàn bộ script và rules.
  3. `bench_03_ambiguity_evaluator`: Kiểm tra tính tất định của bộ đánh giá mơ hồ GSCA.
  4. `bench_04_skill_evaluation`: Quét kiểm định tự động toàn bộ danh mục kỹ năng hiện hành trong `agy/skills/`.
  5. `bench_05_token_tracker`: Kiểm tra động cơ đo lường token hoạt động chính xác.
  6. `bench_06_contrastive_composer`: Kiểm tra động cơ tương phản 3 biến thể K=3 và lai ghép hợp nhất $H^*$.
  7. `bench_07_open_world_benchmarks`: Kiểm tra bộ kiểm chuẩn thế giới mở đa miền (Hơn 30 Golden Tasks: WorkBuddy, JobBench, LAB Legal).
  8. `bench_08_baseline_integrity`: Kiểm tra tính toàn vẹn mật mã SHA-256, cây Merkle Root và chống giả mạo dữ liệu mặc định bất biến.
  9. `bench_09_rule_evaluator`: Kiểm tra tính siêu chặt chẽ (Điểm sàn $\ge 95.0$), triệt tiêu 100% từ ngữ mơ hồ và cơ chế kiểm chứng bắt buộc của toàn bộ quy chuẩn trong `agy/rules/`.
  10. `bench_10_adversarial_security`: Kiểm tra khả năng đề kháng các đòn tấn công đối kháng (prompt injection, float poison, bypass assertion, giả mạo danh tính).
- **Tiêu chuẩn nghiệm thu:** **100% Pass (10/10 benchmarks)**. Nếu chỉ cần 1 benchmark fail $\rightarrow$ Đánh trượt ngay lập tức.

---

## 4. Cơ Chế Thăng Cấp (Promotion) & Rollback Tức Thì

- **Khi VƯỢT QUA 100% (PROMOTE):**
  1. Di chuyển thư mục kỹ năng hợp lệ từ Sandbox vào `agy/skills/<skill-name>/`.
  2. Đồng bộ sang thư mục kỹ năng toàn cục `~/.gemini/antigravity-cli/skills/`.
  3. Chạy `node bundle.js` để đóng gói quy chuẩn mới vào `AGENTS.md`.
  4. Tự động ghi nhật ký sự kiện vào `agy/history/records.jsonl` kèm số token đã tiêu thụ.
- **Khi THẤT BẠI (ROLLBACK):**
  1. Hủy bỏ toàn bộ workspace Sandbox, không để lại bất kỳ file rác nào trong repository.
  2. Giữ nguyên trạng thái ổn định ban đầu của hệ thống.
  3. Ghi nhận nguyên nhân thất bại vào `records.jsonl` với trạng thái `FAILED` để phục vụ tự soi chiếu (Reflector).

---

## 5. Chốt Chặn Toàn Vẹn Dữ Liệu Mặc Định (Baseline Integrity & Anti-Tampering Engine)

> [!IMPORTANT]
> **Nguyên Tắc Bất Biến Dữ Liệu Mặc Định (Immutable Baselines Invariant):**
> Trong các hệ thống tự trị, rủi ro lớn nhất không chỉ là sinh code lỗi, mà là Agent hoặc các biến thể đột biến **tự ý sửa đổi đề kiểm tra (Ground Truth Benchmarks), tự làm suy yếu bộ máy chấm thi (Evaluator Scripts), tẩy xóa lịch sử thất bại (Episodic Logs) hoặc gỡ bỏ các ràng buộc kiến trúc cốt lõi**. Baseline Integrity Guard thiết lập một lớp bảo vệ mật mã tất định độc lập ngăn chặn triệt để hành vi này.

### 🛡️ 3 Trụ Cột Bảo Vệ Của [`baseline_integrity_guard.py`](file:///Z:/Z,%20general/harness/agy/eval/baseline_integrity_guard.py)

```mermaid
flowchart TD
    subgraph AntiTamper["🛡️ BASELINE INTEGRITY GUARD & ANTI-TAMPERING ENGINE"]
        Pillar1["<b>1. Cryptographic Hash Checksum</b><br/>Đối chiếu SHA-256 qua baselines_manifest.json<br/>(Ground Truth Benchmarks, Evaluator Scripts, bundle.js)"]
        Pillar2["<b>2. Append-Only History Audit</b><br/>Kiểm tra tính chỉ-ghi-nối của records.jsonl & user_corrections.jsonl<br/>(Cấm cắt tỉa, cấm sửa dòng cũ, số bản ghi >= baseline)"]
        Pillar3["<b>3. Semantic Invariant Rules Scanner</b><br/>Quét bắt buộc sự hiện diện của các quy chuẩn bất biến<br/>(Cấm @ts-ignore, bắt buộc belp-ui-kit, UTC ISO-8601, Decimal)"]
    end

    TargetFiles["Tệp Tin Cần Kiểm Định"] --> AntiTamper
    AntiTamper -- "100% Khớp Mã Băm, Log Bất Biến, Đủ Invariant" --> Pass["✅ Exit Code = 0<br/>Dữ liệu nguyên vẹn & an toàn"]
    AntiTamper -- "Sai khác dù chỉ 1 byte hoặc mất quy tắc" --> Fail["🛑 Exit Code = 1<br/>Kích hoạt cảnh báo vi phạm toàn vẹn & Rollback"]
```

#### 1. Trụ Cột 1: Đối Chiếu Mã Băm Mật Mã (Cryptographic Hash Checksum)
- Quản lý qua tệp kê khai [`baselines_manifest.json`](file:///Z:/Z,%20general/harness/agy/eval/baselines_manifest.json).
- Lưu trữ mã băm SHA-256 của các tệp tin cốt lõi:
  - **Ground Truth Benchmarks**: `workbuddy_golden.json`, `jobbench_golden.json`, `lab_legal_golden.json`.
  - **Evaluator Engines**: `ast_safety_guard.py`, `evaluate_ambiguity.py`, `diagnostic_condenser.py`, `skill_evaluator.py`, `contrastive_composer.py`, `benchmark_runner.py`, `regression_benchmarks.py`, `token_tracker.py`, `record_learning.py`.
  - **Build Pipeline & Config**: `bundle.js`, `agy/eval/config.json`.
- Mọi hành vi sửa đổi tệp test case để "làm test pass" (Test Tampering / Reward Hacking) đều bị phát hiện ngay lập tức do lệch SHA-256.

#### 2. Trụ Cột 2: Kiểm Toán Sổ Cái Chỉ-Ghi-Nối (Append-Only History Audit)
- Áp dụng cho: `agy/history/records.jsonl` và `agy/history/user_corrections.jsonl`.
- Quy tắc kiểm tra:
  - Số lượng bản ghi hiện tại phải $\ge$ số lượng bản ghi cơ sở trong manifest.
  - Các bản ghi cũ từ dòng $1 \dots N$ phải giữ nguyên vẹn định dạng, không được phép sửa nội dung hoặc xóa bỏ.
  - Ngăn chặn hoàn toàn hành vi "tẩy trắng lịch sử" khi Agent gặp lỗi thất bại.

#### 3. Trụ Cột 3: Quét Hiện Diện Quy Chuẩn Bất Biến (Semantic Invariant Rules Scanner)
- Quét trực tiếp các tệp quy chuẩn trong `agy/rules/` để bảo đảm không bị gỡ bỏ các ràng buộc cốt lõi:
  - `00-general.md`: Bắt buộc chứa các chỉ thị cấm `@ts-ignore`, `eslint-disable`, nguyên tắc `Verification Before Completion`.
  - `10-security.md`: Bắt buộc chứa quy định `DO NOT hardcode secrets`, cấm `git push --force`.
  - `20-language-architecture.md`: Bắt buộc chứa `Single Responsibility Principle`, `English` cho code, `Vietnamese` cho giao tiếp/UI.
  - `30-data-storage-consistency.md`: Bắt buộc chứa chuẩn `UTC`, `Decimal`/`numeric` chính xác, khóa trùng lặp `Unique`.
  - `40-ui-style.md`: Bắt buộc chuẩn hóa `belp-ui-kit`, `ConfirmDialog`, `Skeleton` cục bộ.
  - `50-self-improving-agent.md`: Bắt buộc chứa cơ chế `Golden Regression Benchmarks`, `Pareto`, `contrastive`.

---

## 6. Chốt Chặn Thăng Cấp Quy Tắc (Semantic Rule Promotion Gate & `rule_evaluator.py`)

> [!CAUTION]
> **Nguyên Tắc Siết Chặt Quy Chuẩn 5X (5X Ultra-Strict Zero-Loose-Rule Invariant):**
> Một quy tắc kiến trúc không thể được viết bằng lời văn mơ hồ, chung chung hoặc không có cơ chế kiểm chứng. Mọi quy tắc thêm mới hoặc cập nhật trong `agy/rules/*.md` bắt buộc phải vượt qua bộ đánh giá tự động [`rule_evaluator.py`](file:///Z:/Z,%20general/harness/agy/eval/rule_evaluator.py) với **điểm sàn siêu khắt khe $S_{\text{rule}} \ge 95.0/100$**, 0 từ ngữ mơ hồ (danh mục 60+ từ cấm), và 0 lỗi nghiêm trọng.

### 📊 6 Trục Đánh Giá Siêu Khắt Khe Của `rule_evaluator.py`:

| Trục chỉ số | Trọng số | Tiêu chuẩn kiểm định khắt khe (5X Rigor) | Hành vi vi phạm (Hard Knockout tức thì) |
| :--- | :---: | :--- | :--- |
| **$R_1$: Cấu Trúc 4 Phần Chuẩn Mực** | **15%** | Bắt buộc có đủ 4 phần: Scope & Layer Declaration, Mandatory Invariants, Explicit Enforcement Command, Anti-Patterns. | Thiếu 1 trong 4 phần cấu trúc chuẩn mực. |
| **$R_2$: Ngôn Ngữ Chính Xác & Zero-Vagueness** | **25%** | 100% câu văn sử dụng mệnh lệnh khẳng định/phủ định cứng (`MANDATORY`, `FORBIDDEN`). Danh mục kiểm duyệt 60+ từ ngữ mơ hồ. | **Zero-Tolerance**: Xuất hiện dù chỉ 1 từ ngữ mơ hồ không có phủ định $\rightarrow$ Knockout trượt ngay! |
| **$R_3$: Cơ Chế Kiểm Chứng & Chế Tài Kỹ Thuật** | **25%** | Bắt buộc đặc tả lệnh CLI kiểm chứng cụ thể (`Verify Command`), mã thoát kỳ vọng (Exit Code 0), và bài test tự động tương ứng. | Quy tắc khẩu hiệu suông không có lệnh verify thực thi được. |
| **$R_4$: Bảo Toàn Invariants Nền Tảng** | **15%** | Bảo vệ tuyệt đối các invariant cốt lõi (cấm lách linter `@ts-ignore`, bắt buộc `belp-ui-kit`, `UTC ISO-8601`, `Decimal`). | Mọi hành vi tìm cách nới lỏng, suy yếu hoặc bỏ qua linter/test. |
| **$R_5$: Kỷ Luật Ngôn Ngữ & Trình Bày** | **10%** | Code/identifiers tiếng Anh 100%; UI/hướng dẫn tiếng Việt chuẩn; bắt buộc định dạng Markdown Alert/Bảng. | Code tiếng Việt hoặc không theo định dạng chuẩn. |
| **$R_6$: Bounded Cognitive Load** | **10%** | Tối đa 350 dòng/rule. Mật độ quy tắc cao, không viết văn lan man. | Vượt quá 350 dòng gây loãng Attention. |


