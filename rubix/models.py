"""Rubix models."""

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional


@dataclass
class Button:
    text: str
    id: Optional[str] = None
    url: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        button_id = self.id or self.text

        if self.url:
            return {
                "id": button_id,
                "type": "Link",
                "button_text": self.text,
                "button_link": {
                    "type": "url",
                    "link_url": self.url
                }
            }

        return {
            "id": button_id,
            "type": "Simple",
            "button_text": self.text
        }


class Keyboard:

    def __init__(self, *rows: Iterable[Any]):
        self.rows: List[List[Button]] = []

        for row in rows:
            if isinstance(row, (str, Button)):
                row = [row]

            self.row(*row)

    def row(self, *buttons):
        if not buttons:
            raise ValueError("A keyboard row needs at least one button.")

        converted = []

        for item in buttons:
            if isinstance(item, Button):
                converted.append(item)
            else:
                converted.append(Button(str(item)))

        self.rows.append(converted)
        return self

    def to_dict(self):
        return {
            "rows": [
                {
                    "buttons": [
                        button.to_dict()
                        for button in row
                    ]
                }
                for row in self.rows
            ]
        }


class StartedEvent:

    def __init__(self, bot, data):
        self.bot = bot
        self.raw = data or {}

        self.chat_id = self.raw.get("chat_id")
        self.update_time = self.raw.get("update_time")

    def reply(self, text, **kwargs):
        if not self.chat_id:
            raise ValueError("This event has no chat_id.")

        return self.bot.send_message(
            self.chat_id,
            text,
            **kwargs
        )


class Message:

    def __init__(self, bot, data, chat_id=None, update=None):
        self.bot = bot
        self.raw = data or {}
        self.raw_data = self.raw

        self.update = update or {}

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

        self.sender_type = self.raw.get("sender_type")
        self.text = self.raw.get("text") or ""
        self.time = self.raw.get("time")

        self.is_edited = bool(
            self.raw.get("is_edited", False)
        )

        self.update_time = self.update.get("update_time")

        self.args = []

    @property
    def is_command(self):
        return self.text.startswith("/")

    @property
    def is_reply(self):
        return self.raw.get("reply_to_message_id") is not None

    @property
    def reply_to_message_id(self):
        return self.raw.get("reply_to_message_id")

    def reply(self, text, **kwargs):
        if not self.chat_id:
            raise ValueError("This message has no chat_id.")

        kwargs.setdefault(
            "reply_to_message_id",
            self.message_id
        )

        return self.bot.send_message(
            self.chat_id,
            text,
            **kwargs
        )

    def answer(self, text, **kwargs):
        return self.reply(text, **kwargs)

    def edit(self, new_text):
        """Edit this message's text."""

        if not self.chat_id or not self.message_id:
            raise ValueError(
                "Cannot edit a message without chat_id and message_id."
            )

        return self.bot.edit_message_text(
            chat_id=self.chat_id,
            message_id=self.message_id,
            text=new_text
        )

    def delete(self):
        """Delete this message."""

        if not self.chat_id or not self.message_id:
            raise ValueError(
                "Cannot delete a message without chat_id and message_id."
            )

        return self.bot.delete_message(
            chat_id=self.chat_id,
            message_id=self.message_id
        )

    def __repr__(self):
        return (
            f"Message("
            f"chat_id={self.chat_id!r}, "
            f"message_id={self.message_id!r}, "
            f"text={self.text!r}"
            f")"
        )
