"""Rubix models."""

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional


@dataclass
class Button:
    text: str
    id: Optional[str] = None
    url: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        if self.url:
            return {
                "id": self.id or self.text,
                "type": "Link",
                "button_text": self.text,
                "button_link": {
                    "type": "url",
                    "link_url": self.url,
                },
            }

        return {
            "id": self.id or self.text,
            "type": "Simple",
            "button_text": self.text,
        }


class Keyboard:

    def __init__(self, *rows: Iterable[Any]):
        self.rows: List[List[Button]] = []

        for row in rows:
            if isinstance(row, (str, Button)):
                row = [row]

            self.row(*row)

    def row(self, *buttons: Any):
        if not buttons:
            raise ValueError("A keyboard row needs a button.")

        self.rows.append([
            item if isinstance(item, Button) else Button(str(item))
            for item in buttons
        ])

        return self

    def to_dict(self):
        return {
            "rows": [
                {"buttons": [b.to_dict() for b in row]}
                for row in self.rows
            ]
        }


class Message:

    def __init__(self, bot, data, chat_id=None):
        self.bot = bot
        self.raw = data or {}

        self.chat_id = (
            chat_id
            or self.raw.get("chat_id")
            or self.raw.get("object_guid")
        )

        self.message_id = (
            self.raw.get("message_id")
            or self.raw.get("messageId")
        )

        self.sender_id = (
            self.raw.get("sender_id")
            or self.raw.get("author_id")
        )

        self.text = self.raw.get("text") or ""
        self.time = self.raw.get("time")
        self.args = []

    def reply(self, text, **kwargs):
        if not self.chat_id:
            raise ValueError("This message has no chat_id.")

        return self.bot.send_message(
            self.chat_id,
            text,
            reply_to_message_id=self.message_id,
            **kwargs
        )

    def answer(self, text, **kwargs):
        return self.reply(text, **kwargs)

    def __repr__(self):
        return (
            f"Message(chat_id={self.chat_id!r}, "
            f"text={self.text!r})"
        )
