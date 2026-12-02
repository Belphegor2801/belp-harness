# Hệ Thống 3 Tầng Bộ Nhớ Phân Cấp
## Hierarchical Memory Architecture (Episodic, Semantic & Procedural)

---

## 1. Tổng Quan Triết Lý Phân Tầng

Hệ thống quản trị tri thức của AI Agent được tổ chức thành **3 tầng bộ nhớ độc lập**, giải quyết triệt để sự cân bằng giữa **tính ổn định (Stability)** và **tính linh hoạt (Plasticity)**:

```mermaid
flowchart LR
    subgraph ContextTriad["Context Triad Engine"]
        Gen["⚡ Generator"]
        Ref["🔍 Reflector"]
        Cur["🛡️ Curator"]
    end

    subgraph MemoryLayers["3 Tầng Bộ Nhớ Phân Cấp"]
        Epi[("1. Episodic Memory<br/>(Nhật ký sự kiện & Đính chính)")]
        Sem[("2. Semantic Memory<br/>(Quy tắc & Invariants repo)")]
        Pro[("3. Procedural Memory<br/>(Kho kỹ năng thực thi)")]
    end

    Gen -->|Nạp ngữ cảnh SNR cao nhất| ContextTriad
    Ref -->|Ghi nhận lỗi & đính chính| Epi
    Cur -->|Cập nhật quy chuẩn| Sem
    Cur -->|Thăng cấp / Rollback skill| Pro
```

---

## 2. Bảng So Sánh 3 Tầng Bộ Nhớ

| Đặc tính | 1. Episodic Memory (Bộ nhớ sự kiện) | 2. Semantic Memory (Bộ nhớ quy chuẩn) | 3. Procedural Memory (Bộ nhớ thủ tục) |
| :--- | :--- | :--- | :--- |
| **Bản chất tri thức** | Lịch sử trải nghiệm, ngữ cảnh các phiên làm việc, bài học từ các lần người dùng đính chính. | Các quy tắc kiến trúc bất biến (Invariants), tiêu chuẩn kỹ thuật không được phép vi phạm. | Các công cụ, kỹ năng thao tác (skills), kịch bản tự động hóa có thể gọi thực thi độc lập. |
| **Vị trí lưu trữ vật lý** | • Native Log: `.system_generated/logs/transcript.jsonl`<br/>• User Corrections: `agy/history/user_corrections.jsonl`<br/>• Evolution Log: `agy/history/records.jsonl` | • Source: `agy/rules/*.md`<br/>• Compiled Bundle: `AGENTS.md`<br/>• Global Sync: `~/.gemini/AGENTS.md` | • Source: `agy/skills/<skill>/SKILL.md`<br/>• Global Skills: `~/.gemini/antigravity-cli/skills/`<br/>• Test Cases: `<skill>/evals/evals.json` |
| **Cơ chế nạp & nén** | **Artifact Folding & SNR Filtering**: Chỉ nạp tối đa 2 bài học đính chính gần nhất có liên quan trực tiếp đến tác vụ hiện tại. | **Rule Compilation**: `node bundle.js` gom toàn bộ rule thành tài liệu Markdown có cấu trúc tiêm vào system prompt. | **Context-Aware Invocation**: Chỉ nạp khi ngữ cảnh tác vụ chạm đúng điều kiện `triggers` của skill đó. |
| **Tần suất đọc/ghi** | Đọc đầu mỗi phiên; Ghi khi có lỗi hoặc khi người dùng đính chính. | Đọc liên tục trong mọi turn; Ghi khi có cập nhật quy chuẩn kiến trúc. | Đọc khi được kích hoạt; Ghi khi vượt qua Golden Regression Benchmarks ở Stage 08. |
| **Khả năng đảo ngược** | Lưu trữ bất biến dạng append-only (không bao giờ ghi đè lịch sử). | Kiểm soát qua Git versioning, có thể rollback commit quy chuẩn. | Hỗ trợ phân phiên bản SemVer (v1, v2) và cơ chế Instant Rollback nếu hỏng benchmark. |

---

## 3. Chi Tiết Từng Tầng Bộ Nhớ

