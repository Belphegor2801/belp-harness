# Kiến Trúc Song Luồng: Vòng Lặp Nhanh & Vòng Lặp Chậm
## Dual-Loop System Architecture: Fast-Loop (System 1) & Slow-Loop (System 2)

> **Tài liệu đặc tả kiến trúc kỹ thuật của Belp Harness**: Mô hình hóa cơ chế tự tiến hóa scaffolding thông qua kiến trúc song luồng (Dual-Loop) lấy cảm hứng từ Hệ thống 1 (Nhanh, Trực giác, Thực thi theo luật) và Hệ thống 2 (Chậm, Suy tư, Khảo thí diện rộng và Kết tinh quy tắc) của Daniel Kahneman.

---

## 1. Bản Chất Triết Lý Kiến Trúc Song Luồng

Hệ thống Belp Harness không can thiệp vào trọng số mô hình (Model Weights Frozen). Thay vào đó, trí thông minh và năng lực tác vụ của Agent được gia tăng liên tục thông qua **sự tiến hóa hạ tầng điều phối (Scaffolding Evolution)** được vận hành bởi hai chu trình phản hồi bổ trợ lẫn nhau:

```mermaid
flowchart TB
    subgraph FastLoop["⚡ VÒNG LẶP NHANH (FAST LOOP — SYSTEM 1: RUNTIME EXECUTION &amp; STAGE 08)"]
        direction TB
        F_In["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>👤 Yêu Cầu Đầu Vào (User Request)</b><br/>Chỉ thị lập trình, sửa lỗi hoặc tra cứu thông tin</div>"]
        F_GSCA{"<div align='center' style='min-width: 420px; padding: 4px 8px;'><b>🔍 Chốt Chặn Mơ Hồ (evaluate_ambiguity.py)</b><br/>Đo ma trận GSCA • Cưỡng chế hỏi khi Score &gt; 0.55</div>"}
        F_SDLC["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>🛠️ Thực Thi Chuẩn (Stage 01–07: SDLC &amp; Ponytail)</b><br/>Minimal Viable Diff • Tuân thủ YAGNI • TDD tại chỗ</div>"]
        F_Reflect{"<div align='center' style='min-width: 420px; padding: 4px 8px;'><b>🔍 Soi Chiếu Quỹ Đạo (context_reflector.py)</b><br/>Kiểm tra 4 tín hiệu: Local Min &ge; 2 lỗi, Đính chính</div>"}
        F_Stage08["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>🧠 Tự Học Tại Chỗ (Stage 08: Self-Improving Engine)</b><br/>Nén lỗi • Kích hoạt Propose-Probe-Compose • Vá code</div>"]
        F_Out["<div align='center' style='min-width: 420px; padding: 4px 8px;'><b>🎉 Bàn Giao Kết Quả (Successful Delivery)</b><br/>Đã vượt qua chốt chặn an toàn &amp; nghiệm thu đạt</div>"]

        F_In --> F_GSCA
        F_GSCA -- "Rõ ràng (&le; 0.55)" --> F_SDLC
        F_SDLC --> F_Reflect
        F_Reflect -- "Thực thi chuẩn / Không bế tắc" --> F_Out
        F_Reflect -- "Bế tắc / Người dùng đính chính" --> F_Stage08
        F_Stage08 -- "Tự vá lỗi &amp; Tái thực thi" --> F_SDLC
    end

    subgraph DataBridge["🌉 TẦNG GIAO TIẾP DỮ LIỆU &amp; BỘ NHỚ (DATA BRIDGE &amp; MEMORY)"]
        direction LR
        TeleStore[("<div align='center' style='min-width: 420px; padding: 4px 8px;'><b>📝 Kho Dữ Liệu Thực Địa (Telemetry &amp; Corrections)</b><br/>user_corrections.jsonl • Dấu vết bế tắc • Traces</div>")]
        KnowledgeStore[("<div align='center' style='min-width: 420px; padding: 4px 8px;'><b>📚 Kho Tri Thức Hạ Tầng (Procedural &amp; Semantic)</b><br/>AGENTS.md • agy/rules/ • docs/domain/rules/</div>")]
    end

    subgraph SlowLoop["🪐 VÒNG LẶP CHẬM (SLOW LOOP — SYSTEM 2: CONTINUAL REFLECTION &amp; BENCHMARK EVOLUTION)"]
        direction TB
        S_Trigger["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>⏰ Tín Hiệu Khởi Động Vòng Lặp Chậm</b><br/>Định kỳ hàng đêm/tuần • Pass rate tụt dưới sàn 80%</div>"]
        S_Bench["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>📊 Khảo Thí Diện Rộng (5,251 Tasks)</b><br/>Extended 500 • HumanEval • MBPP • GSM8K • SWE-bench</div>"]
        S_Harvest["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>🔍 Thu Hoạch Lỗi &amp; Gom Cụm (Failure Harvester)</b><br/>Trích xuất 386 tasks fail • Gom cụm theo Root Cause</div>"]
        S_PPC["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>🔬 Động Cơ Tương Phản (K=3 Propose-Probe-Compose)</b><br/>H1 Semantic ⊕ H2 Procedural ⊕ H3 Structural Guard</div>"]
        S_Winner["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>🏆 Lai Ghép Biến Thể H* (Hybrid Synthesis)</b><br/>Vượt trội ứng viên đơn lẻ • Bước nhảy Pareto &Delta;S &ge; +3.0</div>"]
        S_Gate{"<div align='center' style='min-width: 420px; padding: 4px 8px;'><b>🛡️ Cổng Kiểm Định Khắt Khe (Verification Gate)</b><br/>AST Clean • Rule Evaluator 100 • 10/10 Golden Bench</div>"}
        S_Cryst["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>💎 Kết Tinh Quy Tắc Vật Lý Vào Ổ Đĩa</b><br/>Ghi agy/rules/ • bundle.js AGENTS.md • Khóa unit test</div>"]
        S_Seal["<div align='left' style='min-width: 420px; padding: 4px 8px;'><b>🔐 Niêm Phong Mật Mã &amp; Báo Cáo Telegram</b><br/>Băm Merkle Root baselines • Broadcast @belp_harness_bot</div>"]

        S_Trigger --> S_Bench --> S_Harvest --> S_PPC --> S_Winner --> S_Gate
        S_Gate -- "Phê duyệt" --> S_Cryst --> S_Seal
    end

    %% Tương tác qua lại giữa 2 vòng lặp
    F_Stage08 -- "Ghi đính chính &amp; sự kiện" --> TeleStore
    F_Stage08 -- "Kết tinh quy tắc tại chỗ" --> KnowledgeStore
    TeleStore --> S_Harvest
    S_Cryst --> KnowledgeStore
    KnowledgeStore -- "Nạp Scaffolding mới cho phiên sau" --> F_GSCA
```

