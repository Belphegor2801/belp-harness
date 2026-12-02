# Cơ Chế Tương Phản Propose – Probe – Compose & Đa Biến Thể
## Contrastive Propose-Probe-Compose Engine, Multi-Variant Probing & Hybrid Synthesis

---

## 1. Cơ Sở Lý Thuyết & Trích Dẫn Học Thuật Thực Nghiệm

### 1.1. Nền Tảng: Mở Rộng Tính Toán Tại Thời Điểm Chạy (Test-Time Compute Scaling)
Cơ chế **Propose – Probe – Compose** được xây dựng trực tiếp trên các phát hiện học thuật đột phá trong giai đoạn 2023–2024 về tối ưu hóa tính toán khi suy luận (Inference-Time Search):

1. **Snell et al. (Google DeepMind & UC Berkeley, 2024)**:  
   *"Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters"*, [arXiv:2408.03314](https://arxiv.org/abs/2408.03314).  
   > *Luận điểm cốt lõi:* Phân bổ năng lực tính toán linh hoạt tại thời điểm suy luận thông qua cơ chế tìm kiếm có kiểm định (search against verifiers) và sinh nhiều giả thuyết song song đạt hiệu quả vượt trội gấp nhiều lần so với việc tăng kích thước trọng số pre-training hoặc fine-tuning mô hình.

2. **Brown et al. (2024)**:  
   *"Large Language Monkeys: Scaling Inference Compute with Repeated Sampling"*, [arXiv:2407.21787](https://arxiv.org/abs/2407.21787).  
   > *Luận điểm cốt lõi:* Việc lấy mẫu lặp lại (repeated parallel sampling) qua nhiều biến thể đối trọng, kết hợp với bộ lọc kiểm chứng tất định (verifier filter), giúp mở rộng tỷ lệ bao phủ (coverage expansion) trên SWE-bench và các tác vụ lập trình thực tế từ 15% lên trên 50%.

3. **Gao, Schulman, & Hilton (OpenAI, ICML 2023)**:  
   *"Scaling Laws for Reward Model Overoptimization"*, [arXiv:2210.10760](https://arxiv.org/abs/2210.10760).  
   > *Luận điểm cốt lõi:* Hiện tượng Reward Hacking (Định luật Goodhart) xuất hiện phổ biến khi LLM tự chấm điểm cho mình. Do đó, pha **Probe** và **Compose** bắt buộc phải sử dụng các chốt chặn kiểm thử tất định bằng mã thực thi (Exit code 0, AST syntax check) thay vì dựa vào LLM self-grading.

### 1.2. Thách Thức "Không Có Ground-Truth Ở Test-Time" & Giải Pháp Tương Phản
Trong môi trường thế giới mở (Open-World), tác vụ mà Agent đối mặt là các bài toán mới, không có sẵn ground-truth verifiers từ trước:
- **Nguyên lý Đóng Băng Trọng Số (Frozen Model Weights):** Không fine-tune mô hình nền để tránh suy thoái năng lực tổng quát (Catastrophic Forgetting).
- **Động cơ đối trọng đa nhánh (Contrastive Hypothesis Probing):** Thay vì thử 1 cách ngẫu nhiên rồi hy vọng đúng (single-stream trial-and-error), hệ thống sinh 2–3 biến thể thuộc các trục trực giao (**Propose: Semantic vs. Procedural vs. Structural**) $\rightarrow$ chạy thử song song trong sandbox biệt lập `workspace="branch"` (**Probe**) $\rightarrow$ phân tích chênh lệch quỹ đạo và lai ghép thành phần ưu tú nhất (**Compose: Hybrid Synthesis**).

---

## 2. Sự Thay Đổi Trong Mô Hình Của Chúng Ta (Before vs. After)

Việc áp dụng cơ chế này biến đổi công đoạn tự học **Stage 08 (Self-Improving Evolution)** trong Native Antigravity Harness:

```
[MÔ HÌNH CŨ: ĐƠN LUỒNG - THỬ & HY VỌNG]
Lỗi lặp lại ──> 1 Generator sinh 1 biến thể ──> Chạy thử trong 1 Sandbox ──> Đạt thì giữ, trượt thì thử lại từ đầu
(Nhược điểm: Mang tính may rủi ngẫu nhiên, không bóc tách được nguyên nhân vì sao sửa thành công hay thất bại)

                                            ▼

[MÔ HÌNH MỚI: TƯƠNG PHẢN ĐA BIẾN THỂ (ADAPTIVE DUAL/TRI-PROBE)]
Lỗi lặp lại (≥ 2 lần)
   │
   ├──> PROPOSE: Sinh 2 - 3 biến thể đối trọng trực giao (Semantic vs. Procedural vs. Structural)
   │
   ├──> PROBE: Chạy song song trong các Sandbox độc lập (workspace="branch") trên cùng bài test
   │
   └──> DETERMINISTIC COMPOSE:
           1. Phễu sàng lọc 3 vòng chọn biến thể xuất sắc nhất
           2. Bóc tách quỹ đạo tương phản (Differential Trace Attribution)
           3. Hợp nhất lai ghép (Hybrid Synthesis): H* = Rule(A) ⊕ Tool(B) ⊕ Workflow(C)
```

---

## 3. Ma Trận 4 Trục Đột Biến & Phân Bổ Biến Thể Khi $K = 2$ và $K = 3$

Để ngăn chặn LLM sinh ra các biến thể "rác" (chỉ đổi từ ngữ đồng nghĩa), mọi biến thể bắt buộc phải được ánh xạ vào **4 Trục Đột Biến Trực Giao**:

```
                               ┌────────────────────────────────────────────────────────┐
                               │   4 TRỤC ĐỘT BIẾN HẠ TẦNG (MUTATION AXES)              │
                               └───────────────────────────┬────────────────────────────┘
                                                           │
              ┌───────────────────────────┬────────────────┴───────────────────────────┬───────────────────────────┐
              ▼                           ▼                                            ▼                           ▼
      TRỤC 1: SEMANTIC           TRỤC 2: PROCEDURAL                           TRỤC 3: STRUCTURAL           TRỤC 4: CONTEXTUAL
     (Prompt & Constraint)        (Tool & Automation)                          (Workflow & Topology)        (Memory & Retrieval)
  • Thêm Negative Constraint   • Viết Script Python tất định                • Chẻ nhỏ usecase đa bước    • Inject Few-shot samples
  • Đổi Persona / Role         • Thêm Regex / AST Validator                 • Thêm bước Verify Gate      • Rút gọn / Đổi Lexicon
  • Siết chặt Checklist        • Bổ sung Tool API mới                       • Tách 2 Subagents độc lập   • Kéo tài liệu từ RAG
```

### 3.1. Cấu Hình Khi $K = 2$ (Adaptive Dual-Probe - Khuyến Nghị Mặc Định)
* **Biến thể A (Trục 1: Semantic Mutation):** Can thiệp vào nhận thức/vùng chú ý của LLM bằng Negative Constraints và checklist nghiêm ngặt trong `agy/rules/`.
* **Biến thể B (Trục 2: Procedural Mutation):** Cưỡng chế kỹ thuật bằng công cụ tất định, viết script Python validator trong `agy/skills/<skill>/scripts/`.

### 3.2. Cấu Hình Khi $K = 3$ (The Paradigm Triad - Bộ Ba Đối Trọng Hoàn Hảo)
Nếu mở rộng lên 3 biến thể, **Biến thể thứ 3 bắt buộc phải tập trung vào Trục 3: Structural / Workflow Mutation**:

* **Tại sao phải là Structural?**  
  Cả Biến thể A và B đều mắc chung điểm mù: **Đơn Agent nguyên khối (Monolithic Agent)**. Agent vừa lập trình vừa tự kiểm tra nên dễ rơi vào bẫy *"Vừa đá bóng vừa thổi còi"* (Self-Evaluation Blindspot).
* **Nhiệm vụ của Biến thể C (Structural):**
  1. **Mô hình Maker – Checker:** Tách thành 2 Subagents độc lập (Subagent 1 viết mã $\rightarrow$ Subagent 2 độc lập phản biện/soi lỗi).
  2. **Trạm kiểm soát 2 pha (Two-Phase Gated Execution):** Ép luồng phải chạy qua pha Dry-run / Pre-flight trước khi được ghi file thật.

---

## 4. Ba Định Luật Bắt Buộc Khi Sinh Biến Thể (Proposer Invariants)

1. **Định Luật Trực Giao Tuyệt Đối (The Orthogonality Invariant):**  
   Các biến thể sinh ra bắt buộc phải thuộc về các trục khác nhau ($V_A \in \text{Axis 1}, V_B \in \text{Axis 2}, V_C \in \text{Axis 3}$). CẤM sinh 2 biến thể cùng 1 trục chỉ khác nhau về cách diễn đạt lời văn.
2. **Định Luật Đơn Biến (Single-Variable Mutation):**  
   Mỗi biến thể chỉ được phép can thiệp vào duy nhất 1 thành phần để khâu Compose có thể bóc tách công trạng (Credit Assignment).
3. **Định Luật Tiền Kiểm An Toàn (Pre-Probe AST Gate):**  
   Mọi script hoặc mã nguồn sinh ra trong các biến thể phải vượt qua [`ast_safety_guard.py`](../agy/eval/ast_safety_guard.py) (0 vi phạm) trước khi được cấp quyền thực thi trong bước Probe.

---

## 5. Cơ Chế Thẩm Quyết Của Khâu Compose: Chọn Biến Thể Nào?

Sau khi bước Probe hoàn thành, khâu Compose sử dụng **Phễu Sàng Lọc 3 Vòng (The 3-Tier Elimination Funnel)** để đưa ra quyết định tất định:

```mermaid
flowchart TD
    Probes["Hồ sơ thực thi của các biến thể<br/>(Execution Trajectories)"] --> Round1{"VÒNG 1: HARD KNOCKOUT GATE<br/>1. Sửa được bài test lỗi ban đầu?<br/>2. M1_Security == 100.0?<br/>3. Golden Benchmarks == 5/5 Pass?"}
    
    Round1 -- "Trượt bất kỳ điều kiện nào" --> Discard["Loại bỏ biến thể hỏng"]
    Round1 -- "Pass 100%" --> Round2{"VÒNG 2: BẢNG ĐIỂM 5 TRỤC (S_skill)<br/>So sánh điểm tổng hợp S = Σ (w_i × M_i)<br/>Yêu cầu: S >= S_old + 1.5 và M2 >= M2_old"}
    
    Round2 -- "Có biến thể vượt trội rõ rệt (Delta >= 2.0)" --> Winner["CHỌN BIẾN THỂ ĐIỂM CAO NHẤT"]
    
    Round2 -- "Các biến thể có điểm số ngang nhau (Delta < 1.0)" --> Round3{"VÒNG 3: ĐỊNH LUẬT LƯỠI DAO OCKHAM<br/>(Ockham's Razor: Tinh gọn & Rẻ hơn thắng)"}
    
    Round3 --> PriorityOrder["Thứ tự ưu tiên:<br/>1. Semantic (Prompt: Rẻ nhất, 0 latency)<br/>2. Procedural (Script: Bền vững, ít tốn)<br/>3. Structural (Workflow: Tốn token nhất)"]
    PriorityOrder --> Winner
```

* **Vòng 1 (Hard Knockout Gate):** Loại bỏ mọi biến thể không sửa được lỗi, chứa mã độc hoặc làm rớt bất kỳ benchmark hồi quy nào.
* **Vòng 2 (5-Pillar Scorecard Ranking):** Chấm điểm theo thang 100 (Security 25%, Correctness 30%, Trigger 15%, Cost 15%, Ecosystem 15%). Biến thể có điểm cao nhất và thỏa mãn nguyên tắc Pareto sẽ chiến thắng.
* **Vòng 3 (Định luật Lưỡi dao Ockham):** Nếu điểm tương đương nhau, luôn ưu tiên giải pháp tinh gọn nhất:
  $$\text{Semantic (Prompt)} \succ \text{Procedural (Tool/Script)} \succ \text{Structural (Multi-Agent)}$$

---

## 6. Cơ Chế Lai Ghép Biến Thể (The Hybrid Synthesis Recipe)

Khi không có biến thể đơn lẻ nào hoàn hảo toàn diện, khâu Compose kích hoạt quy trình **Lai Ghép Hợp Nhất (Hybrid Synthesis)**:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ BƯỚC 1: BÓC TÁCH QUỸ ĐẠO TƯƠNG PHẢN (DIFFERENTIAL TRACE ATTRIBUTION)                   │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ Đối chiếu nhật ký thực thi giữa các nhánh:                                            │
│ • Nhánh A (Semantic): Thành công ở Bước 1 nhờ câu lệnh cấm rõ ràng, nhưng vấp ở Bước 2. │
│ • Nhánh B (Procedural): Bắt lỗi Bước 2 hoàn hảo nhờ script, nhưng tốn nhiều turn thử. │
│ ===> Trích xuất: Lấy "Câu lệnh cấm" của A + Lấy "Script kiểm tra" của B.               │
└────────────────────────────────────────┬───────────────────────────────────────────────┘
                                         │
                                         ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ BƯỚC 2: HỢP NHẤT TRỰC GIAO KHÔNG XUNG ĐỘT (ORTHOGONAL MERGING)                         │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ Vì các trục nằm trên các tầng tệp tin độc lập, chúng KHÔNG BAO GIỜ bị conflict:       │
│ • agy/rules/          <── Nạp phần Semantic Constraint của A                          │
│ • agy/skills/*/scripts<── Nạp công cụ Python của B                                    │
│ Phép hợp nhất: H* = Rule(A) ⊕ Tool(B)                                                  │
└────────────────────────────────────────┬───────────────────────────────────────────────┘
                                         │
                                         ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ BƯỚC 3: KIỂM CHỨNG NGHIỆM THU BIẾN THỂ LAI (HYBRID VERIFICATION PROBE)                 │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ Chạy kiểm chuẩn biến thể lai H* qua skill_evaluator.py:                                │
│ • Điều kiện thăng cấp lai: S(H*) > max(S_A, S_B)                                      │
│ Nếu giải pháp lai đạt điểm cao hơn bất kỳ biến thể đơn lẻ nào, H* chính thức được nạp!│
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 7. Bảng Đánh Đổi & Biện Pháp Kiểm Soát (Trade-offs Matrix)

| Rủi Ro / Đánh Đổi | Mức Độ | Nguy Cơ Tiềm Ẩn | Biện Pháp Kiểm Soát Của Chúng Ta |
| :--- | :---: | :--- | :--- |
| **Token Inflation** | Cao | Chạy 3 biến thể tốn gấp $2.5\times - 3\times$ token, dễ chạm quota API. | **Adaptive Gating:** Chỉ kích hoạt khi gặp bế tắc lặp lại ($\ge 2$ lần thất bại) hoặc khi tạo Core Skill ở Stage 08. 95% tác vụ hàng ngày chạy luồng đơn bình thường. |
| **Latency Delay** | Trung bình | Chờ 3 sandbox chạy kiểm thử tốn 1 - 3 phút. | **Async Backgrounding:** Chạy toàn bộ probing ngầm bằng `invoke_subagent` hoặc `run_workflow` bất đồng bộ; không khóa luồng chat của người dùng. |
| **Arbitration Hallucination** | Nghiêm trọng | Nếu để LLM tự quyết định ở khâu Compose, mô hình có thể khen ngợi giải pháp sai. | **Deterministic Python Arbiter:** Phán quyết cuối cùng bắt buộc dựa trên Exit Code của Python, bảng điểm 5 trục và 5 Golden Benchmarks. |
| **Cognitive Bloat** | Trung bình | Tự động sinh quá nhiều rules/tools vụn vặt làm phình context. | **Hard Line Bounds & Pareto Gate:** Trần 500 dòng và yêu cầu bắt buộc $\Delta S \ge +1.5$ điểm mới được phép thăng cấp. |

---

## 8. Kịch Bản Minh Họa Thực Tế (End-to-End Walkthrough)

**Bài toán:** Agent xử lý dữ liệu tiền tệ nhưng tự ý dùng `number` float và làm tròn ngầm thay vì dùng `Decimal` theo [30-data-storage-consistency.md](../agy/rules/30-data-storage-consistency.md).

1. **Trigger:** Agent fix bug thất bại 2 lần liên tiếp $\rightarrow$ Kích hoạt chu trình Propose-Probe-Compose ($K=3$).
2. **Propose ($K=3$):**
   * *Biến thể A (Semantic):* Bổ sung Negative Constraint in hoa vào `rules/30-data-storage-consistency.md`.
   * *Biến thể B (Procedural):* Viết `scripts/verify_monetary_types.py` bắt lỗi float trong mã nguồn.
   * *Biến thể C (Structural):* Tách bước thẩm định sang một Subagent QA tài chính độc lập.
3. **Probe:** Cả 3 biến thể chạy song song trong 3 branched workspaces riêng biệt.
4. **Compose:**
   * Nhánh A: Sửa được lỗi viết code nhưng đôi khi quên hàm làm tròn ($S = 85.0$).
   * Nhánh B: Bắt lỗi cú pháp $100\%$ nhưng Agent mất 3 lần mới gọi đúng tool ($S = 88.0$).
   * Nhánh C: Kiểm tra rất kỹ nhưng tốn quá nhiều token ($S = 82.0$ do bị trừ điểm Cost).
   * **Quyết định lai:** Compose ghép Rule của A + Script của B $\rightarrow$ Tạo biến thể $H^*$ đạt điểm **$S(H^*) = 98.5/100$**.
5. **Promote:** $H^*$ được thăng cấp, lưu snapshot vào `evals.json`, cập nhật `AGENTS.md` và ghi nhận lịch sử vào `records.jsonl`.
