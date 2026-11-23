# Các Tín Hiệu Kích Hoạt Luồng Tự Học & Phân Tầng Vận Hành
## Evolution Gating Triggers & Execution Tiers

---

## 1. Triết Lý Phân Tầng Vận Hành (Execution Tiers)

Để bảo đảm **tối ưu hóa token và loại bỏ độ trễ không cần thiết**, hệ thống tuyệt đối không kích hoạt vòng lặp tự học trên mọi câu chat. Mọi tương tác của người dùng được phân loại thành **3 tầng vận hành**:

```mermaid
flowchart TD
    MsgIn["Tin nhắn / Yêu cầu của bạn"] --> TierRouter{"Bộ Phân Loại Ý Định<br/>(Execution Tier Router)"}

    %% TẦNG 1
    TierRouter -- "Hỏi đáp nhanh, tra cứu, chạy 1 lệnh (80%)" --> Tier1["⚡ TẦNG 1: FAST PATH<br/>• Trả lời trực tiếp bằng text hoặc gọi 1 tool<br/>• KHÔNG chạy workflow, KHÔNG tự học"]
    Tier1 --> FastOut["Phản hồi tức thì (< 3 giây)"]

    %% TẦNG 2
    TierRouter -- "Phát triển tính năng mới / Sửa bug (15%)" --> Tier2["🛠️ TẦNG 2: STANDARD SDLC WORKFLOW<br/>• Stage 01: Khám phá & GSCA<br/>• Stage 02: Architecture & Docs First<br/>• Stage 03 - 05: UI, DB & TDD Red-Green-Refactor<br/>• Stage 06: Quality Gate & Verification<br/>• Stage 07: Deployment & Git Release"]
    
    %% TẦNG 3
    TierRouter -- "Xuất hiện 1 trong 4 tín hiệu tự học (5%)" --> Tier3["🧠 TẦNG 3: SELF-IMPROVING EVOLUTION LOOP<br/>• Kích hoạt Công đoạn 08<br/>• Triệu hồi Triad: Generator, Reflector, Curator<br/>• Tiến hóa Scaffolding có kiểm định Zero-Regression"]
```

---

### Bảng So Sánh 3 Tầng Vận Hành

| Tầng vận hành | Tỷ lệ tương tác | Tình huống áp dụng | Hành vi của Agent | Tác động đến Scaffolding |
| :--- | :---: | :--- | :--- | :---: |
| **Tier 1: Fast Path** | **~80%** | Hỏi đáp nhanh, tra cứu hàm, đọc tài liệu, chạy lệnh shell đơn lẻ (`git status`, `ls`). | Trả lời trực tiếp bằng câu text ngắn gọn hoặc gọi 1 tool tra cứu. Không chạy workflow. | Không thay đổi |
| **Tier 2: Standard SDLC** | **~15%** | Yêu cầu phát triển tính năng mới, sửa lỗi nghiệp vụ, tối ưu hóa code. | Chạy tuần tự qua Công đoạn 01 đến 07: Bóc tách GSCA $\rightarrow$ Cập nhật Docs $\rightarrow$ TDD Red/Green $\rightarrow$ Verification Gate. | Không thay đổi (chỉ dùng skill có sẵn) |
| **Tier 3: Self-Improving Loop** | **~5%** | Xuất hiện 1 trong 4 tín hiệu kích hoạt tự học bên dưới. | Đánh thức **Công đoạn 08: Self-Improving Evolution**, triệu hồi Triad (Generator, Reflector, Curator) để tiến hóa Scaffolding. | Mở rộng Rule, Skill hoặc Benchmarks |

---

## 2. Chi Tiết 4 Tín Hiệu Kích Hoạt Định Lượng (The 4 Gating Triggers)

Vòng lặp tự học chỉ được đánh thức khi thỏa mãn **ít nhất 1 trong 4 chốt chặn định lượng**:

```mermaid
flowchart TD
    In["Tác Vụ Đang Thực Thi"] --> Check1{"Test / Build fail liên tiếp >= 3 lần?"}
    Check1 -- "Đúng (>= 3 lần)" --> Sig1["🚨 TÍN HIỆU 1: BẾ TẮC CỤC BỘ<br/>• Kích hoạt Capability Gap Assessment<br/>• Chuyển sang Tool Evolution (Stage 08)"]
    
    Check1 -- "Không" --> Check2{"Người dùng đính chính / phạt lỗi?"}
    Check2 -- "Đúng (User Correction)" --> Sig2["⚠️ TÍN HIỆU 2: USER CORRECTION<br/>• Ghi nhận vào user_corrections.jsonl<br/>• Kích hoạt Memory & Prompt Evolution"]
    
    Check2 -- "Không" --> Check3{"Có lệnh tự học tường minh / /learn?"}
    Check3 -- "Đúng" --> Sig3["🎯 TÍN HIỆU 3: CHỈ THỊ TƯỜNG MINH<br/>• Người dùng yêu cầu tạo skill mới<br/>• Đi thẳng vào Stage 08 Synthesis"]
    
    Check3 -- "Không" --> Check4{"Hoàn thành task lớn: Có quy trình mới tái sử dụng?"}
    Check4 -- "Đúng (Post-Session Retrospective)" --> Sig4["🔍 TÍN HIỆU 4: GAP PHÁT HIỆN SAU PHIÊN<br/>• Đề xuất đóng gói Procedural Skill mới"]
    
    Check4 -- "Không" --> RegularDone["Hoàn Tất Nhiệm Vụ Bình Thường"]

    Sig1 --> RunStage08["KÍCH HOẠT CÔNG ĐOẠN 08"]
    Sig2 --> RunStage08
    Sig3 --> RunStage08
    Sig4 --> RunStage08
```

