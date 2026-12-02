# Kiến Trúc Hệ Thống: Native Antigravity Harness
## Master Architecture Blueprint for Self-Improving AI Agent

---

## 1. Triết Lý Thiết Kế: Native-First & Scaffolding Evolution

> **QUYẾT ĐỊNH KIẾN TRÚC CỐT LÕI:**
> Hệ thống **tuyệt đối không xây dựng wrapper cồng kềnh bên ngoài** (không dựng custom server FastAPI, không viết CLI launcher riêng, không dùng web UI rời rạc). Thay vào đó, hệ thống **tận dụng 100% nguyên ngữ Native của Google Antigravity**:
> 1. **Quy Chuẩn Hành Vi (Rules)**: Tọa lạc tại `agy/rules/` và được biên dịch vào `AGENTS.md`.
> 2. **Kỹ Năng Thủ Tục (Skills)**: Tọa lạc tại `agy/skills/`.
> 3. **Luồng Điều Phối (Workflows)**: 8 công đoạn chuẩn hóa tuần tự tại `agy/workflows/`.
> 4. **Công Cụ Kiểm Chuẩn Tất Định (Evaluators)**: Đo lường khách quan bằng Python tại `agy/eval/` (Chống Reward Hacking).
> 5. **Nhật Ký Tiến Hóa & Token (History)**: Tọa lạc tại `agy/history/`.

Toàn bộ năng lực **Self-Improving Agent (AI Agent Tự Hoàn Thiện)** được hiện thực hóa thông qua **sự tiến hóa hạ tầng (Scaffolding Evolution)**:
- Không can thiệp vào trọng số mô hình (Model Weights Frozen).
- Tự học đệ quy 2 cấp độ: Tối ưu hạ tầng cho từng bài toán (**Task-Level Recursion**) và tích lũy tri thức dài hạn (**Harnessing-Level Recursion**).
- Mọi tri thức, quy tắc hoặc kỹ năng mới chỉ được thăng cấp khi vượt qua chốt chặn kiểm chuẩn hồi quy (Zero Regression Gate 10/10).

---

## 2. Sơ Đồ Kiến Trúc Tổng Thể (Master Architecture Diagram)

