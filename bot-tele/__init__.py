"""
bot-tele - Telegram Bot Integration for @belp-harness
Broadcasts full 7-stage learning traces to registered subscribers.
"""

from .config import load_bot_config, BotConfig
from .subscriber_store import (
    load_subscribers,
    save_subscribers,
    add_subscriber,
    remove_subscriber,
    get_active_chat_ids,
)
from .telegram_notifier import (
    format_evolution_report_html,
    send_telegram_message,
    broadcast_evolution_report,
    escape_html,
)

__all__ = [
    "load_bot_config",
    "BotConfig",
    "load_subscribers",
    "save_subscribers",
    "add_subscriber",
    "remove_subscriber",
    "get_active_chat_ids",
    "format_evolution_report_html",
    "send_telegram_message",
    "broadcast_evolution_report",
    "escape_html",
]
