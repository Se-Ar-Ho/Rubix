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

    def to_dict(self) -> Dict[str, Any]:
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

    def build(self):
        return self.to_dict()


class Message:

    def __init__(self, bot, data, chat_id=None):
        self.bot = bot
        self.raw = data or {}
        self.raw_data = self.raw

        self.chat_id = (
            chat_id
            or self.raw.get("chat_id")
            or self.raw.get("object_guid")
        )

        self.object_guid = self.chat_id

        self.message_id = (
            self.raw.get("message_id")
            or self.raw.get("messageId")
        )

        self.sender_id = (
            self.raw.get("sender_id")
            or self.raw.get("author_id")
        )

        self.author_guid = self.sender_id

        self.text = self.raw.get("text") or ""
        self.time = self.raw.get("time")

        self.reply_to_message_id = (
            self.raw.get("reply_to_message_id")
        )

        self.args = []

        self.file = self.raw.get("file")
        self.sticker = self.raw.get("sticker")
        self.poll = self.raw.get("poll")
        self.location = self.raw.get("location")
        self.live_location = self.raw.get("live_location")
        self.contact_message = self.raw.get("contact_message")
        self.forwarded_from = self.raw.get("forwarded_from")
        self.aux_data = self.raw.get("aux_data")

        self.is_command = self.text.startswith("/")

        self.is_reply = self.reply_to_message_id is not None
        self.is_forwarded = self.forwarded_from is not None

        self.is_text = bool(
            self.text
            and not any([
                self.file,
                self.sticker,
                self.poll,
                self.location,
                self.live_location
            ])
        )

        self.is_media = any([
            self.file,
            self.sticker,
            self.poll,
            self.location,
            self.live_location
        ])

        self.has_media = self.is_media
        self.is_poll = self.poll is not None
        self.is_location = self.location is not None
        self.is_live_location = self.live_location is not None
        self.is_contact = self.contact_message is not None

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

    def __repr__(self):
        return (
            f"Message("
            f"chat_id={self.chat_id!r}, "
            f"message_id={self.message_id!r}, "
            f"text={self.text!r}"
            f")"
        )
