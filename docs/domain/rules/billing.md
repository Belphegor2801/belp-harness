# Quy Chuẩn Nghiệp Vụ Tính Phí & Thanh Toán (Billing Domain Rules)
## Phân Hệ Tri Thức Nghiệp Vụ Cục Bộ (Tầng 2: Modular Domain Rules)

---

## 1. Biểu Phí Giao Dịch Chuẩn (Standard Transaction Fee)
- Phí giao dịch tiêu chuẩn đối với người dùng thông thường (`STANDARD`): **0.25%** trên tổng giá trị giao dịch, tối thiểu 5.000 VNĐ.
- Toàn bộ phép tính phí bắt buộc thực hiện trên backend bằng số thực chính xác cố định (`Decimal`), thuật toán làm tròn Banker's Rounding (Half-Even) đến 2 chữ số thập phân.

---

## 2. Chính Sách Chiết Khấu Theo Cấp Độ VIP (VIP Tier Discounts)

| Cấp độ tài khoản | Điều kiện khối lượng 30 ngày | Tỷ lệ chiết khấu phí | Phí nạp tiền |
| :--- | :--- | :---: | :---: |
| **STANDARD** | Khối lượng < 100.000.000 VNĐ | 0% | 0.1% |
| **VIP 1** | Khối lượng $\ge$ 100.000.000 VNĐ | 10% | Miễn phí |
| **VIP 2** | Khối lượng $\ge$ 500.000.000 VNĐ | 20% | Miễn phí |
| **VIP 3 (Black)** | Khối lượng $\ge$ 2.000.000.000 VNĐ | 35% | Miễn phí |

---

## 3. Chốt Chặn Khóa Nghiệp Vụ Bằng Unit Test (Business Invariant Test)
Mọi thay đổi biểu phí hoặc logic chiết khấu VIP bắt buộc phải kèm theo bài kiểm thử đơn vị hồi quy tại [`tests/unit/test_business_invariants.py`](file:///Z:/Z,%20general/harness/tests/unit/test_business_invariants.py).
Tuyệt đối cấm sửa đổi công thức tính phí mà không vượt qua bài kiểm chuẩn đơn vị này.
