# Phân Định Tín Hiệu & Ranh Giới Quy Tắc
## Signal Classification & Scoping Disambiguation (Technical vs Domain, Global vs Local)

---

## 1. Mục Tiêu & Vấn Đề Ô Nhiễm Bộ Nhớ (Memory Contamination)

Trong quá trình AI Agent vận hành và tự học, việc phân loại sai bản chất hoặc sai phạm vi của thông tin tiếp nhận sẽ dẫn đến **hai thảm họa kiến trúc**:
1. **Nhiễm bẩn toàn cục (Global Pollution):** Đem một quy tắc nghiệp vụ đặc thù của dự án này (ví dụ: *"VIP 2 giảm 20% phí giao dịch"*) ghi nhầm vào Global Rule (`~/.gemini/AGENTS.md`), làm sai lệch tư duy của Agent trên toàn bộ các dự án khác trên cùng máy.
2. **Lệch pha công nghệ (Stack Collision):** Đem một lựa chọn công nghệ cục bộ (ví dụ: *"Dự án này backend dùng FastAPI + SQLite"*) áp đặt lên một dự án khác đang dùng NestJS + PostgreSQL.

Để triệt tiêu hoàn toàn rủi ro này, hệ thống thiết lập bộ khung phân định khách quan dựa trên **2 bài kiểm tra bản chất**, **Ma trận phân loại 4 ô (2x2 Matrix)** và **Nguyên tắc an toàn ưu tiên cục bộ (Local-First Safety)**.

---

## 2. Hai Bài Kiểm Tra Bản Chất (The 2 Litmus Tests)

```mermaid
flowchart TD
    PromptIn["Thông tin / Đính chính của bạn"] --> Test1{"BÀI TEST 1: ĐỘC LẬP CÔNG NGHỆ?<br/>'Nếu viết lại dự án này bằng Rust / Go / Python thay vì JS,<br/>quy tắc này có còn giữ nguyên 100% không?'"}
    
    Test1 -- "CÒN GIỮ NGUYÊN<br/>(Công thức, điều kiện, logic nghiệp vụ)" --> Domain["🧠 BẢN CHẤT: NGHIỆP VỤ (Domain)"]
    Test1 -- "THAY ĐỔI THEO CÔNG NGHỆ<br/>(Syntax, thư viện, compiler, CSS, linter)" --> Tech["🛠️ BẢN CHẤT: KỸ THUẬT (Technical)"]

    Domain --> Test2{"BÀI TEST 2: PHẠM VI ÁP DỤNG?<br/>'Quy tắc này áp dụng cho MỌI dự án trong hệ thống,<br/>hay CHỈ ĐÚNG TRONG DỰ ÁN HIỆN TẠI?'"}
    Tech --> Test2

    Test2 -- "Chỉ đúng trong dự án hiện tại" --> Local["📂 PHẠM VI: LOCAL (Cục bộ dự án)"]
    Test2 -- "Áp dụng cho mọi dự án" --> Global["🌐 PHẠM VI: GLOBAL (Toàn cục hệ thống)"]
```

---

### 2.1. Bài Test 1: Độc lập công nghệ (Technology Independence Test)
- **Câu hỏi cốt lõi:** *"Nếu thay đổi toàn bộ ngôn ngữ và framework (ví dụ chuyển từ React/TypeScript sang Flutter, Rust hay Python), quy tắc này có giữ nguyên 100% không?"*
  - 👉 **Nếu VẪN ĐÚNG NGUYÊN VẸN:** Đó là **Nghiệp vụ (Business Domain)**.
    - *Ví dụ:* *"Khách hàng mở tài khoản phải đủ 18 tuổi"*, *"Phí rút tiền là 1.5% tối thiểu 10k"* $\rightarrow$ Dù viết bằng bất kỳ ngôn ngữ nào thì logic này vẫn phải giữ nguyên.
  - 👉 **Nếu THAY ĐỔI THEO CÔNG NGHỆ:** Đó là **Kỹ thuật (Engineering / Technical)**.
    - *Ví dụ:* *"Cấm dùng `@ts-ignore`"*, *"Bắt buộc dùng `belp-ui-kit`"*, *"Không viết inline styles"* $\rightarrow$ Đây là quy chuẩn ràng buộc riêng của hệ sinh thái TypeScript/React/CSS.

