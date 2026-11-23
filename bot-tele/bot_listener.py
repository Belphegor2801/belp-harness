#!/usr/bin/env python3
"""
bot_listener.py - Interactive Bot Polling Daemon for @belp-harness
Listens for Telegram commands (/start, /stop, /status, /help) via long-polling
and auto-subscribes users to receive rule learning broadcast notifications.
Pure Python standard library (urllib.request, json, time, sys, os).
"""

import os
import sys
import time
import json
import argparse
import urllib.request
import urllib.error
from typing import Dict, Any, List, Optional

# Local imports
try:
    from config import load_bot_config, BotConfig
    from subscriber_store import add_subscriber, remove_subscriber, load_subscribers
    from telegram_notifier import send_telegram_message, escape_html
except ImportError:
    from .config import load_bot_config, BotConfig
    from .subscriber_store import add_subscriber, remove_subscriber, load_subscribers
    from .telegram_notifier import send_telegram_message, escape_html

def get_updates(
    token: str,
    offset: Optional[int] = None,
    timeout: int = 20,
    api_base: str = "https://api.telegram.org"
) -> List[Dict[str, Any]]:
    """Poll Telegram API getUpdates."""
    url = f"{api_base.rstrip('/')}/bot{token}/getUpdates?timeout={timeout}"
    if offset is not None:
        url += f"&offset={offset}"

    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout + 5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data.get("ok"):
                return data.get("result", [])
    except urllib.error.URLError as e:
        sys.stderr.write(f"[WARN] Polling network error: {e}\n")
    except Exception as e:
        sys.stderr.write(f"[WARN] getUpdates error: {e}\n")
    return []

def handle_command(
    cmd: str,
    chat_id: Any,
    user: Dict[str, Any],
    config: BotConfig
) -> None:
    """Handle incoming bot commands."""
    cmd_clean = cmd.strip().lower().split("@")[0]
    username = user.get("username", "")
    first_name = user.get("first_name", "bạn")

    if cmd_clean == "/start":
        res = add_subscriber(
            chat_id=chat_id,
            username=username,
            first_name=first_name,
            file_path=config.subscribers_file
        )
        msg = (
            f"👋 Xin chào <b>{escape_html(first_name)}</b>!\n\n"
            f"Bạn đã <b>đăng ký thành công</b> nhận thông báo tự học từ bot <b>@{escape_html(config.bot_username)}</b>.\n\n"
            f"🔔 Mỗi khi hệ thống Antigravity Harness tiếp nhận tín hiệu, tự học và kết tinh một quy tắc (rule) mới "
            f"qua đủ <b>7 công đoạn kiểm định</b>, bạn sẽ nhận được thông báo chi tiết ngay tại đây!\n\n"
            f"Các lệnh hỗ trợ:\n"
            f"• /status - Xem trạng thái hệ thống\n"
            f"• /stop - Hủy đăng ký nhận tin\n"
            f"• /help - Trợ giúp"
        )
        send_telegram_message(config.bot_token, chat_id, msg, api_base=config.api_base_url)
        print(f"  [+] Đăng ký mới/cập nhật: {chat_id} (@{username}) -> Tổng: {res.get('total')}")

    elif cmd_clean == "/stop":
        remove_subscriber(chat_id=chat_id, file_path=config.subscribers_file)
        msg = (
            f"🛑 Bạn đã hủy đăng ký nhận thông báo từ bot <b>@{escape_html(config.bot_username)}</b>.\n"
            f"Gửi /start bất kỳ lúc nào nếu bạn muốn đăng ký lại."
        )
        send_telegram_message(config.bot_token, chat_id, msg, api_base=config.api_base_url)
        print(f"  [-] Hủy đăng ký: {chat_id} (@{username})")

    elif cmd_clean == "/status":
        subscribers = load_subscribers(config.subscribers_file)
        active_count = sum(1 for s in subscribers if s.get("is_active", True))
        msg = (
            f"🤖 <b>Hệ thống Antigravity Harness - Bot @{escape_html(config.bot_username)}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📊 <b>Tổng người đăng ký:</b> {len(subscribers)} (Đang hoạt động: {active_count})\n"
            f"⚡ <b>Trạng thái:</b> SẴN SÀNG BROADCAST\n"
            f"🛡 <b>Quy trình tự học:</b> 7 Công đoạn chuẩn hóa\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"Dùng /help để xem danh sách lệnh."
        )
        send_telegram_message(config.bot_token, chat_id, msg, api_base=config.api_base_url)

    elif cmd_clean == "/help":
        msg = (
            f"📖 <b>Hướng dẫn sử dụng @{escape_html(config.bot_username)}</b>\n\n"
            f"• /start - Đăng ký nhận báo cáo 7 công đoạn tự học quy tắc mới\n"
            f"• /status - Xem số lượng người đăng ký và trạng thái bot\n"
            f"• /stop - Dừng nhận thông báo\n"
            f"• /help - Hiển thị menu trợ giúp này"
        )
        send_telegram_message(config.bot_token, chat_id, msg, api_base=config.api_base_url)