### 3.1. Episodic Memory (Bộ Nhớ Sự Kiện & Trải Nghiệm Quá Khứ)
- **Quỹ đạo thực thi nguyên bản (Raw Trajectory):** 
  Antigravity ghi nhận toàn bộ bước đi, tool call, mã lỗi và token vào `.system_generated/logs/transcript.jsonl`.
- **Nhật ký đính chính người dùng (`user_corrections.jsonl`):**
  Lưu trữ dưới dạng JSONL các sự kiện khi người dùng sửa lỗi:
  ```json
  {
    "timestamp": "2026-11-14T08:24:00Z",
    "context": "Normalize button label to Add",
    "user_prompt": "Nút bấm chỉ được ghi đúng chữ Thêm, cấm ghi Thêm Task hay Tạo mới",
    "correction": "Chỉ ghi đúng từ Thêm kèm icon Plus 16x16",
    "rule_promoted": "Action Button Naming: Mandatory pattern Add + <Entity Name>",
    "token_metrics": { "learning_tokens": 3450, "percentage_of_task": "2.76%" }
  }
  ```
- **Nhật ký tiến hóa hệ thống (`records.jsonl`):**
  Lưu trữ toàn bộ các mốc thay đổi của 4 trục tiến hóa kèm token metrics do `token_tracker.py` đo lường và **toàn bộ luồng thực thi 7 công đoạn (`pipeline_trace`)**:
  ```json
  {
    "id": "EVO-20261114-033",
    "timestamp": "2026-11-14T16:00:00Z",
    "type": "USER_CORRECTION",
    "title": "Kết tinh quy tắc thực tế & lưu vết luồng 7 bước",
    "pipeline_trace": {
      "stage_1_signal_capture": { "source": "USER_EXPLICIT_CORRECTION", "raw_signal": "..." },
      "stage_2_scope_assessment": { "classification": "GLOBAL_TECHNICAL", "target": "agy/rules/50-self-improving-agent.md" },
      "stage_3_hypothesis_generation": { "k_variants": ["H1_Semantic", "H2_Procedural", "H3_Structural"] },
      "stage_4_probe_and_compose": { "pareto_delta": "+3.5", "winner": "H*" },
      "stage_5_verification_gate": { "benchmarks_10_of_10": "PASSED (100% Zero-Regression)" },
      "stage_6_rule_crystallization": { "file_written": "agy/rules/50-self-improving-agent.md", "status": "CRYSTALLIZED" },
      "stage_7_integrity_sealing": { "merkle_root": "...", "status": "SEALED" }
    }
  }
  ```
- **Nguyên Tắc Kết Tinh Quy Tắc (Rule Crystallization Invariant):**
  TUYỆT ĐỐI CẤM chỉ lưu vết text phòng ngừa trong `records.jsonl` (tình trạng "Ghost Rules"). Mọi quy tắc phòng ngừa bắt buộc phải được kết tinh trực tiếp thành tệp quy tắc vật lý trên đĩa (`agy/rules/*.md` cho quy chuẩn kỹ thuật toàn cục; `docs/domain/rules/*.md` cho quy tắc nghiệp vụ cục bộ), đồng thời bắt buộc khóa chặt bằng companion unit test trong `tests/unit/`.

### 3.2. Semantic Memory (Bộ Nhớ Quy Chuẩn Kiến Trúc)
- Tọa lạc tại thư mục `agy/rules/*.md`. Mỗi file đại diện cho một ranh giới trách nhiệm:
  - `00-general.md`: Documentation First, Quality Gates, Testing, Verification.
  - `05-skill-usage.md`: Nguyên tắc đánh giá và kích hoạt kỹ năng.
  - `10-security.md`: Quản lý bảo mật, .env, Conventional Commits.
  - `20-language-architecture.md`: Ngôn ngữ mã nguồn/chat, kiến trúc phân tầng SOLID.
  - `30-data-storage-consistency.md`: Số thực chính xác decimal, chuẩn thời gian UTC ISO-8601, optimistic locking.
  - `40-ui-style.md`: Thư viện `belp-ui-kit`, anti-inline-styles, localized skeleton loading.
  - `50-self-improving-agent.md`: Ma trận GSCA, vòng đời 5 pha tự tiến hóa.