---

## 2. Bảng So Sánh Chi Tiết Hai Vòng Lặp

| Tiêu chí | ⚡ Vòng Lặp Nhanh (Fast Loop — System 1) | 🪐 Vòng Lặp Chậm (Slow Loop — System 2) |
| :--- | :--- | :--- |
| **Bản chất triết lý** | **Thực thi tác vụ trực tiếp (Task Execution)** theo kỷ luật nghiêm ngặt. | **Suy ngẫm & Tái cấu trúc tri thức (Reflection & Rule Evolution)**. |
| **Chu kỳ kích hoạt** | Mỗi turn hội thoại, mỗi câu lệnh, mỗi task lập trình người dùng gửi vào. | Định kỳ (hàng đêm / hàng tuần) hoặc khi kiểm chuẩn phát hiện tụt pass rate. |
| **Độ trễ phản hồi (Latency)** | **Vài giây đến vài phút** (Per-turn execution). | **Vài chục phút đến vài giờ** (Chạy qua hàng nghìn benchmark). |
| **Dữ liệu đầu vào** | Câu nhắc (Prompt), yêu cầu của người dùng, context hiện tại. | Toàn bộ 5 bộ benchmark (5,251 tasks), log đính chính `user_corrections.jsonl`. |
| **Động cơ điều phối** | `evaluate_ambiguity.py`, `context_reflector.py`, Ponytail Discipline. | `orchestrator.py`, `comparator.py`, `contrastive_composer.py`. |
| **Phạm vi thẩm định** | Cục bộ trong phiên: Code thay đổi, unit tests của bài toán hiện tại. | Diện rộng: 5,251 bài test thực tế + 10/10 Golden Regression Benchmarks. |
| **Cơ chế xử lý lỗi** | Bắt lỗi trực tiếp $\to$ Sửa lỗi tối thiểu tại chỗ (TDD). Nếu bế tắc $\ge 2$ lần $\to$ Báo động. | Gom cụm lỗi $\to$ Sinh 3 biến thể $H_1, H_2, H_3$ $\to$ Chấm điểm 5 trụ cột $\to$ Lai ghép $H^*$. |
| **Dữ liệu đầu ra** | Code chạy được, tài liệu kỹ thuật cập nhật, telemetry log. | Quy tắc vật lý trên ổ đĩa (`agy/rules/`), bản ghi tiến hóa `records.jsonl`. |
| **Chốt chặn an toàn** | AST Safety Guard (cấm `@ts-ignore`, `# noqa`), unit test tại chỗ. | Zero-Regression Gate (10/10 Benchmarks), Rule Evaluator $\ge 95.0$, Merkle Root. |
| **Chi phí Token** | Thấp (chỉ tốn token cho task hiện tại). | Cao (phân bổ theo hạn mức tuần, kiểm soát qua `token_tracker.py`). |

