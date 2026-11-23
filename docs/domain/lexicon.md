# Từ Điển Thuật Ngữ Nghiệp Vụ (Domain Lexicon & Glossary)
## Phân Hệ Tri Thức Nghiệp Vụ Cục Bộ (Tầng 1: In-Prompt Domain Lexicon)

---

## 1. Mục Tiêu & Phạm Vi (Context)
Cung cấp định nghĩa chuẩn xác, từ viết tắt và thuật ngữ chuyên ngành để Context Generator nạp nhanh (~500 tokens) vào Brief, triệt tiêu hoàn toàn hiện tượng Agent hiểu nhầm hoặc dùng sai từ vựng nghiệp vụ.

---

## 2. Bảng Thuật Ngữ Cốt Lõi (Core Lexicon)

| Thuật ngữ | Tiếng Anh / Mã | Định nghĩa nghiệp vụ chuẩn | Ngữ cảnh sử dụng |
| :--- | :--- | :--- | :--- |
| **Sổ cái tài chính** | `Ledger` | Nhật ký ghi nhận kép bất biến mọi biến động số dư tài khoản. | Phân hệ Billing / Thanh toán |
| **Khóa Idempotent** | `Idempotency Key` | Chuỗi định danh duy nhất (UUIDv7) bảo đảm một lệnh chỉ được xử lý đúng 1 lần. | Ingress API / Webhook |
| **Giao dịch chờ** | `PENDING` | Trạng thái giao dịch vừa khởi tạo, đang khóa hạn mức nhưng chưa trừ số dư thực. | Vòng đời đơn hàng |
| **Giao dịch hoàn tất**| `SETTLED` | Trạng thái giao dịch đã đối soát thành công với cổng thanh toán và ghi nhận doanh thu. | Vòng đời thanh toán |
| **Bản ghi Outbox** | `Outbox Event` | Sự kiện miền được lưu cùng transaction với state DB để bảo đảm tính nguyên tử (Atomicity). | Message Broker / Kafka |
| **Phí chiết khấu VIP**| `VIP Tier Discount`| Tỷ lệ giảm trừ phí giao dịch dựa trên cấp độ tài khoản (VIP 1: 5%, VIP 2: 15%, VIP 3: 25%). | Bảng tính phí `billing.md` |

---

## 3. Ranh Giới Bất Biến (Domain Invariants)
- **Tiền tệ & Số học:** Tuyệt đối không dùng số thực nguyên thủy (`float`/`double`). Bắt buộc dùng `Decimal` với độ chính xác cố định 4 chữ số thập phân.
- **Thời gian chuẩn:** Toàn bộ mốc thời gian sự kiện nghiệp vụ bắt buộc lưu trữ ở định dạng chuẩn **UTC ISO-8601** (`YYYY-MM-DDTHH:mm:ssZ`).