def run_polling_loop(config: BotConfig, poll_once: bool = False) -> None:
    """Run polling loop to receive messages and register subscribers."""
    if not config.is_configured:
        print(f"🛑 [LỖI] Chưa cấu hình TELEGRAM_BOT_TOKEN trong .env hoặc biến môi trường!")
        print(f"   Vui lòng sao chép bot-tele/.env.example sang bot-tele/.env và điền Token từ @BotFather.")
        sys.exit(1)

    print(f"🚀 Khởi động bot listener @{config.bot_username}...")
    print(f"   Subscribers file: {config.subscribers_file}")
    print(f"   Đang chờ lệnh từ Telegram (Nhấn Ctrl+C để dừng)...\n")

    offset = None
    while True:
        try:
            updates = get_updates(config.bot_token, offset=offset, timeout=15, api_base=config.api_base_url)
            for upd in updates:
                offset = upd["update_id"] + 1
                msg = upd.get("message") or upd.get("edited_message")
                if not msg:
                    continue
                chat = msg.get("chat", {})
                chat_id = chat.get("id")
                from_user = msg.get("from", {})
                text = msg.get("text", "")

                if text.startswith("/"):
                    handle_command(text, chat_id, from_user, config)

            if poll_once:
                break
        except KeyboardInterrupt:
            print("\n👋 Đã dừng bot listener.")
            break
        except Exception as e:
            sys.stderr.write(f"[LỖI POLLING] {e}\n")
            time.sleep(2)

def test_connection(config: BotConfig, timeout: int = 6) -> bool:
    """Test connection to Telegram Bot API."""
    print(f"=== KIỂM TRA KẾT NỐI BOT @{config.bot_username} ===")
    if not config.is_configured:
        print("❌ Token chưa được cấu hình hợp lệ trong .env!")
        return False

    url = f"{config.api_base_url}/bot{config.bot_token}/getMe"
    masked_token = config.bot_token[:8] + "..." + config.bot_token[-4:]
    print(f"• Token: {masked_token}")
    print(f"• API Base: {config.api_base_url}")
    print(f"• Đang kết nối thử nghiệm (timeout {timeout}s)...")

    req = urllib.request.Request(url, headers={"User-Agent": "belp-harness-bot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data.get("ok"):
                res = data.get("result", {})
                print(f"✅ KẾT NỐI THÀNH CÔNG!")
                print(f"• Bot ID: {res.get('id')}")
                print(f"• Bot Username: @{res.get('username')}")
                print(f"• Tên hiển thị: {res.get('first_name')}")
                return True
            else:
                print(f"❌ Telegram API trả về phản hồi lỗi: {data}")
                return False
    except urllib.error.HTTPError as he:
        print(f"❌ HTTP Error {he.code}: {he.reason}")
        return False
    except Exception as exc:
        print(f"⚠️ Không nhận được phản hồi từ máy chủ Telegram: {exc}")
        print("\n💡 NGUYÊN NHÂN PHỔ BIẾN TẠI VIỆT NAM:")
        print("   Một số nhà mạng (VNPT, Viettel, FPT) chặn gói tin đến api.telegram.org.")
        print("   -> CÁC CÁCH KHẮC PHỤC NHANH:")
        print("   1. Bật Cloudflare 1.1.1.1 (WARP) hoặc bất kỳ VPN nào trên máy tính.")
        print("   2. Hoặc cấu hình Proxy trong bot-tele/.env: HTTPS_PROXY=http://127.0.0.1:port")
        print("   3. Hoặc dùng reverse proxy (Cloudflare Worker): TELEGRAM_API_BASE=https://your-worker.workers.dev\n")
        return False

def main():
    parser = argparse.ArgumentParser(description="Telegram Bot Listener for @belp-harness")
    parser.add_argument("--once", action="store_true", help="Chạy một lượt lấy update rồi thoát")
    parser.add_argument("--status", action="store_true", help="In ra số lượng người đăng ký hiện tại")
    parser.add_argument("--test", action="store_true", help="Kiểm tra kết nối tới Telegram API bằng Token hiện tại")
    args = parser.parse_args()

    config = load_bot_config()

    if args.test:
        test_connection(config)
        return

    if args.status:
        subscribers = load_subscribers(config.subscribers_file)
        active_count = sum(1 for s in subscribers if s.get("is_active", True))
        print(f"=== TRẠNG THÁI BOT @{config.bot_username} ===")
        print(f"• Token cấu hình: {'ĐÃ CẤU HÌNH' if config.is_configured else 'CHƯA CẤU HÌNH'}")
        print(f"• Tổng số đăng ký: {len(subscribers)} (Hoạt động: {active_count})")
        print(f"• Tệp dữ liệu: {config.subscribers_file}")
        for idx, sub in enumerate(subscribers, 1):
            act = "✅" if sub.get("is_active", True) else "❌"
            print(f"  {idx}. {act} ID: {sub.get('chat_id')} | User: @{sub.get('username')} | Tên: {sub.get('first_name')}")
        return

    run_polling_loop(config, poll_once=args.once)

if __name__ == "__main__":
    main()
