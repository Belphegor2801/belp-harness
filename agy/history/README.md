# Self-Learning Evolution History & Token Consumption Log

> **Directory Purpose**: Records the complete history of self-learning events, user corrections, skill promotions, and scaffolding updates of the AI Agent in the **Native Antigravity Harness**, complete with deterministic token measurement and attribution.

---

## 1. Directory Structure

| File | Format | Purpose |
| :--- | :--- | :--- |
| **[`records.jsonl`](./records.jsonl)** | JSON Lines | Machine-readable append-only log recording all evolution milestones (Memory, Prompt, Tool, Scaffolding) with token metrics. |
| **[`user_corrections.jsonl`](./user_corrections.jsonl)** | JSON Lines | Stores detailed records of user corrections, feeding directly into Episodic Memory. |
| **[`README.md`](./README.md)** | Markdown | Human-readable chronological changelog for inspection and auditability. |

---

## 2. Evolution Record Schema

Every self-learning event persisted in `records.jsonl` adheres to this standard schema:

```json
{
  "id": "EVO-YYYYMMDD-XXX",
  "timestamp": "ISO-8601 UTC",
  "type": "MEMORY_EVOLUTION | PROMPT_EVOLUTION | TOOL_EVOLUTION | SCAFFOLDING_UPDATE",
  "title": "Concise milestone title",
  "trigger": "User prompt or cause triggering the evolution event",
  "misunderstood_action": "Flawed behavior or bottleneck prior to improvement",
  "correct_action": "Correct behavior or solution applied",
  "prevention_rule": "Durable prevention rule established",
  "files_changed": ["List of affected files"],
  "token_metrics": {
    "learning_tokens": 3450,
    "total_session_tokens": 125000,
    "percentage_of_task": "2.76%"
  },
  "verification_status": "PASSED | FAILED | ROLLED_BACK"
}
```

---

## 3. Chronological Evolution Changelog

