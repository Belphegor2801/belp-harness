# Bot Telegram `@belp-harness` - Kênh Báo Cáo Quy Trình Tự Học 7 Công Đoạn

Hệ thống tích hợp Telegram Bot phục vụ việc thông báo, giám sát và tường trình minh bạch toàn bộ quy trình tự học quy tắc (rule) mới của **Antigravity Harness Engine**.

Mỗi khi hệ thống tiếp nhận tín hiệu (Signal Capture), đánh giá phạm vi, sinh giả thuyết, thử nghiệm kết cấu, vượt qua cổng kiểm định, kết tinh vào tệp thật và đóng dấu Merkle, bot sẽ **tự động broadcast báo cáo chi tiết đến tất cả người dùng đã đăng ký**.

---

## 1. Cấu Trúc Thư Mục `bot-tele/`

```
bot-tele/
├── __init__.py               # Khởi tạo package và export các hàm tiện ích
├── config.py                 # Nạp cấu hình tự động từ biến môi trường & .env
├── subscriber_store.py       # Quản lý danh sách người dùng đăng ký nhận tin (subscribers.json)
├── telegram_notifier.py      # Định dạng báo cáo HTML 7 công đoạn & gửi tin qua Telegram Bot API
├── bot_listener.py           # Daemon long-polling nhận lệnh /start, /stop, /status
├── .env.example              # Mẫu cấu hình biến môi trường
└── README.md                 # Tài liệu hướng dẫn cài đặt và vận hành
```

---

## 2. Hướng Dẫn Thiết Lập Từng Bước

### Bước 1: Tạo Bot trên Telegram
1. Mở ứng dụng Telegram, tìm kiếm **`@BotFather`**.
2. Gửi lệnh `/newbot`.
3. Đặt tên hiển thị: `belp-harness` (hoặc tên tùy chọn).
4. Đặt username kết thúc bằng `bot` (ví dụ: `belp_harness_bot`).
5. Copy chuỗi **HTTP API Token** mà `@BotFather` cung cấp (dạng: `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`).

### Bước 2: Cấu hình biến môi trường
Sao chép tệp mẫu sang `.env`:
```bash
cp bot-tele/.env.example bot-tele/.env
```
Mở tệp `bot-tele/.env` và dán token vào:
```env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ
TELEGRAM_BROADCAST_ENABLED=true
TELEGRAM_BOT_USERNAME=belp-harness
```

> **Lưu ý bảo mật:** Tệp `.env` đã được liệt kê trong `.gitignore`, tuyệt đối không commit token vào Git.

### Bước 3: Khởi chạy Bot Listener để người dùng đăng ký
Chạy daemon lắng nghe trên server hoặc máy trạm:
```bash
python bot-tele/bot_listener.py
```
- Bất kỳ ai mở bot trên Telegram và nhấn **`/start`** sẽ tự động được thêm vào danh sách người nhận (`subscribers.json`).
- Để xem danh sách và trạng thái hiện tại:
```bash
python bot-tele/bot_listener.py --status
```

---

## 3. Quy Trình Broadcast Tự Động (7-Stage Pipeline Trace)

Khi chu trình tự học `evolution_pipeline.py` hoàn thành Stage 7 (Integrity Sealing), hàm `broadcast_evolution_report()` sẽ tự động được kích hoạt:

```
[Trigger tín hiệu] ──► Stage 1..6 ──► Stage 7 (Integrity Sealing)
                                              │
                                              ▼
                                    broadcast_evolution_report()
                                              │
                         ┌────────────────────┴────────────────────┐
                         ▼                                         ▼
                 Đọc subscribers.json                      Format HTML 7 công đoạn
                         │                                         │
                         └────────────────────┬────────────────────┘
                                              ▼
                                 Gửi POST HTTP tới Telegram
                                              │
                                              ▼
                             Người dùng 1, 2, 3... nhận thông báo!
```

Nội dung tin nhắn bao gồm đầy đủ:
- **Mã sự kiện & Tiêu đề:** Event ID (`EVO-...`), Target file, Trigger prompt ban đầu.
- **Stage 1 (Signal Capture):** Phân loại tín hiệu (USER_CORRECTION, BENCHMARK_REGRESSION...).
- **Stage 2 (Scope Assessment):** Đánh giá phạm vi, cấp độ rủi ro, quyết định kết tinh.
- **Stage 3 (Hypotheses Generation):** Số lượng giả thuyết $K=3$, hướng tiếp cận chọn lọc.
- **Stage 4 (Probe & Compose):** Kết cấu giải pháp kết hợp, tệp quy tắc mục tiêu.
- **Stage 5 (Verification Gate):** Trạng thái vượt qua các cổng kiểm chuẩn (Rule Evaluator, Baselines).
- **Stage 6 (Rule Crystallization):** Đường dẫn tệp quy tắc markdown thực tế được ghi vào đĩa.
- **Stage 7 (Integrity Sealing):** Khóa mật mã Merkle Tree, Event ID, Token attributed.

---

## 4. Các Lệnh Người Dùng Tương Tác với Bot

| Lệnh | Ý nghĩa |
| :--- | :--- |
| `/start` | Đăng ký nhận thông báo tự học quy tắc mới từ `@belp-harness` |
| `/stop` | Hủy đăng ký nhận thông báo |
| `/status` | Kiểm tra trạng thái hoạt động của bot và số lượng người đăng ký |
| `/help` | Hiển thị bảng trợ giúp hướng dẫn sử dụng |