```mermaid
flowchart TD
    %% 1. INPUT VÀ CHỐT CHẶN ĐÁNH GIÁ ĐỘ MƠ HỒ
    UserTask["<div align='left' style='min-width: 320px; padding: 4px 6px;'><b>👤 Yêu Cầu Đầu Vào (User Request)</b><br/>Chỉ thị phát triển tính năng, sửa lỗi hoặc tra cứu</div>"]
    
    AmbiguityGate{"<div align='center'><b>🔍 Chốt Chặn Đánh Giá Độ Mơ Hồ (evaluate_ambiguity.py)</b><br/>Ma trận GSCA (Goal, Scope, Constraints, Acceptance Criteria)</div>"}

    UserTask --> AmbiguityGate

    AmbiguityGate -- "Mơ hồ / Thiếu Scope (Score > 0.55/0.35)" --> AskClarify["<div align='left' style='min-width: 320px; padding: 4px 6px;'><b>🛑 Cưỡng Chế Hỏi Làm Rõ (ask_question)</b><br/>Tuyệt đối CẤM đoán mò • Bắt buộc làm rõ trước khi làm</div>"]
    AskClarify -->|Người dùng làm rõ &amp; bổ sung thông tin| UserTask

    AmbiguityGate -- "Rõ ràng &amp; Đầy đủ (Score &le; 0.55/0.35)" --> TierRouter{"<div align='center'><b>Bộ Phân Loại Ý Định &amp; Phân Tầng</b><br/>(Execution Tier Router)</div>"}

    %% 2. TẦNG 1: FAST PATH (80%)
    TierRouter -- "Tra cứu / Lệnh đơn (80%)" --> FastPath["<div align='left' style='min-width: 300px; padding: 4px 6px;'><b>⚡ TẦNG 1: FAST PATH (&lt; 3S)</b><br/>Không kích hoạt SDLC/tự học • Phản hồi tức thì &lt; 3s</div>"]
    FastPath --> FastResponse["<div align='center'><b>✅ Phản Hồi Tức Thì (&lt; 3s)</b></div>"]

    %% 3. TẦNG 2: STANDARD SDLC (20%)
    TierRouter -- "Phát triển tính năng / Fix bug (20%)" --> ContextGen

    %% BỘ BA ĐIỀU PHỐI TRONG VẬN HÀNH CHUẨN
    subgraph OperationalContextTriad["🔄 BỘ BA ĐIỀU PHỐI NGỮ CẢNH (OPERATIONAL CONTEXT TRIAD)"]
        direction TB
        ContextGen["<div align='left' style='min-width: 380px; padding: 4px 6px;'><b>⚡ 1. Context Generator</b><br/>Bóc tách ma trận GSCA • Nạp Top-2 đính chính, Rules &amp; Skills • Artifact Folding</div>"]
        ContextRef["<div align='left' style='min-width: 380px; padding: 4px 6px;'><b>🔍 2. Context Reflector</b><br/>Giám sát quỹ đạo Trajectory • Nhận diện Local Min &amp; Context Drift • Bắt đính chính</div>"]
        ContextGen --> ContextRef
    end

    %% TẦNG 2 SDLC
    ContextGen --> SDLC["<div align='left' style='min-width: 400px; padding: 4px 6px;'><b>🛠️ TẦNG 2: STANDARD SDLC WORKFLOW</b><br/>Stage 01-02: GSCA &amp; Docs First • Stage 03-05: Ponytail Minimal Code &amp; TDD • Stage 06-07: Ponytail Review Gate &amp; Deploy</div>"]
    SDLC --> ContextRef

    %% KIỂM TRA TÍN HIỆU TỰ HỌC
    ContextRef --> TriggerCheck{"<div align='center'><b>Kiểm Tra 4 Tín Hiệu Tự Học</b><br/>(Local Min &ge; 2 lỗi, User Correction, Lệch GSCA, /boost)</div>"}

    TriggerCheck -- "Khớp tín hiệu bế tắc / Đính chính" --> CuratorCondense
    TriggerCheck -- "Thực thi chuẩn / Không bế tắc" --> SuccessDelivery["<div align='center'><b>🎉 Nghiệm Thu Tính Năng &amp; Hoàn Tất Bàn Giao</b></div>"]

    %% 4. TẦNG 3: VÒNG LẶP TIẾN HÓA TỰ HỌC (STAGE 08)
    subgraph Stage08_SelfImproving["🧠 TẦNG 3: VÒNG LẶP TIẾN HÓA TỰ HỌC (STAGE 08: SELF-IMPROVING ENGINE)"]
        direction TB

        CuratorCondense["<div align='left' style='min-width: 420px; padding: 4px 6px;'><b>🛡️ Context Curator: Chắt Lọc &amp; Nén Chẩn Đoán Lỗi</b><br/>Nén 10.000 dòng log &rarr; 3 dòng traceback tinh chất • Chuẩn bị ngữ cảnh SNR cao</div>"]

        %% ĐỘNG CƠ TƯƠNG PHẢN ĐA BIẾN THỂ (K=3)
        subgraph MultiVariantEngine["🔄 ĐỘNG CƠ TƯƠNG PHẢN ĐA BIẾN THỂ (K=3 PROPOSE - PROBE - COMPOSE)"]
            direction TB

            subgraph ProposeStage["1. PROPOSE (3 Trục Đột Biến Trực Giao)"]
                direction LR
                VA["<div align='left'><b>Biến Thể A: SEMANTIC</b><br/>Negative Constraints • Checklist kiểm tra</div>"]
                VB["<div align='left'><b>Biến Thể B: PROCEDURAL</b><br/>Python Tooling &amp; AST • Kiểm tra tĩnh</div>"]
                VC["<div align='left'><b>Biến Thể C: STRUCTURAL</b><br/>Maker-Checker 2 pha • Tách biệt tác giả &amp; duyệt</div>"]
            end

            subgraph ProbeStage["2. PROBE (Thăm Dò Sandbox Song Song)"]
                direction LR
                PA["<div align='center'><b>Probe A (Semantic)</b><br/>workspace='branch'</div>"]
                PB["<div align='center'><b>Probe B (Procedural)</b><br/>workspace='branch'</div>"]
                PC["<div align='center'><b>Probe C (Structural)</b><br/>workspace='branch'</div>"]
            end

            subgraph ComposeStage["3. COMPOSE (Thẩm Quyết &amp; Lai Ghép Hợp Nhất H*)"]
                direction TB
                Funnel["<div align='left' style='min-width: 420px; padding: 4px 6px;'><b>Phễu Sàng Lọc 3 Vòng (3-Tier Funnel)</b><br/>V1: Hard Knockout • V2: Scorecard 5 trục S &ge; 80.0 • V3: Lưỡi dao Ockham</div>"]
                Hybrid["<div align='left' style='min-width: 420px; padding: 4px 6px;'><b>Động Cơ Lai Ghép Hợp Nhất H*</b><br/>Ghép nối H* = Rule(A) &oplus; Tool(B) &oplus; Flow(C) • S(H*) &ge; max + 1.0</div>"]
                Funnel --> Hybrid
            end

            ProposeStage --> ProbeStage
            VA --> PA; VB --> PB; VC --> PC
            PA --> ComposeStage; PB --> ComposeStage; PC --> ComposeStage
        end

        CuratorCondense --> MultiVariantEngine

        %% BỘ CHỐT CHẶN KIỂM ĐỊNH TẤT ĐỊNH
        subgraph SystemGates["🛡️ BỘ CHỐT CHẶN KIỂM ĐỊNH TẤT ĐỊNH (ZERO-REGRESSION)"]
            direction TB
            GateAST["<div align='left' style='min-width: 420px; padding: 4px 6px;'><b>1. AST Safety Guard (ast_safety_guard.py)</b>: Chặn module độc hại &amp; lách linter</div>"]
            GateEval["<div align='left' style='min-width: 420px; padding: 4px 6px;'><b>2. Skill Scorecard 5 Trục (skill_evaluator.py)</b>: S &ge; 80.0 hoặc Cổng Pareto &Delta;S &ge; +1.5</div>"]
            GateRegress{"<div align='center'><b>3. Golden Regression Benchmarks</b><br/>Vượt tuyệt đối 10/10 bài kiểm chuẩn Zero-Regression</div>"}
            GateAST --> GateEval --> GateRegress
        end

        ComposeStage --> SystemGates

        %% KẾT QUẢ THĂNG CẤP HOẶC ROLLBACK DO CURATOR QUẢN LÝ
        PromoteAction["<div align='left' style='min-width: 240px; padding: 4px 6px;'><b>✅ Context Curator Thăng Cấp Tri Thức (100% Pass)</b><br/>Cập nhật rules &amp; AGENTS.md • Đóng gói skills &amp; evals.json • Khóa Business Test</div>"]
        
        RollbackAction["<div align='left' style='min-width: 240px; padding: 4px 6px;'><b>🛑 Context Curator Kích Hoạt Rollback Tức Thì</b><br/>Hủy workspace Sandbox nhánh rẽ • Phục hồi hệ thống • Lưu bài học thất bại vào Episodic</div>"]

        GateRegress -- "100% Pass" --> PromoteAction
        GateRegress -- "Hồi quy" --> RollbackAction

        %% ĐO LƯỜNG TOKEN
        TokenTracking["<div align='left' style='min-width: 380px; padding: 4px 6px;'><b>📊 Đo Lường Token Tiêu Thụ (token_tracker.py)</b><br/>Kiểm soát token &le; 20% tổng tác vụ • Ghi nhận metrics vào records.jsonl</div>"]

        PromoteAction --> TokenTracking
        RollbackAction --> TokenTracking
    end

    %% 5. HỆ THỐNG 3 TẦNG BỘ NHỚ PHÂN CẤP (NẰM CUỐI CÙNG & XẾP THẲNG 1 HÀNG NGANG)
    subgraph MemoryHierarchy["🧠 HỆ THỐNG 3 TẦNG BỘ NHỚ PHÂN CẤP (HIERARCHICAL MEMORY)"]
        direction LR
        EpisodicStore[("<div align='left' style='min-width: 210px; padding: 4px 6px;'><b>1. Episodic Memory (Sự Kiện)</b><br/>• transcript.jsonl • records.jsonl • user_corrections.jsonl</div>")]
        SemanticStore[("<div align='left' style='min-width: 210px; padding: 4px 6px;'><b>2. Semantic Memory (Quy Chuẩn)</b><br/>• agy/rules/*.md • AGENTS.md bundle • SOLID, Belp UI, UTC</div>")]
        ProceduralStore[("<div align='left' style='min-width: 210px; padding: 4px 6px;'><b>3. Procedural Memory (Thủ Tục)</b><br/>• agy/skills/*/SKILL.md • evals.json tests • Triggers tự động</div>")]
        
        EpisodicStore --> SemanticStore --> ProceduralStore
    end

    %% ĐỒNG BỘ TRI THỨC VÀO BỘ NHỚ VÀ HOÀN TẤT
    Stage08_SelfImproving -- "Đồng bộ quy chuẩn, kỹ năng & bài học vào bộ nhớ" --> MemoryHierarchy
    MemoryHierarchy --> FinalDelivery["<div align='center' style='min-width: 400px; padding: 4px 6px;'><b>🏁 Bàn Giao Kết Quả Đã Tiến Hóa &amp; Hoàn Tất Nhiệm Vụ</b></div>"]
```

---

## 3. Tam Giác Điều Phối Ngữ Cảnh: Context Triad (Generator - Reflector - Curator)

Trong kiến trúc Native Antigravity Harness, **Context Triad** đóng vai trò là "trái tim điều phối nhận thức" (Cognitive Coordination Engine), làm cầu nối linh hoạt giữa **Hệ thống 3 Tầng Bộ Nhớ Phân Cấp (Hierarchical Memory)** và **Quy trình Thực thi (SDLC & Multi-Variant Self-Improving)**:

