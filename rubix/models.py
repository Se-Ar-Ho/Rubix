"""Rubix message and keyboard models."""

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional


# -------------------------
# FILE AND MEDIA MODELS
# -------------------------

class File:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.file_id = data.get("file_id")
        self.file_name = data.get("file_name")
        self.size = data.get("size")

    def __repr__(self):
        return (
            f"File(file_name={self.file_name!r}, "
            f"file_id={self.file_id!r})"
        )


class Sticker:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.sticker_id = data.get("sticker_id")
        self.emoji_character = data.get("emoji_character")
        self.file = File(data.get("file"))

    def __repr__(self):
        return f"Sticker(sticker_id={self.sticker_id!r})"


class PollStatus:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.state = data.get("state")
        self.selection_index = data.get("selection_index")
        self.percent_vote_options = data.get(
            "percent_vote_options", []
        )
        self.total_vote = data.get("total_vote")
        self.show_total_votes = data.get("show_total_votes")


class Poll:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.question = data.get("question")
        self.options = data.get("options", [])
        self.poll_status = PollStatus(data.get("poll_status"))

    def __repr__(self):
        return f"Poll(question={self.question!r})"


class Location:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.latitude = data.get("latitude")
        self.longitude = data.get("longitude")


class LiveLocation:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.start_time = data.get("start_time")
        self.live_period = data.get("live_period")
        self.current_location = Location(
            data.get("current_location")
        )
        self.user_id = data.get("user_id")
        self.status = data.get("status")
        self.last_update_time = data.get("last_update_time")


class ContactMessage:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.phone_number = data.get("phone_number")
        self.first_name = data.get("first_name")
        self.last_name = data.get("last_name")


class ForwardedFrom:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.type_from = data.get("type_from")
        self.message_id = data.get("message_id")
        self.from_chat_id = data.get("from_chat_id")
        self.from_sender_id = data.get("from_sender_id")


class AuxData:
    def __init__(self, data=None):
        data = data if isinstance(data, dict) else {}

        self.start_id = data.get("start_id")
        self.button_id = data.get("button_id")


# -------------------------
# KEYBOARD MODELS
# -------------------------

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
            raise ValueError(
                "A keyboard row needs at least one button."
            )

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


# -------------------------
# STARTED EVENT
# -------------------------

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


# -------------------------
# MESSAGE MODEL
# -------------------------