---

## 3. Cơ Chế Tương Tác Song Hướng (Bi-Directional Coupling)

Điểm cốt lõi làm nên sức mạnh tự tiến hóa của Belp Harness là **hai vòng lặp không tách rời nhau** mà tạo thành một vòng xoắn ốc nâng cao năng lực liên tục:

### 3.1. Chiều Xuôi: Vòng Lặp Nhanh Tiếp Sức Cho Vòng Lặp Chậm (Fast $\to$ Slow)
Trong quá trình tương tác hàng ngày, Vòng Lặp Nhanh liên tục ghi nhận các dữ liệu thực địa:
1. **Lịch sử đính chính (`user_corrections.jsonl`)**: Mỗi khi người dùng chỉnh sửa, chê hoặc bắt agent đổi cách làm, tín hiệu này được lưu lại kèm từ khóa phát hiện.
2. **Dấu vết bế tắc (Local Minimum Traps)**: Khi Agent thử sửa một lỗi quá 2 lần không thành công, dấu vết lỗi và 3 dòng traceback tinh chất được nén lại.
3. **Bài test thất bại trong Open-World**: Các bài test chưa vượt qua trong 5,251 tasks được đưa vào hàng đợi `failed_tasks`.

### 3.2. Chiều Ngược: Vòng Lặp Chậm Nâng Cấp Vòng Lặp Nhanh (Slow $\to$ Fast)
Vòng Lặp Chậm hoạt động ở hậu trường, lấy dữ liệu lỗi ở trên để giải quyết rốt ráo:
1. **Tiến hóa Quy chuẩn Tĩnh (Semantic Memory)**: Kết tinh điều khoản cấm đoán và chuẩn mực mới vào `agy/rules/`, tự động gom vào `AGENTS.md`. Ngay ở phiên tiếp theo, Vòng Lặp Nhanh đã được trang bị luật mới mà không cần retrain LLM.
2. **Khóa Chốt chặn Khách quan (Structural Invariants)**: Sinh các companion unit test nạp vào `tests/unit/test_business_invariants.py`. Khi Vòng Lặp Nhanh giải bài toán tương tự, bộ test này đóng vai trò "lưới an toàn" ngăn chặn tái phạm.
3. **Cập nhật Tri thức Nghiệp vụ (Local Domain RAG)**: Nạp các entity, lexicon và domain rules vào `docs/domain/`, giúp Vòng Lặp Nhanh hiểu sâu ngữ cảnh nghiệp vụ đặc thù của dự án.