---

### 2.2. Bài Test 2: Khách thể thụ hưởng (Beneficiary Test)
- **Nghiệp vụ (Domain):** Phục vụ **Khách hàng / Doanh nghiệp / Pháp lý**. Xoay quanh: Dòng tiền, quyền lợi, chiết khấu, đơn hàng, trạng thái thanh toán, xác minh danh tính.
- **Kỹ thuật (Technical):** Phục vụ **Lập trình viên / Trình biên dịch / Hệ thống**. Xoay quanh: Clean code, memory leak, linter rules, security injection, build gate, responsive layout.

---

## 3. Ma Trận Phân Loại 4 Ô (The 2x2 Knowledge Matrix)

| Bản chất \ Phạm vi | 🌐 GLOBAL (Toàn cục `~/.gemini/`) | 📂 LOCAL (Cục bộ `<project>/`) |
| :--- | :--- | :--- |
| **🛠️ KỸ THUẬT (Technical)** | **1. Global Technical Rules**<br/>• SOLID, Clean Architecture.<br/>• Bắt buộc dùng `belp-ui-kit`, cấm HTML controls.<br/>• UTC ISO-8601, Decimal cho tiền.<br/>• Cấm lách linter (`@ts-ignore`, `eslint-disable`).<br/>📍 *Lưu tại:* `~/.gemini/AGENTS.md` & `harness/agy/rules/` | **2. Local Technical Rules**<br/>• Tech stack riêng: FastAPI + SQLAlchemy / Vite + React.<br/>• Cấu trúc thư mục riêng (`src/features/...`).<br/>• Cấu hình DB cục bộ (SQLite / Postgres port 5432).<br/>📍 *Lưu tại:* `<project>/docs/ARCHITECTURE.md` |
| **🧠 NGHIỆP VỤ (Domain)** | **3. Global Domain Rules (Rất hiếm)**<br/>• Tiêu chuẩn dùng chung toàn công ty: Cổng xác thực tập trung SSO, chính sách bảo vệ dữ liệu GDPR toàn hệ thống.<br/>📍 *Lưu tại:* `harness/agy/rules/` (dạng enterprise policy) | **4. Local Domain Knowledge (Chiếm 95% nghiệp vụ)**<br/>• Công thức phí, hạn mức nạp rút.<br/>• Vòng đời trạng thái đơn hàng (PENDING ➔ FILLED).<br/>• Quyền lợi tài khoản VIP.<br/>📍 *Lưu tại:* `<project>/docs/domain/rules/*.md` + **Khóa bằng Unit Test** |

---

## 4. Thuật Toán Nhận Diện Tự Động Của Agent (Decision Pipeline)

Trong chu trình tiếp nhận chỉ thị, Agent chạy pipeline 3 bước để phân loại:

```mermaid
flowchart TD
    Input["Câu lệnh / Đính chính của bạn"] --> Step1["BƯỚC 1: QUÉT TỪ KHÓA ĐẶC TRƯNG (Lexical Scanner)"]
    
    Step1 --> CheckTech{"Có từ khóa kỹ thuật?<br/>(component, props, css, hook, linter,<br/>button, build, typescript, sql...)"}
    Step1 --> CheckDomain{"Có từ khóa nghiệp vụ?<br/>(user, phí, tiền, đơn hàng, chiết khấu,<br/>vip, ví, rút tiền, trạng thái, hủy...)"}

    CheckTech -- "Chỉ chứa từ khóa kỹ thuật" --> Scope1{"BƯỚC 2: QUÉT CỜ PHẠM VI (Scope Qualifier)"}
    CheckDomain -- "Chỉ chứa từ khóa nghiệp vụ" --> DefaultLocalDomain["👉 ĐỊNH TUYẾN: LOCAL DOMAIN MEMORY<br/>(<project>/docs/domain/rules/<module>.md)"]
    
    Scope1 -- "Chứa: 'dự án này', 'repo này', 'stack này'" --> LocalTech["👉 ĐỊNH TUYẾN: LOCAL TECHNICAL RULE<br/>(<project>/docs/ARCHITECTURE.md)"]
    Scope1 -- "Chứa: 'luôn luôn', 'từ nay về sau', 'mọi dự án'" --> GlobalTech["👉 ĐỊNH TUYẾN: GLOBAL TECHNICAL RULE<br/>(harness/agy/rules/ & ~/.gemini/AGENTS.md)"]
    
    Scope1 -- "Không nói rõ phạm vi (Mơ hồ)" --> SafeDefault["🛡️ CHỐT CHẶN AN TOÀN:<br/>Hỏi lại qua ask_question HOẶC ưu tiên lưu Local"]
```

