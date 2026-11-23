# Bản Đồ Thực Thể & Vòng Đời Trạng Thái (Domain Entities & State Lifecycle)
## Phân Hệ Tri Thức Nghiệp Vụ Cục Bộ (Tầng 1: Entity Relationship Map)

---

## 1. Bản Đồ Thực Thể Nghiệp Vụ (Entity Relationship Map)

```mermaid
erDiagram
    ACCOUNT ||--o{ ORDER : places
    ACCOUNT ||--o{ LEDGER_ENTRY : owns
    ORDER ||--|| INVOICE : generates
    INVOICE ||--o{ PAYMENT_TX : settles

    ACCOUNT {
        uuid id PK
        string email
        string vip_tier
        decimal balance
        string status
        timestamp created_at_utc
    }

    ORDER {
        uuid id PK
        uuid account_id FK
        decimal total_amount
        string status
        string idempotency_key
        timestamp created_at_utc
    }

    INVOICE {
        uuid id PK
        uuid order_id FK
        decimal net_amount
        decimal tax_amount
        decimal fee_amount
        string status
    }
```

---

## 2. Vòng Đời Chuyển Đổi Trạng Thái Đơn Hàng (Order State Machine)

```mermaid
stateDiagram-v2
    [*] --> CREATED: Khách tạo đơn hàng
    CREATED --> PENDING: Khóa hạn mức số dư
    PENDING --> SETTLED: Thanh toán thành công (Outbox Event)
    PENDING --> CANCELLED: Thanh toán thất bại / Timeout
    SETTLED --> REFUNDED: Hoàn tiền có đối soát
    CANCELLED --> [*]
    REFUNDED --> [*]
```

---

## 3. Quy Tắc Chuyển Trạng Thái (Transition Invariants)
1. **Một chiều (Strict Monotonicity):** Không bao giờ cho phép chuyển từ `SETTLED` ngược lại `PENDING` hoặc `CREATED`.
2. **Khóa Lạc Quan (Optimistic Locking):** Mọi thao tác cập nhật thực thể `ACCOUNT` hoặc `ORDER` bắt buộc phải kèm kiểm tra `version` để chặn ghi đè đồng thời.
