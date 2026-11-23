#!/usr/bin/env python3
"""
config.py - Telegram Bot Configuration Loader for @belp-harness
Loads configuration from environment variables and local .env files
without requiring third-party libraries (Pure Python stdlib).
"""

import os
import sys
from typing import Dict, Any, Optional

def parse_env_file(file_path: str) -> Dict[str, str]:
    """Parse a .env file into key-value pairs."""
    env_vars: Dict[str, str] = {}
    if not os.path.isfile(file_path):
        return env_vars
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip().strip("'\"")
                    if key:
                        env_vars[key] = val
    except Exception as exc:
        sys.stderr.write(f"[WARN] Failed to parse {file_path}: {exc}\n")
    return env_vars

class BotConfig:
    def __init__(
        self,
        bot_token: str = "",
        default_chat_id: str = "",
        broadcast_enabled: bool = True,
        subscribers_file: str = "",
        api_base_url: str = "https://api.telegram.org",
        bot_username: str = "belp-harness"
    ):
        self.bot_token = bot_token
        self.default_chat_id = default_chat_id
        self.broadcast_enabled = broadcast_enabled
        self.subscribers_file = subscribers_file
        self.api_base_url = api_base_url.rstrip("/")
        self.bot_username = bot_username

    @property
    def is_configured(self) -> bool:
        """Check if bot token is present and validly formatted."""
        return bool(self.bot_token and len(self.bot_token.strip()) > 10 and ":" in self.bot_token)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_configured": self.is_configured,
            "bot_username": self.bot_username,
            "default_chat_id": self.default_chat_id,
            "broadcast_enabled": self.broadcast_enabled,
            "subscribers_file": self.subscribers_file,
            "api_base_url": self.api_base_url
        }

def load_bot_config(base_dir: Optional[str] = None) -> BotConfig:
    """
    Load bot configuration resolving in order:
    1. os.environ
    2. bot-tele/.env
    3. project_root/.env
    """
    if base_dir is None:
        # Default to repo root (parent of bot-tele)
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    bot_tele_dir = os.path.join(base_dir, "bot-tele")
    file_env_local = parse_env_file(os.path.join(bot_tele_dir, ".env"))
    file_env_root = parse_env_file(os.path.join(base_dir, ".env"))

    # Hierarchy: os.environ > bot-tele/.env > root/.env
    merged = {}
    merged.update(file_env_root)
    merged.update(file_env_local)
    merged.update(os.environ)

    bot_token = merged.get("TELEGRAM_BOT_TOKEN", "").strip()
    default_chat_id = merged.get("TELEGRAM_CHAT_ID", "").strip()
    raw_enabled = merged.get("TELEGRAM_BROADCAST_ENABLED", "true").lower()
    broadcast_enabled = raw_enabled in ("true", "1", "yes", "on")
    api_base_url = merged.get("TELEGRAM_API_BASE", "https://api.telegram.org").strip()
    bot_username = merged.get("TELEGRAM_BOT_USERNAME", "belp-harness").strip()

    subscribers_file = merged.get(
        "TELEGRAM_SUBSCRIBERS_FILE",
        os.path.join(bot_tele_dir, "subscribers.json")
    )

    return BotConfig(
        bot_token=bot_token,
        default_chat_id=default_chat_id,
        broadcast_enabled=broadcast_enabled,
        subscribers_file=subscribers_file,
        api_base_url=api_base_url,
        bot_username=bot_username
    )