---

## 4. Chi Tiết Kiến Trúc Từng Vòng Lặp

### 4.1. Chi Tiết Vòng Lặp Nhanh (Fast Loop)
```
[User Request]
       │
       ▼
[Ambiguity Evaluator (evaluate_ambiguity.py)]
   ├─► Score > 0.55 ──► [ask_question (Bắt buộc hỏi làm rõ, cấm đoán mò)]
   └─► Score ≤ 0.55 ──► [Tiếp tục thực thi]
       │
       ▼
[Context Injection (AGENTS.md + Top-2 User Corrections + Domain Rules)]
       │
       ▼
[Ponytail Minimalist Coding (YAGNI, Minimal Viable Diff)]
       │
       ▼
[In-Session AST Safety Guard (Quét cấm @ts-ignore, # noqa, private keys)]
       │
       ▼
[Local Test Execution (npm test / pytest)]
   ├─► Passed (Không bế tắc) ──► [Nghiệm thu & Bàn giao]
   └─► Failed / User Correction (Khớp 4 tín hiệu tự học)
            │
            ▼
       [Stage 08: Tự Học Tại Chỗ (evolution_pipeline.py)]
            ├─► Nén chẩn đoán lỗi (diagnostic_condenser.py)
            ├─► Sinh K=3 biến thể & lai ghép H*
            ├─► Kết tinh quy tắc vào agy/rules/ hoặc docs/domain/
            └─► Tự vá code & Tái chạy test ──► [Bàn giao đạt chuẩn]
```

### 4.2. Chi Tiết Vòng Lặp Chậm (Slow Loop)
```
[Kích hoạt định kỳ / Pass rate tụt]
       │
       ▼
[Khảo thí diện rộng: 5 bộ benchmark (5,251 tasks)]
       │
       ▼
[Failure Harvester: Trích xuất & gom cụm các bài test fail]
       │
       ▼
[Động cơ Propose-Probe-Compose (contrastive_composer.py)]
   ├─► H1 (Semantic Axis): Tạo điều khoản quy tắc tĩnh
   ├─► H2 (Procedural Axis): Tạo checklist & script kiểm tra tĩnh
   └─► H3 (Structural Axis): Tạo companion unit test khóa bất biến
       │
       ▼
[Thử nghiệm trong 3 Sandbox phân nhánh & Chấm điểm 5 trụ cột]
       │
       ▼
[Hội đồng Trọng tài: Lai ghép trực giao tạo Biến thể H* (Synergy Gain ≥ +3.0)]
       │
       ▼
[Cổng Kiểm định Tất định (Verification Gate)]
   ├─► AST Safety Guard: Clean (0 vi phạm)
   ├─► Rule Evaluator: S_rule ≥ 95.0 (0 từ ngữ mơ hồ)
   └─► Golden Regression: 10/10 Benchmarks PASSED (100% Zero-Regression)
       │
       ▼
[Kết tinh Quy tắc Vật lý (rule_crystallizer.py)]
   ├─► Ghi tệp thật vào agy/rules/ hoặc docs/domain/rules/
   ├─► Chạy node bundle.js đồng bộ AGENTS.md
   └─► Khóa test vào tests/unit/test_business_invariants.py
       │
       ▼
[Niêm phong Toàn vẹn (baseline_integrity_guard.py)]
   ├─► Tái băm Merkle Root toàn bộ kho lưu trữ
   ├─► Niêm phong baselines_manifest.json
   └─► Ghi bản ghi sự kiện có cấu trúc vào agy/history/records.jsonl
       │
       ▼
[Báo cáo Tự Động Telegram (@belp_harness_bot)]
```