| Event ID | Timestamp (UTC) | Type | Milestone Title | Trigger Cause | Prevention Rule Established | Tokens (% Task) | Status |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: | :---: |
| **EVO-20261114-001** | 2026-11-14 04:20 | `SCAFFOLDING_UPDATE` | Migration to Native Antigravity Harness | Người dùng yêu cầu xóa harness bọc ngoài, tận dụng trực tiếp harness native của Antigravity | FORBIDDEN to create redundant wrappers; leverage Native Antigravity Scaffolding. | `~3.5k (3.1%)` | ✅ PASSED |
| **EVO-20261114-002** | 2026-11-14 04:46 | `MEMORY_EVOLUTION` | Procedural Memory Pruning (Removed 2,569 public skills) | Người dùng yêu cầu xóa sạch skill public từ repo ngoài, chỉ giữ skill thực dùng | FORBIDDEN to import uncontrolled public skills; maintain only validated skills. | `~4.2k (3.5%)` | ✅ PASSED |
| **EVO-20261114-003** | 2026-11-14 07:21 | `SCAFFOLDING_UPDATE` | 8-Stage Lifecycle & Skills Matrix Standardization | Người dùng yêu cầu có 1 file hướng dẫn các công đoạn và ma trận skills đi kèm | All tasks must follow sequential stages and activate designated attached skills. | `~5.1k (2.8%)` | ✅ PASSED |
| **EVO-20261114-004** | 2026-11-14 07:31 | `TOOL_EVOLUTION` | Triad & Python Evaluators Integration (Anti-Reward Hacking) | Người dùng yêu cầu bổ sung Generator, Reflector, Curator, 3 tầng memory, 4 trục cải tiến và bộ công cụ Python chống reward hacking | High-precision verification gates MUST use deterministic Python scripts. | `~12.4k (8.2%)` | ✅ PASSED |
| **EVO-20261114-005** | 2026-11-14 07:42 | `SCAFFOLDING_UPDATE` | Threshold Configuration Decoupled to `agy/eval/config.json` | Người dùng yêu cầu tạo file config để khi sửa ngưỡng thì không cần sửa code | All evaluation thresholds and parameters must be configured centrally in `config.json`. | `~2.9k (1.9%)` | ✅ PASSED |
| **EVO-20261114-006** | 2026-11-14 07:54 | `SCAFFOLDING_UPDATE` | Created `agy/history/` directory for evolution tracking | Người dùng yêu cầu tạo thư mục riêng lưu lịch sử cập nhật tự học | Every self-learning evolution milestone must be structured and logged in `agy/history/`. | `~3.1k (2.0%)` | ✅ PASSED |
| **EVO-20261114-007** | 2026-11-14 07:58 | `SCAFFOLDING_UPDATE` | Deleted obsolete `docs/REQUIREMENTS.md` from harness-cli | Người dùng yêu cầu xóa file Requirements.md vì thuộc về harness-cli cũ | Clean up all legacy documentation artifacts from obsolete harness-cli. | `~1.8k (1.2%)` | ✅ PASSED |
| **EVO-20261114-008** | 2026-11-14 08:09 | `SCAFFOLDING_UPDATE` | Translate rules, skills, and workflows to English | User: Chuyển toàn bộ bộ rules, skills, workflow này qua Tiếng Anh | Rules, skills, and workflows in English; user communication in Vietnamese. | `~6.5k (2.5%)` | ✅ PASSED |
| **EVO-20261114-009** | 2026-11-14 08:24 | `TOOL_EVOLUTION` | Integrate Default Skill Evaluator into Self-Learning Harness | User: Tích hợp thêm skill eval mặc định vào bộ eval kiểm định tự học | Every candidate skill must pass deterministic skill_evaluator checks before promotion. | `~14.2k (5.1%)` | ✅ PASSED |
| **EVO-20261114-010** | 2026-11-14 08:31 | `TOOL_EVOLUTION` | Integrate Token Usage Measurement Engine | User: Thêm phần đo lường token cho tôi | All self-learning evolution milestones must record token consumption and task percentage | `355,709 (0.13%)` | ✅ PASSED |
| **EVO-20261114-011** | 2026-11-14 09:00 | `SCAFFOLDING_UPDATE` | Formalize Directory & Repository Structure Rule | User: Phần cấu trúc thư mục viết thành 1 rule | All projects must follow standard directory topology and zero root-directory clutter | `58,260 (0.02%)` | ✅ PASSED |
| **EVO-20261114-012** | 2026-11-14 09:23 | `TOOL_EVOLUTION` | Integrate 5-Pillar Weighted Skill Scorecard & Upgrade Progression Gate | User: Áp vào phần eval đi, đồng thời viết thêm 1 tài liệu cho phần này | All skills must pass 5-pillar weighted gates (S>=80.0 for new; S_new>=S_old+1.5 with no M2 regression for upgrades) | `212,113 (0.07%)` | ✅ PASSED |
| **EVO-20261114-013** | 2026-11-14 10:11 | `TOOL_EVOLUTION` | Document Contrastive Propose-Probe-Compose Engine and Hybrid Synthesis | User: Cập nhật vào tài liệu | Compose must use 3-tier elimination funnel and verify hybrid candidates with S(H*) > max(S_candidates) | `304,145 (0.10%)` | ✅ PASSED |
| **EVO-20261114-014** | 2026-11-14 10:20 | `TOOL_EVOLUTION` | Implement Contrastive Composer with K=3 Variants and Hybrid Synthesis | User: Áp vào model, dùng 3 biến thể | All multi-variant proposals must enforce K=3 pairwise distinct axes and synthesize H* if synthesis gain >= 1.0 | `347,219 (0.12%)` | ✅ PASSED |
| **EVO-20261114-015** | 2026-11-14 10:32 | `SCAFFOLDING_UPDATE` | Integrate Harness2 Open-World Benchmarks Suite (WorkBuddy, JobBench, LAB) | User: Triển khai benchmark | Open-world benchmark suites must run deterministically and verify Harness2 mode achieves >= 80% pass rate | `405,263 (0.13%)` | ✅ PASSED |
| **EVO-20261114-016** | 2026-11-14 10:39 | `PROMPT_EVOLUTION` | Codify 5-Pillar Scorecard and 3-Variant Engine into Global Rules | User: Đưa các phần đã triển khai này vào rule global của antigravity đi | Global Antigravity rules now enforce 5-pillar scorecard, K=3 orthogonal variants, and 7/7 Golden Regression Benchmarks | `467,278 (0.15%)` | ✅ PASSED |
| **EVO-20261114-017** | 2026-11-14 13:15 | `SCAFFOLDING_UPDATE` | Redraw Master Architecture Diagram with Multi-Variant Branching Engine | User: Vẽ lại architect, thiếu phần nhánh đa biến thể rồi | Master architecture diagram must accurately represent K=3 contrastive multi-variant engine and 7/7 Golden Benchmarks | `506,641 (0.16%)` | ✅ PASSED |
| **EVO-20261114-018** | 2026-11-14 13:23 | `SCAFFOLDING_UPDATE` | Articulate Context Triad and Left-Align Full-Width Diagram Nodes | User: Architect chưa viết rõ Generate, Reflector & Curator. Các ô trong architect viết lại cho rõ, phần liệt kê để căn trái. Những dòng bị xuống dòng thì tăng width lên, de 1 dong thoi | Architecture documentation must explicitly articulate Context Triad responsibilities and diagrams must format lists left-aligned with ample width for single-line display | `160,619 (0.05%)` | ✅ PASSED |
| **EVO-20261114-019** | 2026-11-14 13:28 | `SCAFFOLDING_UPDATE` | Reorder Subsystems Table and Transform Diagrams to Vertical Flow | User: Bản Đồ Tài Liệu Kiến Trúc Chuyên Sâu (Architecture Subsystems) Sửa lại thứ tự ... Phần kiến trúc vẽ lại theo hàng dọc, để view được màn to hơn, width đang to quá nên chữ bị nhỏ khó nhìn | Architecture diagrams must prioritize vertical flow to prevent browser downscaling, and subsystem tables must reflect cognitive lifecycle order | `213,057 (0.07%)` | ✅ PASSED |
| **EVO-20261114-020** | 2026-11-14 13:34 | `SCAFFOLDING_UPDATE` | Restore Branching Diagram with Left-Alignment and Line Limits | User: Back lại phần vẽ Sơ Đồ Kiến Trúc Tổng Thể như trước khi để 1 dòng, Xử lý căn trái, vẫn cho phép xuống dòng để giảm width đi, nhưng mà tối đa 2 dòng với danh sách nhiều, tối đa 3 dòng với 1 câu | Diagrams must balance branching clarity with compact width by enforcing left-alignment and strict line count caps per item | `329,265 (0.10%)` | ✅ PASSED |
| **EVO-20261114-021** | 2026-11-14 13:42 | `SCAFFOLDING_UPDATE` | Comprehensive Diagram Optimization and Stage 08 Subgraph Enclosure | User: Tam giác điều phối ngữ cảnh: 3 memory để thẳng hàng ngang, phần khối context triad cũng tăng width lên. Các Phân Vùng Chức Năng các ô tăng width lên, liệt kê chỉ với nhiều giá trị thì mỗi giá trị chỉ 1 dòng thôi. Khi vẽ sơ đồ luôn preview lại width và font tương ứng để đánh giá xem có thể preview được không. Phần sơ đồ: TẦNG 3: VÒNG LẶP TIẾN HÓA (STAGE 08) là vòng bao quanh cả phần học chưa thấy vẽ. Luồng cũng chưa thực sự chuẩn thể hiện được phần tự học, tương tác giữa Bộ 3 điều phối và Động cơ tương phản. Khối Tầng 1 và 2 tăng width, liệt kê 1 dòng, Compose tăng width, liệt kê 1 dòng. Hệ thống 3 bộ nhớ cùng tăng width. Khi vẽ đánh giá khoảng trống xem những ô nào hiển thị width dài được thay vì height dài | Architecture diagrams must enclose major operational loops in dedicated subgraphs, balance horizontal canvas space, and keep list items on single lines | `383,177 (0.12%)` | ✅ PASSED |
| **EVO-20261114-022** | 2026-11-14 13:52 | `SCAFFOLDING_UPDATE` | Align Memory Hierarchy Horizontally and Shift Pipeline Left to Reduce Diagram Width | User: HỆ THỐNG 3 TẦNG BỘ NHỚ PHÂN CẤP (HIERARCHICAL MEMORY) để ngang. Các ô bên dưới bộ 3 điều phối ngữ cảng dịch sang trái để giảm width tổng thể được, khoản trống bên trái phía dưới còn nhiều | Diagram execution spines must flow sequentially without internal subgraph bypasses to prevent layout engine column distortion and empty canvas voids | `445,014 (0.14%)` | ✅ PASSED |
| **EVO-20261114-023** | 2026-11-14 14:00 | `SCAFFOLDING_UPDATE` | Lock 3 Memory Tiers Horizontally via Directed LR Chain in Master Diagram | User: HỆ THỐNG 3 TẦNG BỘ NHỚ PHÂN CẤP (HIERARCHICAL MEMORY trong sơ đồ tổng thể chưa để hàng ngang | Subgraphs requiring strict horizontal alignment in flowchart TD must use directed LR internal chains and decoupled external feedback targets | `500,869 (0.15%)` | ✅ PASSED |
| **EVO-20261114-024** | 2026-11-14 14:07 | `USER_CORRECTION` | Khôi Phục Cấu Trúc Chuẩn 2de817e và Xếp Ngang 3 Loại Bộ Nhớ | User: Sửa sai rồi, back lại đi. Sửa phần nằm ngang tức là 3 loại memory để 1 hàng ngang, không sửa các khối khác | Khi nhận yêu cầu định dạng lại một khối cụ thể, tuyệt đối không chỉnh sửa cấu trúc hay luồng liên kết của các khối khác | `163,536 (0.05%)` | ✅ PASSED |
| **EVO-20261114-025** | 2026-11-14 14:26 | `SCAFFOLDING_UPDATE` | Thu Gọn Chiều Rộng Sơ Đồ Tổng Thể và Khóa Chặt 3 Tầng Bộ Nhớ Hàng Ngang | User: Sơ Đồ Kiến Trúc Tổng Thể (Master Architecture Diagram) trong architecture width lại to quá rồi. Phần Bộ nhớ 3 tầng để ngang là Phần trong Sơ đồ kiến trúc tổng thể | Sơ đồ kiến trúc tổng thể phải duy trì trục luồng tuần tự từ trên xuống dưới, không vẽ liên kết ngược xuyên tầng phá vỡ rank Dagre, và cho phép ngắt dòng tự nhiên để giữ chiều rộng canvas hợp lý | `369,748 (0.11%)` | ✅ PASSED |
| **EVO-20261114-026** | 2026-11-14 14:29 | `USER_CORRECTION` | Sửa Lỗi Dấu Đóng Code Block Mermaid Bị Dính Liền | User: lỗi preview r | Mọi code fence markdown (```) phải luôn nằm trên một dòng riêng biệt, tuyệt đối không để dính liền vào nội dung của dòng trước đó | `395,644 (0.11%)` | ✅ PASSED |
| **EVO-20261114-027** | 2026-11-14 14:36 | `SCAFFOLDING_UPDATE` | Tinh Gọn Số Dòng Trong Các Ô Text Sơ Đồ Kiến Trúc (Tối Đa 1-2 Dòng) | User: Giảm width là tốt nhưng lại bị các ô text nhiều dòng r | Nội dung trong các ô node của sơ đồ kiến trúc phải ưu tiên định dạng phẳng và tinh gọn (tối đa 1-2 dòng mỗi ô), gộp các thuộc tính ngắn bằng ký tự phân cách • thay vì ngắt quá nhiều dòng dọc | `471,036 (0.13%)` | ✅ PASSED |
| **EVO-20261114-028** | 2026-11-14 14:48 | `USER_CORRECTION` | Đưa Hệ Thống 3 Tầng Bộ Nhớ Về Cuối Sơ Đồ Tổng Thể & Khóa Ngang 1-2 Dòng | User: Hệ thống 3 tầng phân cấp ngang rồi nhưng sao lại đưa lên đầu, trước đó nó nằm cuối cùng. Lại lỗi preview r | Khối bộ nhớ 3 tầng trong sơ đồ tổng thể bắt buộc tọa lạc ở đáy sơ đồ, cấu hình direction LR liên kết tuần tự để cố định cùng tọa độ Y ngang hàng, code fence kết thúc phải nằm trên dòng riêng biệt | `193,062 (0.05%)` | ✅ PASSED |
| **EVO-20261114-029** | 2026-11-14 15:04 | `SCAFFOLDING_UPDATE` | Tối Ưu Bề Rộng Các Khối Chức Năng & Triệt Tiêu Khoảng Trắng Thừa | User: các khối Context trong bộ 3 điều phối ngữ cảnh tăng width được, TẦNG 2 SDLC tăng width được, Tầng 1 cũng thế. Compose tăng width được, BỘ CHỐT CHẶN cũng tăng width được. Các ô dưới benchmark cũng tăng width được. HỆ THỐNG 3 TẦNG BỘ NHỚ cũng tăng width được, Bàn Giao Kết Quả cũng tăng width được. Quá nhiều khoảng trắng có thể tăng width. Mục tiêu cuối là giảm width của toàn thể sơ đồ, nhưng các ô nếu có nhiều khoảng trống thì vẫn view sao cho đẹp, đừng xuống dòng quá nhiều | Khi tối ưu sơ đồ kiến trúc, cần tận dụng khoảng trắng nội tại của các container để mở rộng width các ô text lên mức 300px-440px, giúp nội dung hiển thị thanh thoát trên 1-2 dòng và giữ tổng bề rộng canvas quanh ngưỡng 1700px-1800px | `403,353 (0.11%)` | ✅ PASSED |
| **EVO-20261114-030** | 2026-11-14 15:26 | `TOOL_EVOLUTION` | Triển khai chốt chặn toàn vẹn dữ liệu mặc định (Baseline Integrity Guard) và mở rộng 8/8 Golden Regression Benchmarks | T chưa thấy phần triển khai an toàn, tức là các dữ liệu mặc định không được phép sửa. Triển khai đi. | Dữ liệu mặc định, đề thi ground truth và các bộ máy chấm thi evaluator là bất biến; mọi sửa đổi trái phép phải bị phát hiện tức thì qua mã băm SHA-256 và kích hoạt Rollback qua chốt chặn Zero-Regression Gate 8/8. | `191,709 (0.05%)` | ✅ PASSED |
| **EVO-20261114-031** | 2026-11-14 15:39 | `TOOL_EVOLUTION` | Mở rộng 22 open-world benchmarks, siết chặt tiêu chuẩn thăng cấp rule (rule_evaluator) và hoàn thiện Context Reflector & Domain RAG | benchmark để kiểm thử đang quá ít, nâng các mẫu kiểm thử lên, rule thêm mới đang hơi lỏng. Kiểm lại architect xem còn phần nào chưa được triển khai | Mọi quy tắc thêm mới bắt buộc phải qua rule_evaluator.py với điểm sàn >= 85.0, triệt tiêu 100% từ ngữ mơ hồ và bắt buộc có cơ chế kiểm chứng đính kèm; bộ benchmark mở rộng 22 tasks khóa chặt năng lực tổng quát. | `432,542 (0.10%)` | ✅ PASSED |
| **EVO-20261114-032** | 2026-11-14 15:58 | `SCAFFOLDING_UPDATE` | Thiết lập chốt chặn 5X siêu nghiêm ngặt, bộ kiểm thử đối kháng và bảo vệ Merkle Root | nâng độ chặt lên nữa đi, x5 lần hiện tại | Bắt buộc vượt qua 10/10 Golden Regression Benchmarks, rule đạt >= 95.0 với 0 từ ngữ mơ hồ và Merkle root agy/ bảo toàn toàn vẹn trước khi thăng cấp | `346,247 (0.08%)` | ✅ PASSED |
| **EVO-20261114-033** | 2026-11-14 16:07 | `USER_CORRECTION` | Mandatory Rule Crystallization & 7-Stage Pipeline Trace Invariant | ghi lịch sử nhiều nhưng mới chỉ cập nhật vào records, t chưa thấy ghi thêm rule gì cả. T muốn ghi thêm từng bước trong luồng tự học vào lịch sử | Mandatory Rule Crystallization & 7-Stage Pipeline Trace Invariant: BẮT BUỘC kết tinh mọi quy tắc phòng ngừa vào tệp quy tắc thực tế trên ổ đĩa (agy/rules/ cho technical; docs/domain/rules/ cho business).; TUYỆT ĐỐI CẤM chỉ lưu vết text trong records.jsonl mà bỏ qua việc ghi rule thật (Anti-Ghost Rules). | `495,608 (0.11%)` | ✅ PASSED |
| **EVO-20261114-034** | 2026-11-14 16:43 | `USER_CORRECTION` | Mandatory English Language Invariant for System Rules and Scaffolding | User: các rules luôn viết bằng tiếng Anh, kiểm tra xem rule ở đây đã đồng bộ với rule trong .gemini chưa | All repository rules, skills, workflows, and AGENTS.md bundles MUST be written strictly in English (Zero Vietnamese permitted in rule definitions), and automatically synchronized to ~/.gemini/. | `472,877 (0.10%)` | ✅ PASSED |
| **EVO-20261115-002** | 2026-11-15 03:13 | `MEMORY_EVOLUTION` | Exact Currency Decimal & Float Drift Prevention Invariant | Phát hiện lỗi Task WB-001 (office_finance): LLM trôi số thực float 0.30000000000000004 thay vì dùng Decimal. | Exact Currency Decimal & Float Drift Prevention Invariant: TUYỆT ĐỐI CẤM sử dụng kiểu số thực IEEE 754 (float/double) để tính toán tiền tệ hoặc tổng chi phí.; BẮT BUỘC sử dụng Decimal hoặc cấu trúc số học chính xác cố định (fixed-point) với làm tròn 2 chữ số thập phân chuẩn. | `151,058 (0.02%)` | ✅ PASSED |
| **EVO-20261130-001** | 2026-11-30 03:33 | `USER_CORRECTION` | Consolidate Slowtest Artifacts and Research Subdirectories | đồng bộ về thư mục slowtest trong harness chứ không phải Z:Learning / Kiểm lại ai-learning... để vào thư mục tương ứng | Strict Subsystem Colocation Invariant: Benchmark runners and datasets MUST reside exclusively under agy/slowtest/; research/proof artifacts MUST reside under dedicated poc/research_artifacts/; workspace root directories MUST remain completely pristine. | `459,368 (0.05%)` | ✅ PASSED |
| **EVO-20261130-002** | 2026-11-30 03:47 | `USER_CORRECTION` | Step 3 UI spacing, video duration probe, and module architecture docs | Bước 3: Cấu hình theo bài viết (2): bị liền với tab dưới, tab logo cũng vậy. Bỏ phần title Nền video động đi. Xóa hết các file docs thừa, t cần kiến trúc và thuật toán xử lý của từng module. agentic-workflơ và prototype kiểm lại. đọc lại rule harness mới nhất | Step 3 cards must enforce mb-6/mt-6 margins. Attached video media must be probed for real duration in composer and frontend. Obsolete prototype docs must be pruned and architecture documented per module | `126,928 (0.04%)` | ✅ PASSED |
| **EVO-20261130-003** | 2026-11-30 04:22 | `USER_CORRECTION` | Meme directly integrated into video instead of splitting/concatenating clips | Vẫn lỗi khi áp meme vào, kiểm tra lại đi, bị dừng khi view web, tải về thì mất tiếng, sao k áp meme vào video thẳng luôn mà còn cơ chế gì nữa | Meme must be rendered directly into the scene or single continuous stream, never split into separate clips concatenated via demuxer | `368,406 (0.09%)` | ✅ PASSED |
| **EVO-20261130-004** | 2026-11-30 04:57 | `USER_CORRECTION` | Fix fabricated comment bug in video engine and scraper | Vẫn dính lỗi bịa comment |  | `388,377 (0.09%)` | ✅ PASSED |
| **EVO-20261130-005** | 2026-11-30 09:21 | `USER_CORRECTION` | Fix Mobile Toast Centering Layout | Toast message o mobile bi lech han sang 1 ben roi | Mobile floating toasts/widgets must use inset-x-4 (or left-4 right-4) mx-auto instead of left-1/2 -translate-x-1/2 to prevent CSS transform conflicts and viewport overflow | `82,478 (0.02%)` | ✅ PASSED |
| **EVO-20261130-006** | 2026-11-30 09:32 | `USER_CORRECTION` | Fix Mobile Auth Header Gap and Eliminate Unwanted Scroll | Man dang nhap dang ky o mobile van co scroll, giam gap den header di, mac dinh cach 20px luon | Mobile auth forms must dock with a fixed 20px gap below the header and avoid my-auto / justify-center to eliminate artificial viewport scrolling on mobile | `163,204 (0.03%)` | ✅ PASSED |

---

## 4. Automated History & Token Recorder (`agy/eval/record_learning.py`)

The system provides an automated recorder that interacts with `token_tracker.py` to automatically compute and attribute token consumption to every self-learning milestone:

```bash
# Record an evolution milestone with automatic token attribution
python "agy/eval/record_learning.py" \
  --type TOOL_EVOLUTION \
  --title "Integrate Token Usage Measurement Engine" \
  --trigger "User: Thêm phần đo lường token cho tôi" \
  --misunderstood "No deterministic token attribution for self-learning phases" \
  --correct "Implemented token_tracker.py calculating exact tokens and percentage of task" \
  --rule "All self-learning evolution milestones must record token consumption and task percentage" \
  --files "agy/eval/token_tracker.py,agy/eval/record_learning.py,agy/history/"
```

### Standalone Token Measurement Utility (`agy/eval/token_tracker.py`)
To inspect live token metrics at any point:
```bash
python "agy/eval/token_tracker.py"
# For JSON output:
python "agy/eval/token_tracker.py" --json
```
