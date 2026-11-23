# BÁO CÁO CẢI TIẾN KIẾN TRÚC QUY TẮC & TỐI ƯU HÓA NGỮ CẢNH (RULE ARCHITECTURE REFACTOR REPORT)

> **Mã báo cáo:** `HARNESS-REFACTOR-2026-11-21-03` (Phiên bản Executive Micro-Kernel Chuẩn Hóa)  
> **Hệ thống áp dụng:** Google Antigravity & Belp Harness  
> **Trạng thái:** ✅ ĐÃ TRIỂN KHAI TOÀN MẠNG & VƯỢT QUA 10/10 GOLDEN BENCHMARKS  

---

## 1. Bối cảnh & Vấn đề Cốt lõi (Problem Statement)

Trong quá trình vận hành Agent trên nền tảng **Google Antigravity**, tệp quy chuẩn chung `AGENTS.md` gặp 2 rào cản lớn:
1. **Giai đoạn Monolith ban đầu:** Kích thước phình to lên tới **69,002 bytes (~20,000 tokens)**, vượt xa trần 24 KB của Antigravity, khiến **45,123 bytes bị cắt cụt** trên từng lượt prompt và làm đầy bộ nhớ ngữ cảnh liên tục.
2. **Giai đoạn Lean Phase 1 (14.5 KB):** Tuy đã giải quyết được việc bị Antigravity cắt cụt (< 24 KB), nhưng 14.5 KB (~3,631 tokens) vẫn nạp quá nhiều chi tiết quy tắc tĩnh vào prompt, gây tiêu tốn không cần thiết 15-20% dung lượng Context Window trên mỗi lượt trao đổi.

---

## 2. Triết lý Tối ưu: Cần Mới Dùng (Just-In-Time / On-Demand Loading)

Áp dụng nguyên lý cốt lõi của cơ chế **Progressive Disclosure (Phơi bày tịnh tiến theo nhu cầu)**:
> *"Một tệp quy tắc khởi đầu (Root Rules) không phải là bách khoa toàn thư chứa tất cả mọi thứ. Nó là một **Executive Micro-Kernel** (Cổng ranh giới hành vi) định hướng tư duy và điều phối tri thức on-demand."*

### Cấu trúc 2 tầng "Cần mới nạp":
- **Rules On-Demand:** Tách rời 100% các đặc tả kỹ thuật chi tiết (Database migrations, UI tokens, CSS, Clean Architecture topology, Security protocols, 7-stage learning loops) ra khỏi file root và lưu trữ tại `agy/rules/*.md`. Trong `AGENTS.md`, chỉ duy trì **Bảng Điều Hướng Quy Tắc (Rule Router Table)** bắt buộc Agent gọi `read_file` khi tác vụ chạm vào miền đó.
- **Skills On-Demand:** Tách rời 100% nội dung các file `SKILL.md` ra khỏi `AGENTS.md`. Antigravity tự động quản lý danh mục kỹ năng qua khối `<skills>` và Agent chỉ gọi `read_file` nạp nội dung `SKILL.md` khi người dùng kích hoạt kỹ năng đó.
- **Project Mistake Ledger (`AGENTS_LEARNING.md`):** Mỗi dự án duy trì một tệp nhật ký ghi nhớ sai sót cục bộ (< 1 KB) ở thư mục gốc, giúp Agent đọc lướt qua ở đầu phiên để không bao giờ lặp lại lỗi cũ.

---

## 3. Kiến trúc Micro-Kernel Siêu Tinh Gọn (5.2 KB)