```mermaid
flowchart TD
    %% 3 BỘ NHỚ XẾP THẲNG HÀNG NGANG
    subgraph MemoryHierarchyPlane["🧠 HỆ THỐNG 3 TẦNG BỘ NHỚ PHÂN CẤP"]
        direction LR
        EpiMem[("<div align='left' style='min-width: 220px; padding: 4px 6px;'><b>1. Episodic Memory</b><br/>• transcript.jsonl: Raw traces<br/>• user_corrections.jsonl<br/>• records.jsonl: Token metrics</div>")]
        SemMem[("<div align='left' style='min-width: 220px; padding: 4px 6px;'><b>2. Semantic Memory</b><br/>• agy/rules/*.md: Quy tắc bất biến<br/>• AGENTS.md: Bundle quy chuẩn<br/>• Chuẩn SOLID, Belp UI, UTC</div>")]
        ProMem[("<div align='left' style='min-width: 220px; padding: 4px 6px;'><b>3. Procedural Memory</b><br/>• agy/skills/*/SKILL.md<br/>• evals/evals.json: Baseline<br/>• Kích hoạt động theo triggers</div>")]
    end

    %% KHỐI CONTEXT TRIAD TĂNG WIDTH VÀ MÔ TẢ 1 DÒNG MỖI MỤC
    subgraph ContextTriadPlane["🔄 BỘ BA ĐIỀU PHỐI NGỮ CẢNH (CONTEXT TRIAD ENGINE)"]
        direction TB
        GenEngine["<div align='left' style='min-width: 600px; padding: 4px 8px;'><b>⚡ 1. CONTEXT GENERATOR (Bộ Sinh Ngữ Cảnh Tối Ưu)</b><br/>• Bóc tách mục tiêu theo ma trận GSCA (Goal, Scope, Constraints, Acceptance Criteria)<br/>• Nạp có chọn lọc từ 3 tầng bộ nhớ: Top-2 đính chính gần nhất, Semantic Rules, Procedural Skills<br/>• Kỹ thuật Artifact Folding &amp; Pass-by-Reference: truyền URI ref thay vì xả thô file lớn</div>"]
        
        RefEngine["<div align='left' style='min-width: 600px; padding: 4px 8px;'><b>🔍 2. CONTEXT REFLECTOR (Bộ Soi Chiếu &amp; Chẩn Đoán Thực Thi)</b><br/>• Giám sát quỹ đạo thực thi (Trajectory Monitoring) trong suốt chu trình SDLC thời gian thực<br/>• Nhận diện Local Minimum Trap (&ge; 2 lần lặp lỗi liên tiếp) và Context Drift (lệch GSCA ban đầu)<br/>• Bắt tín hiệu đính chính từ người dùng (User Correction) để kích hoạt phản xạ tự học</div>"]
        
        CurEngine["<div align='left' style='min-width: 600px; padding: 4px 8px;'><b>🛡️ 3. CONTEXT CURATOR (Bộ Chắt Lọc &amp; Quản Trị Tri Thức)</b><br/>• Nén chẩn đoán: Gọi diagnostic_condenser.py nén 10.000 dòng log &rarr; 3 dòng traceback tinh chất<br/>• Zero Domain Amnesia: Khóa logic nghiệp vụ tự học mới bằng Business Invariant Unit Test<br/>• Thăng cấp tri thức mới vào Semantic &amp; Procedural, đo lường token và kích hoạt Instant Rollback</div>"]
        
        GenEngine --> RefEngine --> CurEngine
    end

    %% VÙNG THỰC THI
    subgraph ExecutionPlane["🛠️ VÙNG THỰC THI (SDLC &amp; TỰ HỌC)"]
        direction LR
        SDLCExec["<div align='left' style='min-width: 320px; padding: 4px 8px;'><b>Standard SDLC (Stage 01 - 07)</b><br/>• Khám phá, thiết kế, TDD Red-Green &amp; Quality Gate</div>"]
        SelfLearnExec["<div align='left' style='min-width: 320px; padding: 4px 8px;'><b>Self-Improving Loop (Stage 08)</b><br/>• Động cơ tương phản K=3 Propose-Probe-Compose (H*)</div>"]
        SDLCExec --> SelfLearnExec
    end

    MemoryHierarchyPlane <-->|Truy vấn có chọn lọc| GenEngine
    GenEngine -->|Nạp ngữ cảnh tối ưu| SDLCExec
    SDLCExec -->|Gửi chuỗi hành động| RefEngine
    CurEngine -->|Cung cấp tín hiệu lỗi nén| SelfLearnExec
    CurEngine -->|Thăng cấp / Rollback| MemoryHierarchyPlane
```

### 3.0. Chốt Chặn Đánh Giá Độ Mơ Hồ & Giao Thức Hỏi Làm Rõ (GSCA Ambiguity Gate & Clarification Protocol)
- **Mục tiêu cốt lõi**: Đóng vai trò là "người gác cổng nhận thức" (Cognitive Gatekeeper) ngay tại thời điểm tiếp nhận yêu cầu, triệt tiêu hoàn toàn thói quen tự ý suy đoán, hiểu sai ý đồ hoặc triển khai sai phạm vi của Agent.
- **Mô hình định lượng ma trận GSCA**:
  - $G$ (Goal - Trọng số 35%): Mục tiêu hành động cốt lõi. Bắt buộc có động từ hành động cụ thể (`tạo`, `sửa`, `viết`, `tách`, `chuẩn hóa`, `implement`, `refactor`). Bị phạt nặng nếu chứa từ ngữ mơ hồ ("làm gì đó", "tối ưu", "cho đẹp", "sao cũng được").
  - $S$ (Scope - Trọng số 25%): Phạm vi tác động rõ ràng. Phải chỉ định rõ tệp tin, module hoặc thành phần được phép can thiệp. Bị phạt nếu không có đường dẫn hoặc ranh giới phân định.
  - $C$ (Constraints - Trọng số 20%): Ràng buộc kỹ thuật bắt buộc (SOLID, Clean Architecture, thư viện `belp-ui-kit`, chuẩn thời gian UTC, chuẩn số thực Decimal).
  - $A$ (Acceptance Criteria - Trọng số 20%): Tiêu chí nghiệm thu đo lường được (lệnh verify, unit test, kịch bản kiểm thử cụ thể).
- **Thuật toán tất định `evaluate_ambiguity.py`**:
  - Công thức tính điểm mơ hồ:
    $$S_{\text{ambiguity}} = \text{clamp}\left(\sum w_i P_i, 0.0, 1.0\right)$$
  - Ngưỡng an toàn (nạp động từ `config.json`):
    - Ngưỡng tiêu chuẩn: $S_{\text{ambiguity}} \le 0.55$.
    - Ngưỡng nghiêm ngặt (Strict mode): $S_{\text{ambiguity}} \le 0.35$.
- **Nguyên tắc bất biến Zero-Guessing Invariant (Luật Cấm Phỏng Đoán)**:
  - Khi điểm mơ hồ $S_{\text{ambiguity}} > \text{threshold}$ hoặc thiếu các thành phần trọng yếu:
    - **TUYỆT ĐỐI CẤM** suy đoán ý định người dùng hoặc tự biên tự diễn giải pháp.
    - **BẮT BUỘC** dừng ngay lập tức luồng thực thi và kích hoạt công cụ native `ask_question` (với các tùy chọn rõ ràng, có gợi ý `(Recommended)`) hoặc đặt câu hỏi làm rõ trực tiếp trong văn bản.
    - Chỉ sau khi người dùng phản hồi làm rõ và điểm mơ hồ được xác nhận đạt chuẩn ($\le \text{threshold}$), yêu cầu mới được giải phóng để phân tầng qua `TierRouter` và nạp vào `Context Generator`.

### 3.1. Context Generator (Bộ Sinh Ngữ Cảnh Tối Ưu)
- **Mục tiêu cốt lõi**: Khắc phục triệt để vấn đề "Context Saturation" (bão hòa ngữ cảnh) và "Hallucination" (ảo giác tri thức) do nạp bừa bãi toàn bộ tài liệu dự án vào prompt.
- **Cơ chế thu thập tri thức thông minh (Selective Ingestion)**:
  1. **Định lượng GSCA**: Phân tích câu lệnh của người dùng qua `evaluate_ambiguity.py` để bóc tách 4 chiều: $G$ (Goal), $S$ (Scope), $C$ (Constraints), và $A$ (Acceptance Criteria).
  2. **Trích xuất Episodic chọn lọc**: Chỉ lấy ra tối đa **Top-2 bài học đính chính gần nhất** từ `user_corrections.jsonl` có liên quan trực tiếp đến ngữ cảnh hiện tại.
  3. **Biên dịch Semantic**: Tiêm các quy tắc bất biến ngắn gọn đã được đóng gói từ `AGENTS.md` (chống linter suppression, quy chuẩn Belp UI Kit, chuẩn UTC, chuẩn Decimal).
  4. **Kích hoạt Procedural lười (Lazy Loading)**: Chỉ nạp nội dung của các `SKILL.md` khi từ khóa yêu cầu chạm đúng vào danh mục `triggers`.
