"""Safe, platform-independent reply rules for Kaplumbik TikTok.

A future approved TikTok integration can pass incoming message text here.
This module does not log in to TikTok or read/send group messages itself.
"""
import json
import os
import re
import unicodedata
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "personality_replies.json"


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9@]+", " ", value).strip()


def load_rules():
    with CONFIG_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def bot_was_mentioned(message_text: str, bot_username: str) -> bool:
    username = bot_username.strip().lstrip("@")
    if not username:
        return False
    # Require an @ mention token, not an ordinary occurrence of the name.
    return re.search(r"(?<![A-Za-z0-9_])@" + re.escape(username) + r"(?![A-Za-z0-9_])",
                     message_text, flags=re.IGNORECASE) is not None


def reply_for_message(message_text: str, bot_username: str, rules=None):
    """Return a configured reply only when the bot and a known person are mentioned."""
    if not bot_was_mentioned(message_text, bot_username):
        return None
    rules = rules if rules is not None else load_rules()
    normalized_message = " " + normalize(message_text) + " "
    for person, entry in rules.items():
        names = [person, *entry.get("aliases", [])]
        for name in names:
            normalized_name = normalize(name)
            if normalized_name and re.search(r"(?<![a-z0-9])" + re.escape(normalized_name) + r"(?![a-z0-9])",
                                             normalized_message):
                return entry["reply"]
    return "Buradayım! Kimi kastettin?"