---

### 4.1. Bộ Từ Khóa Phân Loại (Lexical Keywords)
1. **Từ khóa Kỹ thuật (Technical Keywords):**
   `component`, `props`, `hook`, `css`, `style`, `class`, `linter`, `compiler`, `build`, `test`, `import`, `function`, `api endpoint`, `database schema`, `migration`, `async`, `promise`, `typescript`, `eslint`, `git`.
2. **Từ khóa Nghiệp vụ (Business Domain Keywords):**
   `khách hàng`, `user`, `tiền`, `phí`, `hoa hồng`, `đơn hàng`, `sản phẩm`, `chiết khấu`, `vip`, `ví`, `nạp tiền`, `rút tiền`, `thanh toán`, `trạng thái`, `hủy đơn`, `voucher`, `điểm thưởng`, `hạn mức`, `order`, `balance`.

---

## 5. Nguyên Tắc An Toàn: "Ưu Tiên Cục Bộ (Local-First Safety)"

> [!CAUTION]
> **Quy Tắc Chống Ô Nhiễm Bộ Nhớ (Zero-Pollution Rule):**
> Khi Agent **không chắc chắn 100%** một quy tắc là Global hay Local:
> 👉 **MẶC ĐỊNH BẮT BUỘC PHẢI LƯU VÀO LOCAL DỰ ÁN**.

- **Tại sao?**
  - Nếu lưu nhầm vào **Local**: Chỉ có đúng dự án hiện tại bị ảnh hưởng, có thể sửa lại trong vài giây.
  - Nếu lưu nhầm vào **Global**: Quy tắc đó được nạp vào `~/.gemini/AGENTS.md`, gây sai lệch hành vi trên **tất cả các dự án khác** trên cùng máy tính!
- Khi gặp quy tắc kỹ thuật có khả năng mang tính toàn cục nhưng bạn không nói rõ phạm vi, Agent bắt buộc phải dùng `ask_question`:
  > *"Bạn muốn áp dụng quy tắc này cho riêng dự án hiện tại (Local) hay áp dụng vĩnh viễn cho tất cả các dự án trên máy (Global)?"*

---

## 6. Bảng Đối Chiếu Các Tình Huống Thực Tế

| Câu nói thực tế của bạn | Bản chất | Phạm vi | Nơi Agent lưu trữ & Xử lý |
| :--- | :---: | :---: | :--- |
| *"Nút bấm bắt buộc chỉ ghi chữ Thêm, cấm ghi Thêm Task"* | Kỹ thuật (UI Convention) | **Global** | Cập nhật `agy/rules/40-ui-style.md`, re-bundle `~/.gemini/AGENTS.md`. |
| *"Cấm dùng inline style, phải tách class css chung"* | Kỹ thuật (Clean Code) | **Global** | Cập nhật `agy/rules/40-ui-style.md`, re-bundle `~/.gemini/AGENTS.md`. |
| *"Format ngày tháng hiển thị trên web phải là DD/MM/YYYY"* | Kỹ thuật (Presentation Formatter) | **Global** | Cập nhật `agy/rules/40-ui-style.md`. |
| *"Dự án này backend dùng SQLite chạy local chứ không dùng Postgres"* | Kỹ thuật (Tech Stack cụ thể) | **Local** | Cập nhật `<project>/docs/ARCHITECTURE.md`. Không chạm vào Global! |
| *"Phí rút tiền qua cổng Momo là 1.5% tối thiểu 10.000 VNĐ"* | Nghiệp vụ (Billing logic) | **Local** | Cập nhật `<project>/docs/domain/rules/billing.md` + **Viết Unit Test khóa rule**. |
| *"Tài khoản người dùng nếu chưa KYC thì không được nạp quá 5 triệu/ngày"* | Nghiệp vụ (Compliance/Limit) | **Local** | Cập nhật `<project>/docs/domain/rules/kyc.md` + **Viết Unit Test khóa rule**. |
| *"Lịch sử giao dịch chỉ cho phép xem tối đa 90 ngày gần nhất"* | Nghiệp vụ (Data retention logic) | **Local** | Cập nhật `<project>/docs/domain/rules/transaction.md` + **Viết Unit Test khóa rule**. |