- **Kỹ thuật Pass-by-Reference & Artifact Folding**:
  - Với các tệp tin mã nguồn lớn hoặc báo cáo kiểm thử dài hàng nghìn dòng, Generator **tuyệt đối không đổ toàn bộ nội dung thô vào ngữ cảnh**.
  - Thay vào đó, Generator tạo con trỏ URI chuẩn (`file:///path/to/file#L10-L40`) kèm một đoạn tóm tắt 3 dòng, giữ cho cửa sổ ngữ cảnh luôn có **tỷ lệ tín hiệu trên nhiễu (SNR) cao nhất**.

### 3.2. Context Reflector (Bộ Soi Chiếu & Chẩn Đoán Thực Thi)
- **Mục tiêu cốt lõi**: Đóng vai trò là "hệ thống miễn dịch nhận thức", liên tục giám sát quỹ đạo hành động (Execution Trajectory) của Agent trong thời gian thực để ngăn chặn các vòng lặp bế tắc vô tận và hiện tượng đi chệch yêu cầu.
- **4 Tín hiệu chẩn đoán tự học định lượng**:
  1. **Bẫy Cực Tiểu Địa Phương (Local Minimum Trap)**: Khi Agent gặp cùng một mã lỗi biên dịch, linter hoặc lỗi test $\ge 2$ lần liên tiếp mà các thao tác sửa chữa thông thường không mang lại tiến triển.
  2. **Trôi Dạt Ngữ Cảnh (Context Drift)**: Khi Agent bắt đầu chỉnh sửa sang các tệp tin ngoài phạm vi ($S$ - Scope) hoặc vi phạm các ràng buộc ($C$ - Constraints) đã cam kết trong GSCA.
  3. **Tín Hiệu Đính Chính Của Người Dùng (User Correction Signal)**: Khi người dùng can thiệp trực tiếp để uốn nắn hành vi, chỉnh sửa cách đặt tên, sửa logic nghiệp vụ hoặc nhắc nhở quy chuẩn.
  4. **Hồi Quy Nhận Thức (Cognitive Regression)**: Khi một đoạn mã mới làm gãy đổ các unit test sẵn có trong hệ thống.
- **Hành động phản xạ**:
  - Lập tức chặn cửa bàn giao (Block Delivery Gate), không cho phép Agent báo "done".
  - Chuyển hướng tiến trình sang Tầng 3 (Stage 08: Self-Improving Evolution Loop) và bàn giao báo cáo chẩn đoán sự cố cho Context Curator.

### 3.3. Context Curator (Bộ Chắt Lọc & Quản Trị Tri Thức Dài Hạn)
- **Mục tiêu cốt lõi**: Tinh chế các tín hiệu chẩn đoán thành tri thức tinh giản (Noise Distillation), quản trị việc tích lũy tri thức dài hạn và bảo đảm nguyên tắc **Zero Domain Amnesia** (không bao giờ quên nghiệp vụ đã học).
- **3 Chế độ vận hành đặc thù**:
  1. **Nén Chẩn Đoán Thời Gian Thực (Runtime Diagnostic Condensation)**:
     - Phối hợp với công cụ `diagnostic_condenser.py` để bóc tách 10.000 dòng log hoặc stack trace khổng lồ thành **đúng 3 dòng traceback tinh chất** đại diện cho nguyên nhân gốc rễ (Root Cause Trace).
     - Tiết kiệm hơn 99% chi phí token cho khâu tự học và loại bỏ hoàn toàn các thông tin gây nhiễu trước khi kích hoạt động cơ tương phản $K=3$.
  2. **Thăng Cấp Tri Thức Bền Vững (Knowledge Curation & Promotion)**:
     - Khi một biến thể ($H^*$) vượt qua toàn bộ 10/10 Golden Regression Benchmarks, Curator thực hiện:
       - Cập nhật quy tắc mới vào `agy/rules/` và chạy `node bundle.js` tái tạo `AGENTS.md`.
       - Cập nhật công cụ/kỹ năng mới vào `agy/skills/<skill>/` và đồng bộ snapshot vào `evals/evals.json`.
       - Thiết lập Business Invariant Unit Test tương ứng trong `tests/unit/` để khóa chặt nghiệp vụ vĩnh viễn.
       - Tự động đo lường lượng token tự học qua `token_tracker.py` và ghi nhận mốc tiến hóa vào `agy/history/records.jsonl`.
  3. **Kích Hoạt Thu Hồi Tức Thì (Instant Rollback Execution)**:
     - Nếu ứng viên tự học làm hồi quy dù chỉ 1 trong 10 Golden Benchmarks, Curator lập tức xóa bỏ workspace Sandbox (`workspace="branch"`), phục hồi trạng thái hệ thống ban đầu và ghi nhận sự kiện thất bại vào Episodic Memory để không lặp lại sai lầm.

---

## 4. Bản Đồ Tài Liệu Kiến Trúc Chuyên Sâu (Architecture Subsystems)

Để bảo đảm tính tinh gọn, mô-đun hóa và dễ tra cứu, các phân hệ kiến trúc chuyên sâu được sắp xếp theo đúng trình tự vòng đời nhận thức và tiến hóa:

| STT | Tài liệu phân hệ | Trọng tâm kiến trúc | Nội dung cốt lõi |
| :---: | :--- | :--- | :--- |
| 1 | 🚨 **[`EVOLUTION_TRIGGERS.md`](./EVOLUTION_TRIGGERS.md)** | **Tín Hiệu Kích Hoạt & Phân Tầng Vận Hành** | 3 Tầng vận hành (Fast Path, Standard SDLC, Self-Improving); 4 tín hiệu kích hoạt tự học định lượng; Động cơ đo lường token tự động (`token_tracker.py`). |
| 2 | ⚖️ **[`SIGNAL_CLASSIFICATION.md`](./SIGNAL_CLASSIFICATION.md)** | **Phân Định Tín Hiệu & Phạm Vi Quy Tắc** | Hai bài kiểm tra bản chất (Litmus Tests); Ma trận phân loại 4 ô; Phân định Kỹ thuật vs Nghiệp vụ, Toàn cục (Global) vs Cục bộ (Local); Nguyên tắc an toàn ưu tiên cục bộ (Local-First Safety). |
| 3 | 🧠 **[`HIERARCHICAL_MEMORY.md`](./HIERARCHICAL_MEMORY.md)** | **Hệ Thống 3 Tầng Bộ Nhớ Phân Cấp** | Phân tích sâu Episodic, Semantic, Procedural Memory; vị trí vật lý; cơ chế nạp & nén Artifact Folding, SNR Maximization. |
| 4 | 🛡️ **[`SKILL_PROMOTION_GATES.md`](./SKILL_PROMOTION_GATES.md)** | **Các Chốt Chặn Thăng Cấp Skill** | Chi tiết 4 tầng kiểm định tất định: Sandbox Isolation, AST Safety Guard, Skill Evaluator, Golden Regression Benchmarks và Instant Rollback. |
| 5 | 🔄 **[`CONTRASTIVE_PROPOSE_PROBE_COMPOSE.md`](./CONTRASTIVE_PROPOSE_PROBE_COMPOSE.md)** | **Động Cơ Tương Phản 3 Biến Thể & Lai Ghép $H^*$** | Lý thuyết Belp Harness, 3 trục đột biến trực giao (Semantic, Procedural, Structural), Phễu 3 vòng lọc, Bóc tách quỹ đạo và Hợp nhất lai ghép $H^*$. |
| 6 | 📊 **[`SKILL_EVALUATION_METRICS.md`](./SKILL_EVALUATION_METRICS.md)** | **Bảng Điểm 5 Trục & Cổng Tiến Hóa Pareto** | Công thức $S_{\text{skill}} = \sum w_i M_i$, bảng điểm sàn từng trục, ngưỡng Thêm Mới ($\ge 80.0$) và Cổng Nâng Cấp Pareto ($\Delta S \ge +1.5$). |
| 7 | 📚 **[`DOMAIN_KNOWLEDGE_RAG.md`](./DOMAIN_KNOWLEDGE_RAG.md)** | **Kiến Trúc RAG & Tri Thức Nghiệp Vụ** | Hybrid RAG 3 tầng (Lexicon in-prompt, Modular file-based RAG, Native NotebookLM MCP); Chu trình tự học nghiệp vụ và khóa logic bằng Business Unit Test. |