---

## 5. Kết Luận Kiến Trúc

Kiến trúc Song Luồng (Dual-Loop) giải quyết trọn vẹn sự đánh đổi kinh điển trong kỹ thuật phần mềm ứng dụng AI:
* **Nếu chỉ có Vòng Lặp Nhanh**: Agent chạy nhanh nhưng "học vẹt", hay quên, dễ mắc lại sai lầm cũ khi đổi phiên hội thoại (Domain Amnesia).
* **Nếu chỉ có Vòng Lặp Chậm**: Hệ thống quá nặng nề, tốn kém token và độ trễ quá lớn để phục vụ người dùng tương tác trực tiếp.
* **Sự kết hợp Song Luồng**: Vòng Lặp Nhanh đảm bảo **tốc độ phản hồi và sự tinh gọn tức thì**, trong khi Vòng Lặp Chậm đảm bảo **sự hoàn thiện vững chắc, miễn nhiễm hồi quy và tự tiến hóa không giới hạn**.

---

## 6. Nền Tảng Lý Thuyết & Danh Mục Bài Báo Trích Dẫn (Theoretical Foundations & Citations)

Kiến trúc Song Luồng trong Belp Harness được thiết kế dựa trên các công trình lý thuyết điều khiển học (Cybernetics) và trí tuệ nhân tạo tác tử (Language Agent Architecture):

1. **Daniel Kahneman (2011)**:  
   *"Thinking, Fast and Slow"*, Farrar, Straus and Giroux.  
   *Nguyên lý:* Phân tách hệ thống tư duy thành **Hệ thống 1** (nhanh, tự động, theo thói quen/rules sẵn có) và **Hệ thống 2** (chậm, đòi hỏi nỗ lực tính toán, suy ngẫm có chủ đích và phân tích đa biến thể).
2. **Chris Argyris & Donald Schön (1978)**:  
   *"Organizational Learning: A Theory of Action Perspective"*, Addison-Wesley.  
   *Nguyên lý:* **Single-Loop Learning** (sửa lỗi hành động tức thời để đạt mục tiêu trong khuôn khổ luật định) đối trọng với **Double-Loop Learning** (thay đổi chính các giả định ngầm, chuẩn mực và quy tắc nền tảng của hệ thống).
3. **Shinn et al. (NeurIPS 2023)**:  
   *"Reflexion: Language Agents with Verbal Reinforcement Learning"*, [arXiv:2303.11366](https://arxiv.org/abs/2303.11366).  
   *Nguyên lý:* Sử dụng phản tư bằng lời (verbal self-reflection) từ thất bại của Vòng lặp Nhanh làm tín hiệu đầu vào cho Vòng lặp Chậm cập nhật bộ nhớ dài hạn mà không cần fine-tune trọng số mô hình.
4. **Kumar et al. (Google DeepMind, 2024)**:  
   *"Training Language Models to Self-Correct via Reinforcement Learning (SCoRe)"*, [arXiv:2409.12917](https://arxiv.org/abs/2409.12917).  
   *Nguyên lý:* Cơ chế tự sửa sai nhiều tầng (multi-turn self-correction) đòi hỏi sự kết hợp chặt chẽ giữa bộ sinh giả thuyết và bộ thẩm định khách quan để tránh rơi vào bẫy suy thoái (degradation collapse).
5. **Wang et al. (NeurIPS 2023)**:  
   *"Voyager: An Open-Ended Embodied Agent with Large Language Models"*, [arXiv:2305.16291](https://arxiv.org/abs/2305.16291).  
   *Nguyên lý:* Chu trình học tập liên tục suốt đời (lifelong learning loop) thông qua việc kết tinh kỹ năng thành mã nguồn kiểm thử được và tái sử dụng cho các tác vụ tương lai.