class Message:

    def __init__(self, bot, data, chat_id=None, update=None):
        self.bot = bot
        self.raw = data if isinstance(data, dict) else {}
        self.raw_data = self.raw
        self.update = update if isinstance(update, dict) else {}

        # Basic information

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

        self.user_id = self.sender_id
        self.author_guid = self.sender_id

        self.sender_type = self.raw.get("sender_type")
        self.text = self.raw.get("text") or ""
        self.time = self.raw.get("time")

        self.is_edited = bool(
            self.raw.get("is_edited", False)
        )

        self.update_time = self.update.get("update_time")

        # Reply information

        self.reply_to_message_id = self.raw.get(
            "reply_to_message_id"
        )

        self.is_reply = (
            self.reply_to_message_id is not None
        )

        # Media and content models

        self.file = (
            File(self.raw["file"])
            if isinstance(self.raw.get("file"), dict)
            else None
        )

        self.sticker = (
            Sticker(self.raw["sticker"])
            if isinstance(self.raw.get("sticker"), dict)
            else None
        )

        self.poll = (
            Poll(self.raw["poll"])
            if isinstance(self.raw.get("poll"), dict)
            else None
        )

        self.location = (
            Location(self.raw["location"])
            if isinstance(self.raw.get("location"), dict)
            else None
        )

        self.live_location = (
            LiveLocation(self.raw["live_location"])
            if isinstance(self.raw.get("live_location"), dict)
            else None
        )

        self.contact_message = (
            ContactMessage(self.raw["contact_message"])
            if isinstance(self.raw.get("contact_message"), dict)
            else None
        )

        self.forwarded_from = (
            ForwardedFrom(self.raw["forwarded_from"])
            if isinstance(self.raw.get("forwarded_from"), dict)
            else None
        )

        self.aux_data = (
            AuxData(self.raw["aux_data"])
            if isinstance(self.raw.get("aux_data"), dict)
            else None
        )

        self.button_id = (
            self.aux_data.button_id
            if self.aux_data else None
        )

        self.data = self.button_id

        # Metadata

        metadata = self.raw.get("metadata", {})
        self.metadata = (
            metadata if isinstance(metadata, dict) else {}
        )

        self.meta_parts = self.metadata.get(
            "meta_data_parts", []
        )

        if not isinstance(self.meta_parts, list):
            self.meta_parts = []

        self.meta_types = [
            part.get("type")
            for part in self.meta_parts
            if isinstance(part, dict)
        ]

        self.has_metadata = bool(self.meta_parts)

        # Message states

        self.is_command = self.text.strip().startswith("/")
        self.is_forwarded = self.forwarded_from is not None

        self.is_poll = self.poll is not None
        self.is_location = self.location is not None
        self.is_live_location = self.live_location is not None
        self.is_contact = self.contact_message is not None
        self.is_sticker = self.sticker is not None

        self.has_buttons = "buttons" in self.raw

        self.has_media = any([
            self.file,
            self.sticker,
            self.poll,
            self.location,
            self.live_location
        ])

        self.has_any_media = self.has_media
        self.is_media = self.has_media

        self.is_text = bool(
            self.text and not self.has_media
        )

        # File type detection

        filename = ""

        if self.file and self.file.file_name:
            filename = self.file.file_name.lower()

        self.is_photo = filename.endswith(
            (".jpg", ".jpeg", ".png", ".webp")
        )

        self.is_gif = filename.endswith(".gif")

        self.is_video = filename.endswith(
            (".mp4", ".mov", ".avi", ".mkv", ".webm")
        )

        self.is_audio = filename.endswith(
            (".mp3", ".wav", ".ogg", ".m4a", ".flac")
        )

        self.is_music = self.is_audio

        self.is_voice = filename.endswith(
            (".ogg", ".m4a")
        )

        self.is_document = filename.endswith(
            (
                ".pdf", ".doc", ".docx", ".txt",
                ".xls", ".xlsx", ".ppt", ".pptx"
            )
        )

        self.is_archive = filename.endswith(
            (".zip", ".rar", ".7z", ".tar", ".gz")
        )

        self.is_executable = filename.endswith(
            (".exe", ".msi", ".bat", ".sh")
        )

        self.is_font = filename.endswith(
            (".ttf", ".otf", ".woff", ".woff2")
        )

        # Formatting metadata

        self.is_bold = "Bold" in self.meta_types
        self.is_italic = "Italic" in self.meta_types
        self.is_strike = "Strike" in self.meta_types
        self.is_underline = "Underline" in self.meta_types
        self.is_quote = "Quote" in self.meta_types
        self.is_spoiler = "Spoiler" in self.meta_types
        self.is_pre = "Pre" in self.meta_types
        self.is_mono = "Mono" in self.meta_types
        self.is_link_meta = "Link" in self.meta_types
        self.is_mention = "MentionText" in self.meta_types

        self.meta_links = [
            part.get("link_url")
            for part in self.meta_parts
            if isinstance(part, dict)
            and part.get("type") == "Link"
            and part.get("link_url")
        ]

        self.is_formatted = any([
            self.is_bold,
            self.is_italic,
            self.is_strike,
            self.is_underline,
            self.is_quote,
            self.is_spoiler,
            self.is_pre,
            self.is_mono
        ])

        self.edited_text = (
            self.raw.get("edited_text")
            if self.is_edited else None
        )

        # Poll shortcuts

        self.poll_question = (
            self.poll.question if self.poll else None
        )

        self.poll_options = (
            self.poll.options if self.poll else []
        )

        self.poll_status = (
            self.poll.poll_status if self.poll else None
        )

        self.args = []

    # -------------------------
    # MESSAGE TYPE
    # -------------------------

    @property
    def message_type(self):
        if self.is_poll:
            return "poll"

        if self.is_live_location:
            return "live_location"

        if self.is_location:
            return "location"

        if self.is_contact:
            return "contact"

        if self.is_sticker:
            return "sticker"

        if self.is_photo:
            return "photo"

        if self.is_gif:
            return "gif"

        if self.is_video:
            return "video"

        if self.is_voice:
            return "voice"

        if self.is_music:
            return "music"

        if self.is_document:
            return "document"

        if self.is_archive:
            return "archive"

        if self.is_executable:
            return "executable"

        if self.is_font:
            return "font"

        if self.file:
            return "file"

        if self.text:
            return "text"

        return "empty"

    # -------------------------
    # MESSAGE ACTIONS
    # -------------------------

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
        if not self.chat_id or not self.message_id:
            raise ValueError(
                "Cannot edit a message without chat_id and message_id."
            )

        return self.bot.edit_message_text(
            self.chat_id,
            self.message_id,
            new_text
        )

    def delete(self):
        if not self.chat_id or not self.message_id:
            raise ValueError(
                "Cannot delete a message without chat_id and message_id."
            )

        return self.bot.delete_message(
            self.chat_id,
            self.message_id
        )

    def __repr__(self):
        return (
            f"Message("
            f"chat_id={self.chat_id!r}, "
            f"message_id={self.message_id!r}, "
            f"message_type={self.message_type!r}, "
            f"text={self.text!r}"
            f")"
        )