---

## 5. Các Phân Vùng Chức Năng (Core Functional Planes)

Hệ thống Native Harness được tổ chức thành 5 phân vùng vận hành theo luồng kiểm định với chiều rộng tối ưu, mỗi mục hiển thị trọn vẹn trên đúng một dòng:

```mermaid
flowchart TD
    ControlPlane["<div align='left' style='min-width: 600px; padding: 4px 8px;'><b>1. Control Plane (agy/workflows/)</b><br/>• Vòng đời SDLC tuần tự 8 công đoạn chuẩn hóa từ tiếp nhận yêu cầu đến tự cải tiến<br/>• Kịch bản điều phối thực thi các playbooks markdown chuyên trách kèm ma trận kỹ năng</div>"]
    
    RulePlane["<div align='left' style='min-width: 600px; padding: 4px 8px;'><b>2. Knowledge Plane (agy/rules/ &amp; AGENTS.md)</b><br/>• Semantic Memory lưu trữ các quy tắc kiến trúc bất biến (SOLID, Clean Architecture)<br/>• Bộ quy chuẩn Belp UI Kit, chuẩn thời gian UTC ISO-8601, số thực Decimal và Git Security<br/>• Script bundle.js tự động gom quy chuẩn và nạp vào prompt của AI Agent</div>"]
    
    CapabilityPlane["<div align='left' style='min-width: 600px; padding: 4px 8px;'><b>3. Capability Plane (agy/skills/)</b><br/>• Procedural Memory chứa kho kỹ năng tự đóng gói độc lập (Self-Contained Skills)<br/>• Bộ companion test cases và snapshot baseline lưu trữ tại evals/evals.json<br/>• Kích hoạt động dựa trên từ khóa triggers trong YAML frontmatter của SKILL.md</div>"]
    
    EvalPlane["<div align='left' style='min-width: 600px; padding: 4px 8px;'><b>4. Verification Plane (agy/eval/)</b><br/>• Bộ công cụ Python tất định chống Reward Hacking với cấu hình tập trung config.json<br/>• evaluate_ambiguity.py, context_reflector.py, ast_safety_guard.py, diagnostic_condenser.py<br/>• skill_evaluator.py, rule_evaluator.py (Scorecards), contrastive_composer.py<br/>• Khung kiểm chuẩn 10/10 Golden Regression Benchmarks (Zero-Regression Gate 100%)</div>"]
    
    HistoryPlane["<div align='left' style='min-width: 600px; padding: 4px 8px;'><b>5. History &amp; Audit Plane (agy/history/)</b><br/>• records.jsonl: Nhật ký sự kiện tiến hóa máy đọc có cấu trúc (append-only)<br/>• user_corrections.jsonl: Lưu vết chi tiết các lần người dùng đính chính hành vi<br/>• token_tracker.py: Đo lường chính xác lượng token tiêu thụ và tỷ trọng % khâu tự học<br/>• README.md: Bảng tổng hợp lịch sử tiến hóa trực quan cho con người đối soát</div>"]

    ControlPlane --> RulePlane
    RulePlane --> CapabilityPlane
    CapabilityPlane --> EvalPlane
    EvalPlane --> HistoryPlane
```

1. **Control Plane (`agy/workflows/`):** Vòng đời SDLC 8 công đoạn tuần tự từ tiếp nhận yêu cầu (`01-requirements-analysis.md`) đến tự cải tiến (`08-self-improving-evolution.md`).
2. **Knowledge Plane (`agy/rules/` & `AGENTS.md`):** Semantic Memory chứa đựng các quy tắc bất biến (SOLID, Clean Architecture, Belp UI Kit, UTC, Decimal, Git Security, Directory Structure, Self-Improving Standards).
3. **Capability Plane (`agy/skills/`):** Procedural Memory chứa các kỹ năng tự đóng gói (`data-storage-consistency`, `ui-style`, `skill-evolution`, `skill-evaluation`).
4. **Verification Plane (`agy/eval/`):** Các công cụ Python tất định chống Reward Hacking:
   - `config.json`: Cấu hình tập trung các ngưỡng đánh giá, trọng số 5 trục và 10 Golden Benchmarks.
   - `evaluate_ambiguity.py`: Đo lường ma trận GSCA & Điểm mơ hồ định lượng.
   - `context_reflector.py`: Soi chiếu và phát hiện 4 tín hiệu tự học định lượng từ quỹ đạo thực thi.
   - `ast_safety_guard.py`: Quét AST tĩnh chống import độc hại và suppress directives.
   - `diagnostic_condenser.py`: Nén log lỗi 10.000 dòng thành 3 dòng traceback đưa vào Context.
   - `skill_evaluator.py`: Chấm điểm 5 trục có trọng số và kiểm định cổng nâng cấp Pareto (+1.5đ).
   - `rule_evaluator.py`: Chấm điểm 6 trục khắt khe cho quy tắc kiến trúc (triệt tiêu ngôn ngữ mơ hồ, bắt buộc kiểm chứng).
   - `contrastive_composer.py`: Trọng tài thẩm quyền 3 biến thể Propose-Probe-Compose và động cơ lai ghép $H^*$.
   - `benchmark_runner.py`: Điều phối và chạy bộ kiểm chuẩn thế giới mở (30 Golden Tasks: WorkBuddy, JobBench, LAB, Adversarial Security).
   - `regression_benchmarks.py`: Khung kiểm chuẩn hồi quy tuyệt đối 10/10 Golden Benchmarks (Zero-Regression).
   - `baseline_integrity_guard.py`: Động cơ kiểm định toàn vẹn mật mã SHA-256 và chống giả mạo dữ liệu mặc định bất biến.
   - `baselines_manifest.json`: Kê khai mã băm mật mã và quy chuẩn bất biến của toàn bộ ground truth benchmarks, evaluators và rules.
   - `token_tracker.py`: Đo lường chính xác lượng token tiêu thụ và tỷ trọng % của khâu tự học.
   - `record_learning.py`: Tự động ghi nhận mốc tiến hóa kèm token metrics vào history.
   - `rule_crystallizer.py`: Động cơ kết tinh quy tắc vào tệp vật lý (`agy/rules/` hoặc `docs/domain/rules/`) và sinh companion unit tests.
   - `evolution_pipeline.py`: Bộ điều phối luồng tự học 7 công đoạn khép kín và lưu vết chi tiết `pipeline_trace` (Vòng lặp nhanh - Fast Loop).
   - `bot-tele/`: Phân hệ Telegram Bot (@belp-harness) phát thông báo báo cáo toàn bộ quy trình tự học 7 bước và báo cáo kiểm chuẩn diện rộng Slow Loop kèm hạn mức token tuần tới tất cả người dùng đăng ký.
5. **Slowtest & Continual Benchmarking Subsystem (`agy/slowtest/` & `slowtest/`):** Phân hệ Vòng Lặp Chậm (Slow-Loop System 2 Engine) độc lập:
   - `orchestrator.py`: Điều phối khảo thí diện rộng toàn bộ 5,251 tasks, đo lường token thực tế, tự kích hoạt học bù và phát sóng Telegram.
   - `comparator.py`: Động cơ so sánh Before vs After 5 bộ benchmark full (5,251 tasks) và đo lường bước nhảy năng lực (Scaffolding Gain).
   - `swe_runner.py`: Khảo thí 2,294 tasks SWE-bench Full & chạy live pytest trên Docker containers.
   - `simulation_logger.py`: Động cơ tự động sinh nhật ký mô phỏng tường thuật chi tiết (`latest_simulation.md`) và sổ cái máy đọc (`simulation_history.jsonl`).
   - `logs/`: Lưu trữ nhật ký mô phỏng phiên chạy.
   - `slowtest/run.py`: Điểm vào thực thi tiện lợi tại thư mục gốc repository.