---

### 🚨 Tín hiệu 1: Bẫy bế tắc cục bộ (Local Minimum Trap Gate)
- **Đo lường định lượng:** Được Reflector giám sát trong [Công đoạn 05 (TDD)](file:///Z:/Z,%20general/harness/agy/workflows/05-implementation-tdd.md).
- **Ngưỡng kích hoạt:** Cấu hình tại `config.json` $\rightarrow$ `reflector.max_consecutive_errors_threshold: 3`.
- **Logic hoạt động:**
  - Khi một bài unit test hoặc lệnh build thất bại 3 lần liên tiếp với cùng một bản chất lỗi:
  - Agent **BỊ CẤM SỬA TIẾP** (ngăn chặn hành vi hallucinate và đốt token vô ích).
  - Tự động nhận diện đây là một **Lỗ hổng năng lực (Capability Gap)**: Hệ thống đang thiếu một công cụ hỗ trợ hoặc parser chuyên biệt.
  - Chuyển hướng sang Stage 08 để tổng hợp Tool mới trong Sandbox.

### ⚠️ Tín hiệu 2: Đính chính từ người dùng (User Correction Trigger)
- **Dấu hiệu nhận biết:** Người dùng đưa ra câu nhắc chỉnh đốn hành vi hoặc thiết lập luật mới.
  - Ví dụ: *"Nút bấm bắt buộc chỉ ghi chữ Thêm"*, *"Cấm dùng inline style"*, *"Format tiền tệ luôn qua hàm formatCurrency"*.
- **Logic hoạt động:**
  - Nhận diện phân loại `USER_CORRECTION`.
  - Tự động gọi `python agy/eval/record_learning.py` ghi nhận bài học và luật phòng ngừa.
  - Cập nhật Semantic Rule tương ứng trong `agy/rules/` và chạy `node bundle.js` để có hiệu lực ngay lập tức.

### 🎯 Tín hiệu 3: Chỉ thị tự học tường minh (Explicit User Trigger)
- **Dấu hiệu nhận biết:** Người dùng trực tiếp yêu cầu học hoặc tạo kỹ năng mới:
  - Ví dụ: *"Tự tạo một skill mới để kiểm định chất lượng prompt"*, *"Học quy trình deploy này thành 1 skill tái sử dụng"*, hoặc sử dụng slash commands `/learn`, `/boost`.
- **Logic hoạt động:** Đi thẳng vào Công đoạn 08, bỏ qua quy trình code thông thường.

### 🔍 Tín hiệu 4: Tự vấn sau phiên lớn (Post-Session Retrospective)
- **Dấu hiệu nhận biết:** Sau khi hoàn thành một nhiệm vụ kiến trúc lớn (sau Stage 07), Reflector tự động thực hiện tự vấn:
  1. *Quy trình vừa rồi có phải là một pattern phức tạp lặp lại chưa có skill hỗ trợ không?*
  2. *Quy trình này có mang lại giá trị tái sử dụng lâu dài cho các dự án sau hay không?*
- **Logic hoạt động:** Nếu cả hai câu trả lời là CÓ, Reflector đề xuất bạn đóng gói thành Procedural Skill mới.

---

## 3. Đo Lường & Định Lượng Token Tiêu Thụ Tự Động (`token_tracker.py`)

Hệ thống tích hợp công cụ đo lường token tự động [`agy/eval/token_tracker.py`](file:///Z:/Z,%20general/harness/agy/eval/token_tracker.py):
- **Bóc tách từ tệp transcript native:** Truy xuất `input_tokens`, `cache_read_tokens`, `output_tokens` của từng step từ `.system_generated/logs/transcript.jsonl`.
- **Tỷ trọng thực tế:**
  - **Tự học nhẹ (Memory/Prompt Evolution):** Chiếm **~0.1% – 3%** tổng token (~1.500 – 4.000 tokens).
  - **Tự học nặng (Tool/Skill Evolution):** Chiếm **~5% – 12%** tổng token (~12.000 – 25.000 tokens).
- Toàn bộ metrics được tự động lưu vào `records.jsonl` và hiển thị trên bảng `agy/history/README.md`.