---

## 7. Nguyên Tắc Ưu Tiên Khuôn Mẫu Kiến Trúc (Architectural Pattern Precedence)

> [!IMPORTANT]
> **Giải Quyết Điểm Nghẽn Bỏ Sót Tín Hiệu Global (False Negative Fix):**  
> Khi người dùng giao tiếp, họ thường diễn đạt bằng ngôn ngữ đời thường gắn với ngữ cảnh dự án đang làm (ví dụ: *"file test lúc tạo thì đưa vào thư mục temp ấy"*, *"thêm file config t muốn chỉnh tốc độ đọc"*).  
> Nếu Agent chỉ nhìn từ khóa bề nổi (chữ "file test", chữ "tốc độ đọc"), Agent sẽ **nhầm lẫn đây là việc riêng của dự án đó** và chôn vùi bài học vào Local Domain!

### 7.1. Quy tắc phân định theo Nguyên Nhân Gốc Rễ (Root Cause Archetypes)
Dù câu lệnh có chứa từ ngữ ngữ cảnh dự án con, nếu **Nguyên nhân gốc rễ (Root Cause Archetype)** thuộc về 6 nhóm kỹ thuật cốt lõi sau đây, Agent và Harness bắt buộc phải đánh dấu là **`GLOBAL_TECHNICAL`**:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│         6 KHUÔN MẪU KIẾN TRÚC TOÀN CỤC (GLOBAL ARCHITECTURAL ARCHETYPES)              │
├────────────────────────┬───────────────────────────────────────────────────────────────┤
│ 1. DIRECTORY_HYGIENE   │ Quản lý thư mục tạm (temp/), cô lập file test, cấm xả rác     │
│                        │ hoặc sinh file nháp ra thư mục gốc dự án.                     │
├────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 2. CONFIG_EXTERNAL     │ Tách biệt tham số tùy chỉnh ra file config.example.json và     │
│                        │ config.json, tuyệt đối cấm hardcode vào logic mã nguồn.       │
├────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 3. RESILIENCE_FALLBACK │ Dự phòng đa tầng (multi-tier fallback adapter) khi gọi API bên │
│                        │ thứ ba bị kiểm duyệt, rate-limit 429 hoặc timeout.            │
├────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 4. SECURITY_SECRETS    │ Bảo mật khóa API, token, cấm suppress directives lách linter  │
│                        │ (@ts-ignore, eslint-disable, [SuppressMessage]).               │
├────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 5. DATA_CONSISTENCY    │ Cấm dùng IEEE 754 float cho tiền tệ (ép Decimal), bắt buộc    │
│                        │ chuẩn hóa thời gian UTC ISO-8601 và idempotency.              │
├────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 6. LAYER_ARCHITECTURE  │ Phân tách Presentation - Domain - Infrastructure, async/await  │
│                        │ xuyên suốt, Documentation-First trước khi viết code.          │
└────────────────────────┴───────────────────────────────────────────────────────────────┘
```

### 7.2. Cơ chế thực thi tự động qua `scope_classifier.py`
Mỗi khi Agent tiếp nhận phản hồi hoặc khi chạy `harness sync-history`, bộ máy `scope_classifier.py` sẽ tự động phân tích:
1. **Phát hiện Archetype:** Nếu khớp 1 trong 6 khuôn mẫu trên $\rightarrow$ Tự động gán nhãn `SCOPE: GLOBAL_TECHNICAL` (Độ tin cậy 95%) và chỉ định file rule mục tiêu trong `agy/rules/`.
2. **Đề xuất Thăng Hạng (Global Promotion):** Liệt kê trong danh mục ứng viên thăng cấp để Agent đưa vào chu trình 7 công đoạn `evolution_pipeline.py`.
3. **Chống Ô Nhiễm:** Chỉ những quy tắc thuần túy nghiệp vụ (tỷ giá, bước mua hàng, thể lệ minigame...) mới được định tuyến vào `LOCAL_DOMAIN`.