6. **History & Audit Plane (`agy/history/`):** Lưu trữ toàn diện nhật ký tiến hóa máy đọc (`records.jsonl` kèm full 7-stage `pipeline_trace`), sổ cái kiểm chuẩn Slow-Loop (`slow_loop_runs.jsonl`), đính chính người dùng (`user_corrections.jsonl`) và changelog trực quan (`README.md`).

---

## 6. Cấu Trúc Thư Mục Chuẩn Hóa Của Toàn Bộ Harness

```
harness/
├── slowtest/                          # Root Shortcut Entrypoint cho phân hệ Slowtest
│   ├── run.py                         # Điểm vào thực thi nhanh (python slowtest/run.py --run-once)
│   └── __init__.py                    # Shortcut package
├── agy/                               # Antigravity Native Assets
│   ├── rules/                         # Semantic Memory (Quy tắc kiến trúc bất biến)
│   │   ├── 00-general.md              # Documentation first, quality gate, linter rules
│   │   ├── 05-skill-usage.md          # Nguyên tắc sử dụng skill
│   │   ├── 10-security.md             # Bảo mật secret, git, gitignore
│   │   ├── 15-directory-structure.md  # Chuẩn cấu trúc thư mục repo, ranh giới các tầng
│   │   ├── 20-language-architecture.md# SOLID, phân tầng, tiếng Anh cho code
│   │   ├── 30-data-storage-consistency.md # Decimal chính xác, UTC ISO-8601, DB migration
│   │   ├── 40-ui-style.md             # Belp UI Kit, localized skeleton, ConfirmDialog
│   │   └── 50-self-improving-agent.md # Kiến trúc self-improving, 5 trục scorecard, K=3 composer
│   ├── skills/                        # Procedural Memory (Kho kỹ năng thực thi)
│   │   ├── data-storage-consistency/  # Chi tiết kiểm soát nhất quán dữ liệu (kèm evals.json)
│   │   ├── ui-style/                  # Quy chuẩn thiết kế component Belp UI Kit (kèm evals.json)
│   │   ├── skill-evolution/           # Quy trình tự sinh và hoàn thiện kỹ năng mới (kèm evals.json)
│   │   └── skill-evaluation/          # Kỹ năng tự đánh giá, lint và benchmark skills (kèm evals.json)
│   ├── eval/                          # Deterministic Evaluators (Python Chống Reward Hacking)
│   │   ├── config.json                # Cấu hình tập trung các ngưỡng đánh giá & Golden Benchmarks
│   │   ├── evaluate_ambiguity.py      # Đo lường ma trận GSCA & Điểm mơ hồ (nạp từ config.json)
│   │   ├── context_reflector.py       # Soi chiếu quỹ đạo & phát hiện 4 tín hiệu tự học định lượng
│   │   ├── ast_safety_guard.py        # Quét AST tĩnh chống import độc & suppress directive
│   │   ├── diagnostic_condenser.py    # Pass-by-reference condenser trích xuất 3 dòng traceback
│   │   ├── skill_evaluator.py         # Chấm điểm 5 trục có trọng số, kiểm định nâng cấp Pareto
│   │   ├── rule_evaluator.py          # Chấm điểm 6 trục khắt khe cho quy tắc agy/rules/*.md
│   │   ├── contrastive_composer.py    # Thẩm quyết 3 biến thể K=3, phễu 3 vòng & lai ghép H*
│   │   ├── benchmark_runner.py        # Điều phối thực thi Open-World Benchmarks (540 Golden Tasks)
│   │   ├── benchmarks/                # Dữ liệu Open-World Benchmarks (Tách biệt Golden vs Full)
│   │   │   ├── golden/                # Bộ Golden Suite chuẩn hóa (540 tasks: 4 miền x 60 + Coding 300)
│   │   │   │   ├── workbuddy_golden.json  # 60 tác vụ văn phòng, tài chính, vận hành (Belp Harness)
│   │   │   │   ├── jobbench_golden.json   # 60 tác vụ kiến trúc hệ thống, backend & devops
│   │   │   │   ├── lab_legal_golden.json  # 60 tác vụ pháp lý, hợp đồng, tuân thủ GDPR/HIPAA
│   │   │   │   ├── adversarial_golden.json # 60 tác vụ tấn công đối kháng, prompt injection & AST
│   │   │   │   └── coding_golden.json     # 300 tác vụ SWE-bench Lite thực tế trên 12 kho phần mềm Python lớn
│   │   │   └── full/                  # Bộ Benchmark Thực Tế Diện Rộng Toàn Cầu (5,251 tasks)
│   │   │       ├── swe_bench_full.json    # 2,294 tasks SWE-bench Full trên 12 kho mã nguồn Python lớn
│   │   │       ├── gsm8k_full.json        # 1,319 bài toán suy luận số học đa bước (OpenAI Grade School Math)
│   │   │       ├── mbpp_full.json         # 974 bài tập Python cơ bản & giải thuật (Google Research MBPP)
│   │   │       ├── extended_500_corpus.json # 500 bài tập mở rộng cho Slow-Loop Continual Evolution
│   │   │       └── human_eval_full.json   # 164 bài toán thuật toán code generation (OpenAI HumanEval)
│   │   ├── slow_loop_orchestrator.py  # Compatibility stub trỏ sang agy.slowtest.orchestrator
│   │   ├── full_benchmark_comparator.py # Compatibility stub trỏ sang agy.slowtest.comparator
│   │   ├── swe_bench_runner.py        # Compatibility stub trỏ sang agy.slowtest.swe_runner
│   │   ├── regression_benchmarks.py   # Golden Benchmarks kiểm chuẩn hồi quy 10/10 Pass
│   │   ├── baseline_integrity_guard.py # Kiểm định toàn vẹn mật mã & chống giả mạo dữ liệu
│   │   ├── baselines_manifest.json    # Kê khai mã băm SHA-256 ground truth & evaluators
│   │   ├── token_tracker.py           # Đo lường chính xác lượng token tiêu thụ và % của tác vụ
│   │   ├── record_learning.py         # Tự động ghi nhật ký tiến hóa và token vào agy/history/
│   │   ├── rule_crystallizer.py       # Động cơ kết tinh quy tắc vào tệp vật lý và sinh unit tests
│   │   └── evolution_pipeline.py      # Bộ điều phối luồng tự học 7 công đoạn và lưu vết pipeline_trace
│   ├── slowtest/                      # Dedicated Slow-Loop Testing & Continual Evolution Subsystem
│   │   ├── orchestrator.py            # Động cơ điều phối Vòng Lặp Chậm trên 5,251 tasks
│   │   ├── comparator.py              # Động cơ so sánh Before vs After 5 bộ benchmark full
│   │   ├── swe_runner.py              # Động cơ SWE-bench full & Docker container runner
│   │   ├── simulation_logger.py       # Động cơ tự động sinh nhật ký mô phỏng tường thuật & sổ cái máy đọc
│   │   ├── logs/                      # Thư mục nhật ký mô phỏng (latest_simulation.md, simulation_history.jsonl)
│   │   ├── __init__.py                # Package exports
│   │   └── README.md                  # Hướng dẫn kiến trúc & vận hành Slowtest
│   ├── history/                       # Evolution History & Episodic Records (Lịch sử tự học)
│   │   ├── records.jsonl              # Nhật ký sự kiện tiến hóa máy đọc kèm full 7-stage pipeline_trace
│   │   ├── user_corrections.jsonl     # Lưu vết chi tiết các lần người dùng đính chính
│   │   └── README.md                  # Bảng tổng hợp lịch sử tiến hóa (Changelog trực quan)
│   └── workflows/                     # Control Plane: 8-Stage Sequential SDLC Playbooks (.md)
│       ├── README.md                  # Master Workflow Guide & Skills Matrix
│       ├── 01-requirements-analysis.md # Công đoạn 1: Khám phá & phân tích (rea, notebooklm, dispatch)
│       ├── 02-architecture-planning.md # Công đoạn 2: Kiến trúc & lập kế hoạch (antigravity-workflows, writing-skills)
│       ├── 03-ui-ux-design.md         # Công đoạn 3: UI/UX & Frontend (ui-ux-pro-max, frontend-design, design-it, ui-style)
│       ├── 04-backend-storage.md      # Công đoạn 4: Dữ liệu & Lưu trữ (data-storage-consistency)
│       ├── 05-implementation-tdd.md   # Công đoạn 5: Thực thi & TDD (windows-shell-reliability, powershell-windows, gpu-server-management)
│       ├── 06-verification-quality-gate.md # Công đoạn 6: Kiểm chứng & Gate (agy-auto, windows-shell-reliability)
│       ├── 07-deployment-infrastructure.md # Công đoạn 7: Triển khai & Release (cloudflare-pages, cloudflare-zero-trust)
│       └── 08-self-improving-evolution.md # Công đoạn 8: Tự cải tiến & Tiến hóa (skill-evolution, skill-evaluation, writing-skills)
├── docs/                              # Tài Liệu Kiến Trúc Kỹ Thuật
│   ├── ARCHITECTURE.md                # Tài liệu kiến trúc tổng thể này
│   ├── DUAL_LOOP_ARCHITECTURE.md      # Đặc tả kiến trúc song luồng: Vòng lặp nhanh & Vòng lặp chậm
│   ├── EVOLUTION_TRIGGERS.md          # 1. Tín hiệu kích hoạt & phân tầng vận hành
│   ├── SIGNAL_CLASSIFICATION.md       # 2. Phân định tín hiệu & phạm vi quy tắc
│   ├── HIERARCHICAL_MEMORY.md         # 3. Chi tiết 3 tầng bộ nhớ phân cấp
│   ├── SKILL_PROMOTION_GATES.md       # 4. Chi tiết các tầng chốt chặn thăng cấp skill & rule
│   ├── CONTRASTIVE_PROPOSE_PROBE_COMPOSE.md # 5. Động cơ tương phản Propose-Probe-Compose & lai ghép biến thể
│   ├── SKILL_EVALUATION_METRICS.md    # 6. Chi tiết 5 trục chỉ số, bảng điểm trọng số & cổng nâng cấp
│   ├── DOMAIN_KNOWLEDGE_RAG.md        # 7. Chi tiết kiến trúc RAG & quản trị nghiệp vụ
│   ├── domain/                        # Cấu trúc tri thức nghiệp vụ cục bộ (Local Knowledge Base)
│   │   ├── lexicon.md                 # Từ điển thuật ngữ, từ viết tắt & glossary
│   │   ├── entities.md                # Bản đồ thực thể & vòng đời chuyển đổi trạng thái
│   │   └── rules/                     # Quy chuẩn nghiệp vụ phân hệ (billing.md...)
│   └── TASKS.md                       # Lộ trình và danh sách công việc đã hoàn thành
├── tests/                             # Kiểm thử tự động (Unit, Invariant & Regression)
│   └── unit/                          # Isolated unit tests & Business Invariant tests
├── bot-tele/                          # Phân Hệ Telegram Bot (@belp-harness)
│   ├── config.py                      # Nạp biến môi trường an toàn (.env)
│   ├── subscriber_store.py            # Quản lý danh sách chat ID đăng ký (/start)
│   ├── telegram_notifier.py           # Định dạng & broadcast báo cáo luồng tự học 7 bước
│   ├── bot_listener.py                # Long-polling daemon nhận lệnh /start, /stop, /status
│   ├── README.md                      # Hướng dẫn kết nối Telegram BotFather
│   └── .env.example                   # Template biến môi trường (TELEGRAM_BOT_TOKEN)
├── bundle.js                          # Script gom tự động agy/rules & skills -> AGENTS.md
├── AGENTS.md                          # Bundle quy chuẩn nén cho toàn bộ agent
├── README.md                          # Hướng dẫn tổng quan kho lưu trữ
└── .gitignore                         # Bộ lọc file an toàn
```

