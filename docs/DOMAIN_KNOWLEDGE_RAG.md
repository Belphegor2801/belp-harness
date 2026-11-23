# Kiến Trúc RAG & Quản Trị Tri Thức Nghiệp Vụ Cục Bộ
## Domain Knowledge Base & Hybrid RAG Architecture

---

## 1. Thách Thức Cốt Lõi Của Tri Thức Nghiệp Vụ (Domain Knowledge)

Khác với quy chuẩn kỹ thuật lập trình (thường dùng chung cho mọi dự án), **Tri thức nghiệp vụ (Business Domain)** sở hữu những đặc tính khác biệt:
1. **Tính cô lập dự án (Project Isolation):** Dự án Crypto Trading có nghiệp vụ đòn bẩy, liquidation, phí maker/taker; dự án Quản lý Chi tiêu có nghiệp vụ sổ quỹ, dòng tiền, hạn mức ngân sách. Tuyệt đối không được phép trộn lẫn.
2. **Khối lượng đồ sộ (High Volume):** Tài liệu nghiệp vụ thực tế (PRD, spec tính phí, quy chế kế toán, biểu phí đối tác) có thể dài hàng trăm trang.
3. **Pha loãng ngữ cảnh (Attention Dilution):** Nếu nhồi toàn bộ tài liệu nghiệp vụ vào prompt (`AGENTS.md`), Context Window sẽ bị tràn, chi phí token bùng nổ và Agent bị mất tập trung vào các quy tắc kỹ thuật cốt lõi.

---

## 2. Kiến Trúc Hybrid RAG 3 Tầng (3-Tier Domain Retrieval)

Hệ thống giải quyết bài toán nghiệp vụ bằng mô hình **Hybrid Domain RAG 3 Tầng**:

```mermaid
flowchart TD
    TaskIn["Yêu cầu nghiệp vụ mới / Câu hỏi spec"] --> Router{"Bộ Định Tuyến Độ Sâu Nghiệp Vụ<br/>(Domain Query Router)"}

    %% TẦNG 1
    Router -- "Tra cứu nhanh thực thể / Từ vựng cốt lõi" --> Tier1["TẦNG 1: IN-PROMPT DOMAIN LEXICON<br/>• <project>/docs/domain/lexicon.md<br/>• <project>/docs/domain/entities.md<br/>• Nạp tóm tắt vào context (Tốn ~500 token)"]

    %% TẦNG 2
    Router -- "Logic chi tiết của 1 module cụ thể" --> Tier2["TẦNG 2: MODULAR FILE-BASED RAG<br/>• <project>/docs/domain/rules/<module>.md<br/>• Chỉ nạp đúng file phân hệ đang làm việc"]

    %% TẦNG 3
    Router -- "Tài liệu PRD / Spec dày hàng trăm trang" --> Tier3["TẦNG 3: NATIVE NOTEBOOKLM MCP (Deep RAG)<br/>• NotebookID của riêng từng dự án<br/>• Gọi MCP tool notebooklm_ask_question<br/>• Trả lời chính xác 100% kèm số trang trích dẫn"]

    Tier1 --> ContextAssembly["Context Triad Assembly (SNR Tối Đa)"]
    Tier2 --> ContextAssembly
    Tier3 --> ContextAssembly
```

---

### Chi Tiết 3 Tầng RAG Nghiệp Vụ:

### 2.1. Tầng 1: In-Prompt Domain Lexicon & Entity Map (Siêu Nhẹ)
- **Tọa độ vật lý:** `<project>/docs/domain/lexicon.md` và `<project>/docs/domain/entities.md`.
- **Mục đích:** Cung cấp từ điển thuật ngữ cốt lõi (Glossary), định nghĩa các viết tắt nghiệp vụ và bản đồ các thực thể chính kèm vòng đời chuyển đổi trạng thái (State Diagram).
- **Cơ chế nạp:** Được tóm tắt siêu ngắn gọn (~500 – 1.000 tokens) đưa vào Prompt Brief của Agent khi bắt đầu tác vụ.
- **Lợi ích:** Agent không bao giờ dùng sai từ ngữ chuyên ngành, không nhầm lẫn giữa các trạng thái (ví dụ: `SETTLED` vs `FINALIZED`, `MAKER` vs `TAKER`).

### 2.2. Tầng 2: Modular File-Based Domain RAG (Theo Phân Hệ)
- **Tọa độ vật lý:** `<project>/docs/domain/rules/<module>.md`.
  - `billing.md`: Cách tính phí nạp/rút, biểu phí phân tầng theo volume, thuế VAT.
  - `trading.md`: Quy tắc đặt lệnh, khớp lệnh, đòn bẩy tối đa, margin call.
  - `kyc.md`: Quy trình xác minh danh tính, điều kiện nâng cấp tài khoản, hạn mức ngày.
- **Cơ chế nạp:** Khi Agent phân tích yêu cầu ở Stage 01 (Scope Decomposition), nếu Scope thuộc module `billing`, Context Generator chỉ mở và đọc đúng file `billing.md`. Các file khác không được nạp để giữ sạch Context Window.