```
┌────────────────────────────────────────────────────────────────────────┐
│                   AGENTS.md (Executive Micro-Kernel: ~5.2 KB)          │
├────────────────────────────────────────────────────────────────────────┤
│  4 BẬC THANG HÀNH VI TỐI THƯỢNG (CORE BEHAVIORAL INVARIANTS)           │
│  1. Think Before Coding: Ma trận GSCA, Said vs Assumed, cấm đoán mò    │
│  2. Simplicity First: Ponytail Mode, YAGNI, thang quyết định tối thiểu  │
│  3. Surgical Changes: Pre-Write Audit, cấm @ts-ignore/eslint-disable   │
│  4. Goal-Driven Verification: Test-first tái hiện bug, exit code 0     │
├────────────────────────────────────────────────────────────────────────┤
│  PROGRESSIVE DISCLOSURE RULE ROUTER (NẠP ĐỘNG KHI CẦN)                │
│  - DB & Financial (Decimal/UTC) ──> read_file("agy/rules/30-data-storage.md")   │
│  - UI Design & Components ────────> read_file("agy/rules/40-ui-style.md")       │
│  - Directory Topology & Layers ───> read_file("agy/rules/15-directory-structure.md")│
│  - Security & Secret Hygiene ─────> read_file("agy/rules/10-security.md")       │
│  - Self-Improving Agent Loops ────> read_file("agy/rules/50-self-improving-agent.md")│
│  - Procedural Skills Lifecycle ───> read_file("agy/rules/05-skill-usage.md")    │
│  - Extended Universal Rules ──────> read_file("agy/rules/00-general.md")        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Bảng Số liệu Đối chiếu Qua 3 Giai đoạn Cải tiến

| Chỉ số Đánh giá | Ban đầu (Monolith) | Phase 1 (Lean) | Phase 2 (Executive Micro-Kernel) | Tổng Mức Cải thiện |
| :--- | :--- | :--- | :--- | :--- |
| **Kích thước `AGENTS.md`** | **69,002 bytes** | 14,522 bytes | **5,340 bytes** | 🔻 **Giảm 92.3% (-63.7 KB)** |
| **Ước lượng Tokens / Prompt**| ~20,000 tokens | ~3,631 tokens | **~1,335 tokens** | 🔻 **Tiết kiệm ~18,665 tokens/turn** |
| **Dung lượng bị Truncate** | **45,123 bytes** | 0 bytes | **0 bytes** | 🎯 **Triệt tiêu hoàn toàn** |
| **Tỷ lệ so với trần 24 KB** | 287.5% (Vi phạm) | 60.5% (An toàn) | **22.2% (Siêu tinh gọn)** | 🛡 **Dư thừa tới 77.8% dung lượng** |
| **Số dòng tệp quy tắc** | 1,280+ dòng | 110 dòng | **65 dòng** | ⚡ **Đạt chuẩn tối ưu Micro-Kernel** |
| **Quy tắc miền chi tiết** | Nhồi nhét tĩnh | Nhồi nhét bán phần | **100% On-Demand (`read_file`)** | 🧠 **Context Window sạch tuyệt đối** |
| **Kỹ năng (Skills)** | Nhồi nhét tĩnh (21.8 KB) | Tách rời | **100% On-Demand (`<skills>`)** | 🧩 **Đúng kiến trúc Antigravity** |
| **Golden Benchmarks** | 8/10 | 10/10 | **10/10 PASSED (100%)** | 🏆 **Zero-Regression Tuyệt đối** |

---

## 5. Các Cơ Chế Kiểm Soát Bổ Sung (Pre-Write Audit & Said-vs-Assumed)

1. **Phân tách Rạch ròi "Said vs. Assumed" trong Clarification Gate:**
   - Bộ đánh giá `evaluate_ambiguity.py` tự động phân tách giữa những gì người dùng yêu cầu tường minh (`user_said`) và các điểm Agent tự suy đoán kỹ thuật (`agent_assumed`).
   - Nếu mức độ rủi ro suy đoán là `HIGH`, Agent bắt buộc dừng lại xác nhận với người dùng trước khi viết code.
2. **Chốt chặn Tiền Kiểm Soát (Pre-Write Self-Audit):**
   - Trước khi phát bất kỳ lệnh `write_file` hoặc `edit_file` nào, Agent tự động đối soát bản thảo trong pha suy nghĩ: đảm bảo diff nhỏ nhất, không chứa `@ts-ignore` hay `eslint-disable`, không trừu tượng hóa thừa thãi, dùng Decimal cho tiền tệ và UTC cho thời gian.
3. **Sổ tay Sai sót Cục bộ (`AGENTS_LEARNING.md`):**
   - Đã đồng bộ và khởi tạo tệp sổ tay lỗi trên toàn bộ 37 dự án đang hoạt động. Agent đọc lướt tệp này ở đầu phiên để đảm bảo không bao giờ lặp lại sai lầm cũ trong chính dự án đó.

---

## 6. Kết quả Kiểm định & Bảo chứng Chất lượng

1. **AST Safety Guard (`ast_safety_guard.py`):**
   - Đạt chuẩn tuyệt đối: 0 vi phạm, 0 suppress directives, 0 test bypass.
2. **Rule Evaluator (`rule_evaluator.py`):**
   - Cả 8 tệp quy tắc chi tiết trong `agy/rules/` đều đạt điểm tối đa **100.0/100**.
3. **Baseline Integrity Guard (`baseline_integrity_guard.py`):**
   - Khóa toàn vẹn chữ ký số Merkle Tree Root trên 105 tệp của `agy/`.
   - 0 vi phạm trên cả 4 trụ cột an toàn.
4. **Golden Regression Benchmarks (10/10):**
   - Đạt chuẩn **Zero-Regression 100%** (10/10 benchmarks passed).
5. **Đồng bộ toàn mạng:**
   - Đã đồng bộ tức thì phiên bản Micro-Kernel cùng `AGENTS_LEARNING.md` tới:
     * `Z:\Z, general\harness\AGENTS.md`
     * `C:\Users\ngoxu\.gemini\AGENTS.md` & `gemini.md`
     * Tất cả **37 dự án độc lập** trên ổ đĩa `Z:\`.