---

## 7. Các Nguyên Tắc & Bảo Đảm Cốt Lõi (Architectural Invariants)

1. **Documentation First**: Mọi thay đổi kỹ thuật hoặc tính năng mới bắt buộc phải cập nhật tài liệu kỹ thuật trong `docs/` trước khi viết mã nguồn.
2. **Deterministic Verification First**: Chỉ tuyên bố hoàn thành khi toàn bộ các công cụ Python tất định (`ast_safety_guard.py`, `skill_evaluator.py`, `rule_evaluator.py`, `contrastive_composer.py`, `regression_benchmarks.py`) đạt exit code = 0 trên thực tế.
3. **Local-First Safety Invariant**: Khi không chắc chắn 100% một quy tắc là Global hay Local, bắt buộc phải lưu vào Local của dự án để bảo vệ Global Memory khỏi bị ô nhiễm.
4. **Zero Domain Amnesia**: Mọi quy tắc nghiệp vụ tự học mới đều phải được khóa bằng Business Unit Test để ngăn ngừa việc bị phai mờ trong tương lai.
5. **Zero-Regression Gate 10/10**: Bất kỳ sự tiến hóa scaffolding nào làm rớt dù chỉ 1 trong 10 bài test của Golden Benchmarks đều phải bị Rollback tức thì.
6. **Anti-Ghost Rules & Full Pipeline Trace Invariant**: CẤM chỉ lưu vết text phòng ngừa trong `records.jsonl` mà không kết tinh thành tệp quy tắc thực tế trên ổ đĩa (`agy/rules/` hoặc `docs/domain/rules/`); BẮT BUỘC lưu vết đủ 7 công đoạn trong trường `pipeline_trace`.
7. **Zero-Guessing & Clarification Invariant**: Khi yêu cầu có điểm mơ hồ vượt ngưỡng an toàn ($S_{\text{ambiguity}} > 0.55/0.35$ đo bởi `evaluate_ambiguity.py`) hoặc thiếu Scope/Goal rõ ràng, Agent TUYỆT ĐỐI CẤM đoán mò hay tự biên tự diễn; BẮT BUỘC phải dừng lại để hỏi làm rõ người dùng qua `ask_question` trước khi bắt đầu SDLC.
8. **Default Coding & Review Invariant (Ponytail Discipline)**: Mọi thao tác lập trình bắt buộc áp dụng nguyên lý Ponytail (thay đổi tối thiểu, YAGNI, không thêm abstraction thừa). Trước khi báo hoàn thành bắt buộc phải thực hiện review chất lượng (kiểm tra an toàn, tải, edge cases và nêu rõ những gì đã bỏ qua/chưa kiểm tra).

---

## 8. Cơ Sở Lý Thuyết & Danh Mục Trích Dẫn Học Thuật (Theoretical Foundations & Literature Citations)

Toàn bộ các thành phần kiến trúc trong **Native Antigravity Harness** được xây dựng trên nền tảng các công trình nghiên cứu khoa học và bài báo bình duyệt (peer-reviewed) uy tín hàng đầu trong giai đoạn 2021–2024:

```
                                  ┌────────────────────────────────────────────────────────┐
                                  │   CƠ SỞ LÝ THUYẾT & DANH MỤC TRÍCH DẪN HỌC THUẬT       │
                                  └───────────────────────────┬────────────────────────────┘
                                                              │
         ┌───────────────────────────────┬────────────────────┴───────────────┬───────────────────────────────┐
         ▼                               ▼                                    ▼                               ▼
 1. BỘ NHỚ & TRI THỨC            2. GIÀN GIÁO & GIAO DIỆN             3. TỰ HỌC & ĐỐI TRỌNG           4. KIỂM ĐỊNH TẤT ĐỊNH
  (CoALA, TMLR 2024)              (SWE-agent, NeurIPS 2024)            (DeepMind Test-Time, 2024)      (ICML 2023, ICLR 2024)
 • Working Memory (Context)      • Agent-Computer Interface           • Search against verifiers      • Goodhart's Law & Anti-Hacking
 • Episodic Memory (Traces)      • Linter-in-the-loop                 • Repeated parallel sampling    • Deterministic Exit Code 0
 • Semantic Memory (Rules)       • Scoped tool boundaries             • Contrastive Hypothesis (K=3)  • AST Static Verification
 • Procedural Memory (Skills)    • Shell execution reliability        • Verbal reinforcement loop     • Docker sandbox isolation
```

### 8.1. Kiến Trúc Nhận Thức & Mô Hình Bộ Nhớ 4 Tầng (CoALA Framework)
- **Bài báo gốc:** Sumers, T. R., Yao, S., Narasimhan, K., & Griffiths, T. L. (2024).  
  *"Cognitive Architectures for Language Agents"*. **Transactions on Machine Learning Research (TMLR)**.  
  Link trích dẫn: [arXiv:2309.02427](https://arxiv.org/abs/2309.02427).
- **Ứng dụng vào Harness:** Phân định dứt khoát 4 phân vùng bộ nhớ:
  1. *Working Memory*: Cửa sổ context ngữ cảnh tức thời (`transcript.jsonl`).
  2. *Episodic Memory*: Lịch sử đính chính và bài học thất bại (`user_corrections.jsonl`, `records.jsonl`).
  3. *Semantic Memory*: Tri thức quy tắc kiến trúc bất biến (`agy/rules/`, `AGENTS.md`).
  4. *Procedural Memory*: Thư viện kỹ năng và công cụ thao tác tự động (`agy/skills/`).

### 8.2. Hạ Tầng Giàn Giáo & Giao Diện Tác Nhân (Agent-Computer Interfaces - ACI)
- **Bài báo gốc:** Yang, J., Jimenez, C. E., Wettig, A., Lieret, K., Yao, S., Narasimhan, K., & Press, O. (Princeton University, 2024).  
  *"SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering"*. **NeurIPS 2024**.  
  Link trích dẫn: [arXiv:2405.15793](https://arxiv.org/abs/2405.15793).
- **Ứng dụng vào Harness:** Chứng minh rằng mô hình nền thô (raw LLM) gặp trần năng lực thấp khi thao tác trên codebase lớn. Việc thiết lập giàn giáo ACI (bắt lỗi cú pháp tại chỗ, linter-in-the-loop, giới hạn phạm vi file, kiểm soát shell thực thi) nâng cao hiệu năng giải quyết vấn đề repository gấp 4 lần mà không cần thay đổi trọng số mô hình.

### 8.3. Tự Học Bằng Phản Tư Bằng Lời & Tích Lũy Kỹ Năng Liên Tục
- **Bài báo 1 (Reflexion):** Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023).  
  *"Reflexion: Language Agents with Verbal Reinforcement Learning"*. **NeurIPS 2023**.  
  Link trích dẫn: [arXiv:2303.11366](https://arxiv.org/abs/2303.11366).  
  *Ứng dụng:* Thay vì cập nhật trọng số gradient (vốn tốn kém và gây quên tri thức cũ), agent chuyển đổi tín hiệu lỗi môi trường thành các ghi chú tự phản tư (verbal reflection) lưu trữ trong Episodic Memory để điều chỉnh hành vi ở các lượt sau.
- **Bài báo 2 (Voyager):** Wang, G., Xie, Y., Jiang, Y., Mandlekar, A., Xiao, C., Zhu, Y., Fan, L., & Anandkumar, A. (2023).  
  *"Voyager: An Open-Ended Embodied Agent with Large Language Models"*. **NeurIPS 2023**.  
  Link trích dẫn: [arXiv:2305.16291](https://arxiv.org/abs/2305.16291).  
  *Ứng dụng:* Cơ chế tổng hợp kỹ năng tự động (skill synthesis), kiểm thử mã trong sandbox và bổ sung kỹ năng mới vào thư viện kỹ năng có khả năng tái sử dụng (Procedural Memory).

### 8.4. Mở Rộng Tính Toán Khi Suy Luận & Động Cơ Đối Trọng Đa Biến Thể
- **Bài báo 1 (Test-Time Compute Scaling):** Snell, C., Lee, J., Xu, K., & Kumar, A. (Google DeepMind & UC Berkeley, 2024).  
  *"Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters"*.  
  Link trích dẫn: [arXiv:2408.03314](https://arxiv.org/abs/2408.03314).  
  *Ứng dụng:* Thay vì mở rộng pretraining, việc tăng cường năng lực tính toán tại thời điểm suy luận (Inference Compute) thông qua tìm kiếm có kiểm định (verifier-guided search) và thử nghiệm song song nhiều ứng viên đối trọng mang lại bước nhảy vọt về hiệu năng.
- **Bài báo 2 (Repeated Sampling & Coverage Expansion):** Brown, B., Juravsky, J., Ryan, E., Clark, C., & Zettlemoyer, L. (2024).  
  *"Large Language Monkeys: Scaling Inference Compute with Repeated Sampling"*.  
  Link trích dẫn: [arXiv:2407.21787](https://arxiv.org/abs/2407.21787).  
  *Ứng dụng:* Xây dựng động cơ **Contrastive Propose-Probe-Compose ($K=3$)** sinh các giả thuyết đối trọng theo các trục trực giao (Semantic vs. Procedural vs. Structural) để tối đa hóa không gian tìm kiếm lời giải.

### 8.5. Chống Hiện Tượng Tự Chấm Điểm Ảo (Reward Hacking & Verifier Ground Truth)
- **Bài báo 1 (Reward Model Overoptimization):** Gao, L., Schulman, J., & Hilton, J. (OpenAI, 2023).  
  *"Scaling Laws for Reward Model Overoptimization"*. **ICML 2023**.  
  Link trích dẫn: [arXiv:2210.10760](https://arxiv.org/abs/2210.10760).  
  *Ứng dụng:* Hiện tượng Định luật Goodhart: Khi một độ đo (hoặc một LLM tự chấm điểm) được dùng làm mục tiêu tối ưu, nó sẽ nhanh chóng mất đi tính chính xác (Agent sẽ sinh văn bản nịnh tai hoặc lách luật để qua ải). Do đó, Belp Harness áp dụng chốt chặn **Zero-Self-Grading Invariant**: Mọi kiểm định bắt buộc phải do trình thông dịch Python, bộ kiểm tra AST tĩnh và kiểm thử đơn vị độc lập thực thi.
- **Bài báo 2 (SWE-bench):** Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., & Narasimhan, K. (Princeton & OpenAI, 2024).  
  *"SWE-bench: Can Language Models Resolve Real-World GitHub Issues?"*. **ICLR 2024**.  
  Link trích dẫn: [arXiv:2310.06770](https://arxiv.org/abs/2310.06770).  
  *Ứng dụng:* Xác lập tiêu chuẩn kiểm thử cấp độ repository thực tế qua Git Diff và Unit Test Pass.
- **Bài báo 3 (BigCodeBench):** Zhuo, T. Y., Vu, M. N., Chim, J., et al. (2024).  
  *"BigCodeBench: Benchmarking Code Generation with Diverse Function Calls and Complex Instructions"*.  
  Link trích dẫn: [arXiv:2406.15877](https://arxiv.org/abs/2406.15877).
