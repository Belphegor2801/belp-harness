#!/usr/bin/env python3
"""
subscriber_store.py - Persistent Subscriber Store for @belp-harness
Tracks chat IDs and user details for broadcasting rule learning reports.
Pure Python standard library (json, os, datetime).
"""

import os
import json
import tempfile
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Set

def _current_utc_iso() -> str:
    """Generate ISO-8601 UTC timestamp."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def load_subscribers(file_path: str) -> List[Dict[str, Any]]:
    """
    Safely load subscribers list from JSON storage.
    Returns empty list if file does not exist or is malformed.
    """
    if not os.path.isfile(file_path):
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data.get("subscribers", [])
            elif isinstance(data, list):
                return data
            return []
    except Exception:
        return []

def save_subscribers(subscribers: List[Dict[str, Any]], file_path: str) -> bool:
    """
    Atomically save subscriber list to prevent corrupted writes.
    """
    target_dir = os.path.dirname(os.path.abspath(file_path))
    os.makedirs(target_dir, exist_ok=True)

    payload = {
        "version": "1.0",
        "updated_at": _current_utc_iso(),
        "total_subscribers": len(subscribers),
        "subscribers": subscribers
    }

    try:
        with tempfile.NamedTemporaryFile("w", dir=target_dir, delete=False, encoding="utf-8") as tmp:
            json.dump(payload, tmp, ensure_ascii=False, indent=2)
            tmp_path = tmp.name

        # On Windows, atomic replace via os.replace
        os.replace(tmp_path, file_path)
        return True
    except Exception as exc:
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        return False

def add_subscriber(
    chat_id: Any,
    username: str = "",
    first_name: str = "",
    file_path: str = ""
) -> Dict[str, Any]:
    """
    Add or update a subscriber by chat_id.
    Returns a dict with {"success": bool, "is_new": bool, "chat_id": chat_id}.
    """
    if not file_path:
        raise ValueError("file_path is required")

    chat_id_str = str(chat_id).strip()
    if not chat_id_str:
        return {"success": False, "is_new": False, "error": "Empty chat_id"}

    subscribers = load_subscribers(file_path)
    now_iso = _current_utc_iso()
    is_new = True

    for sub in subscribers:
        if str(sub.get("chat_id")) == chat_id_str:
            # Existing subscriber, update fields and mark active
            sub["username"] = username or sub.get("username", "")
            sub["first_name"] = first_name or sub.get("first_name", "")
            sub["is_active"] = True
            sub["last_seen_at"] = now_iso
            is_new = False
            break

    if is_new:
        subscribers.append({
            "chat_id": chat_id_str,
            "username": username,
            "first_name": first_name,
            "is_active": True,
            "registered_at": now_iso,
            "last_seen_at": now_iso
        })

    saved = save_subscribers(subscribers, file_path)
    return {
        "success": saved,
        "is_new": is_new,
        "chat_id": chat_id_str,
        "total": len(subscribers)
    }

def remove_subscriber(chat_id: Any, file_path: str) -> Dict[str, Any]:
    """
    Deactivate a subscriber by chat_id.
    """
    if not file_path:
        raise ValueError("file_path is required")

    chat_id_str = str(chat_id).strip()
    subscribers = load_subscribers(file_path)
    found = False

    for sub in subscribers:
        if str(sub.get("chat_id")) == chat_id_str:
            sub["is_active"] = False
            sub["unsubscribed_at"] = _current_utc_iso()
            found = True
            break

    if found:
        saved = save_subscribers(subscribers, file_path)
        return {"success": saved, "found": True, "chat_id": chat_id_str}

    return {"success": False, "found": False, "chat_id": chat_id_str}

def get_active_chat_ids(file_path: str, fallback_chat_id: Optional[str] = None) -> List[str]:
    """
    Get list of unique active chat IDs. Includes fallback_chat_id if provided.
    """
    active_ids: Set[str] = set()

    if fallback_chat_id and str(fallback_chat_id).strip():
        active_ids.add(str(fallback_chat_id).strip())

    if file_path and os.path.isfile(file_path):
        subscribers = load_subscribers(file_path)
        for sub in subscribers:
            if sub.get("is_active", True):
                cid = str(sub.get("chat_id", "")).strip()
                if cid:
                    active_ids.add(cid)

    return sorted(list(active_ids))