### 2.3. Tầng 3: Deep RAG Tận Dụng Native NotebookLM MCP (Không Tốn Context)
- **Lợi thế native của Antigravity:** Hệ thống đã tích hợp sẵn MCP Server `notebooklm` với đầy đủ các tool: `add_notebook`, `add_source`, `ask_question`, `search_notebooks`.
- **Cách thức vận hành:**
  1. Mỗi dự án khởi tạo một Google Notebook riêng biệt (Ví dụ: `Notebook: MyLife Specs` hoặc `Notebook: Crypto Exchange Specs`).
  2. Nạp toàn bộ tài liệu cồng kềnh (PDF hàng trăm trang, bản thuyết minh tài chính, tài liệu API ngân hàng) vào Notebook đó.
  3. Khi gặp tình huống nghiệp vụ phức tạp, Agent triệu hồi MCP Tool:
     ```json
     {
       "ServerName": "notebooklm",
       "ToolName": "ask_question",
       "Arguments": {
         "notebook_id": "<project_notebook_id>",
         "question": "Quy tắc tính phí phạt tất toán trước hạn đối với hợp đồng kỳ hạn 6 tháng quy định thế nào?"
       }
     }
     ```
  4. NotebookLM (Gemini 1.5 Pro) thực hiện RAG nguồn gốc (Source-grounded RAG) và trả về câu trả lời chính xác tuyệt đối kèm số trang tham chiếu. **Tiêu tốn 0 token ngữ cảnh đọc file của Agent chính**.

---

## 3. Chu Trình Tự Học Nghiệp Vụ Cục Bộ (Local Domain Evolution Loop)

Khi bạn trao đổi và đính chính một quy tắc nghiệp vụ trong dự án, hệ thống kích hoạt chu trình tự học khép kín:

```mermaid
flowchart TD
    UserCorrection["Bạn: 'Ở dự án này, phí sàn là 0.05%, VIP 2 được miễn phí nạp tiền'"] --> Detect{"Phân loại tri thức"}
    
    Detect -- "Quy chuẩn code chung" --> GlobalLearn["Cập nhật Global agy/rules/"]
    Detect -- "Logic nghiệp vụ dự án này" --> LocalPipeline["🧠 KÍCH HOẠT LOCAL DOMAIN LEARNING"]

    subgraph Pipeline["4 Bước Tự Học Nghiệp Vụ Tại Dự Án"]
        Step1["1. Trích xuất Rule nghiệp vụ cấu trúc<br/>(Entity: Fee, VIP >= 2 -> deposit_fee = 0)"]
        Step2["2. Cập nhật vào <project>/docs/domain/rules/billing.md"]
        Step3["3. Ghi nhận vào <project>/agy/history/user_corrections.jsonl"]
        Step4["4. KHÓA NGHIỆP VỤ BẰNG BUSINESS UNIT TEST<br/>(Viết test: test_vip2_deposit_fee_is_zero)"]
        
        Step1 --> Step2 --> Step3 --> Step4
    end

    LocalPipeline --> Pipeline
    Step4 --> Complete["Nghiệp Vụ Được Ghi Nhớ & Bảo Toàn Vĩnh Viễn Trong Repo"]
```

---

## 4. Chốt Chặn Khóa Nghiệp Vụ Bằng Unit Test (Business Invariant Test)

> [!IMPORTANT]
> **Nguyên tắc bảo toàn tri thức:** Tài liệu có thể bị đọc sót, nhưng **Unit Test thì không bao giờ bỏ qua**.
> Khi Agent học được một quy tắc nghiệp vụ mới từ người dùng, Agent bắt buộc phải **viết ngay 1 test case tương ứng** vào bộ kiểm thử của dự án.

Ví dụ: Sau khi học quy tắc *"VIP 2 miễn phí nạp tiền"*, Agent tạo bài test:
```typescript
describe('Business Invariant: Fee Calculation Rules', () => {
  it('should charge 0% deposit fee for VIP tier >= 2 (Rule: EVO-20261114-VIP2)', () => {
    const fee = calculateDepositFee({ amount: 1000, vipLevel: 2 });
    expect(fee).toEqual(new Decimal(0));
  });
});
```
Từ thời điểm này, bất kỳ ai (kể cả một Agent khác) sửa code làm sai lệch logic này, bài test sẽ thất bại ngay tại [Công đoạn 05 (TDD)](file:///Z:/Z,%20general/harness/agy/workflows/05-implementation-tdd.md) $\rightarrow$ **Nghiệp vụ không bao giờ bị phai mờ (Zero Domain Amnesia)**.

---

## 5. Cấu Trúc Thư Mục Mẫu Cho Local Project Memory

```
my-project/
├── agy/                               # Local Harness Assets
│   └── history/                       # Nhật ký tự học của riêng dự án này
│       ├── records.jsonl              # Mốc tiến hóa nghiệp vụ của dự án
│       └── user_corrections.jsonl     # Các lần bạn sửa sai nghiệp vụ
├── docs/                              # Local KnowledgeBase & RAG Store
│   ├── domain/                        # 🧠 KHO TRI THỨC NGHIỆP VỤ
│   │   ├── lexicon.md                 # Thuật ngữ, từ viết tắt, glossary
│   │   ├── entities.md                # Bản đồ thực thể & Vòng đời trạng thái
│   │   └── rules/                     # Chi tiết nghiệp vụ theo phân hệ
│   │       ├── billing.md             # Biểu phí, thuế, chiết khấu
│   │       ├── trading.md             # Khớp lệnh, đòn bẩy, ký quỹ
│   │       └── kyc.md                 # Xác thực tài khoản, hạn mức
│   ├── REQUIREMENTS.md                # Yêu cầu chức năng
│   ├── ARCHITECTURE.md                # Kiến trúc kỹ thuật dự án
│   └── TASKS.md                       # Tiến độ công việc
├── AGENTS.md                          # Kế thừa Global + Bổ sung Domain cục bộ
└── src/                               # Mã nguồn dự án
```