- **Biên dịch Bundle:** Chạy lệnh `node bundle.js` gom toàn bộ rule thành file duy nhất [`AGENTS.md`](../AGENTS.md) và đồng bộ sang `~/.gemini/AGENTS.md`.

### 3.3. Procedural Memory (Kho Kỹ Năng & Thủ Tục Thực Thi)
- Tọa lạc tại thư mục `agy/skills/<skill-name>/`.
- Mỗi skill là một gói tự đóng gói (Self-Contained Package):
  - `SKILL.md`: Chứa YAML frontmatter (`name`, `description`, `risk`, `source`), hướng dẫn hành động, điều kiện kích hoạt, và các trường hợp biên.
  - `evals/evals.json`: Bộ dữ liệu test cases kiểm thử hành vi của chính skill đó.
- Danh mục kỹ năng hiện tại:
  - `data-storage-consistency`: Kiểm soát nhất quán dữ liệu, migration, transaction.
  - `ui-style`: Cẩm nang tra cứu và sử dụng component `belp-ui-kit`.
  - `skill-evolution`: Kỹ năng tự sinh ứng viên công cụ mới.
  - `skill-evaluation`: Kỹ năng kiểm định tĩnh SKILL.md, schema, invariants và cognitive load.

---

## 4. Cơ Chế Nạp & Lọc Tín Hiệu (SNR Maximization & Artifact Folding)

Để bảo đảm Context Window không bị phình to:
1. **SNR Maximization:** Context Generator chỉ tổng hợp:
   $$\text{Brief} = \text{Goal} + \text{Scope} + \text{Constraints} + \text{Top 2 Bài học Episodic} + \text{Semantic Rules} + \text{Procedural Skills}$$
2. **Artifact Folding (Pass-by-Reference):**
   - Tài liệu dài hoặc log kiểm thử 10.000 dòng được lưu xuống đĩa.
   - Agent chỉ nạp con trỏ đường dẫn (`file:///path/to/doc.md`) kèm 3 dòng tóm tắt cần thiết vào context.

---

## 5. Nền Tảng Lý Thuyết & Trích Dẫn Học Thuật (Theoretical Foundations & Citations)

Hệ thống phân tầng bộ nhớ trong Belp Harness hiện thực hóa trực tiếp các nguyên lý bộ nhớ nhận thức từ các bài báo khoa học chuẩn mực:

1. **Sumers, Yao, Narasimhan, & Griffiths (2024)**:  
   *"Cognitive Architectures for Language Agents (CoALA)"*, **Transactions on Machine Learning Research (TMLR)**.  
   Link trích dẫn: [arXiv:2309.02427](https://arxiv.org/abs/2309.02427).  
   *Đóng góp nền tảng:* Định nghĩa cấu trúc phân rã bộ nhớ của Language Agent thành **Working Memory** (bộ nhớ làm việc ngắn hạn), **Episodic Memory** (chuỗi tương tác và trải nghiệm quá khứ), **Semantic Memory** (tri thức sự kiện và quy tắc biểu diễn tĩnh), và **Procedural Memory** (tri thức kỹ năng hành động và công cụ có thể thực thi).
2. **Packer, Fang, Shieh, Morrow, & Gonzalez (UC Berkeley, 2023)**:  
   *"MemGPT: Towards LLMs as Operating Systems"*, [arXiv:2310.08560](https://arxiv.org/abs/2310.08560).  
   *Đóng góp:* Kỹ thuật phân tầng bộ nhớ tương tự kiến trúc bộ nhớ ảo của hệ điều hành máy tính (OS Virtual Memory Paging), sử dụng con trỏ tham chiếu (Pass-by-Reference) để quản lý context window giới hạn mà không làm mất thông tin lịch sử.
3. **Park, O'Brien, Cai, Morris, Liang, & Bernstein (Stanford University, UIST 2023)**:  
   *"Generative Agents: Interactive Simulacra of Human Behavior"*, [arXiv:2304.03442](https://arxiv.org/abs/2304.03442).  
   *Đóng góp:* Đề xuất cơ chế ghi nhận nhật ký (Memory Stream), tính điểm mức độ quan trọng (Importance Scoring) và quy trình phản tư định kỳ (Reflection) để chắt lọc bài học sâu từ các sự kiện rời rạc.
