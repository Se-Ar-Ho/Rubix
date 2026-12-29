"""Rubix message and keyboard models."""

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional


# --------------------------------------------------
# File
# --------------------------------------------------

@dataclass
class File:
    file_id: Optional[str] = None
    file_name: Optional[str] = None
    size: Optional[int] = None
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return None

        return cls(
            file_id=data.get("file_id"),
            file_name=data.get("file_name"),
            size=data.get("size"),
            raw=data
        )


# --------------------------------------------------
# Sticker
# --------------------------------------------------

@dataclass
class Sticker:
    sticker_id: Optional[str] = None
    emoji: Optional[str] = None
    file_id: Optional[str] = None
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return None

        return cls(
            sticker_id=data.get("sticker_id"),
            emoji=data.get("emoji"),
            file_id=data.get("file_id"),
            raw=data
        )


# --------------------------------------------------
# Poll
# --------------------------------------------------

@dataclass
class PollStatus:
    state: Optional[str] = None
    total_votes: int = 0
    is_closed: bool = False
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return None

        return cls(
            state=data.get("state"),
            total_votes=data.get("total_votes", 0),
            is_closed=data.get("is_closed", False),
            raw=data
        )


@dataclass
class Poll:
    question: Optional[str] = None
    options: Optional[List[Any]] = None
    poll_id: Optional[str] = None
    status: Optional[PollStatus] = None
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return None

        status_data = data.get("status")

        return cls(
            question=data.get("question"),
            options=data.get("options", []),
            poll_id=data.get("poll_id"),
            status=PollStatus.from_dict(status_data),
            raw=data
        )


# --------------------------------------------------
# Location
# --------------------------------------------------

@dataclass
class Location:
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return None

        return cls(
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            raw=data
        )


@dataclass
class LiveLocation(Location):
    live_period: Optional[int] = None


# --------------------------------------------------
# Contact
# --------------------------------------------------

@dataclass
class ContactMessage:
    phone_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    user_id: Optional[str] = None
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return None

        return cls(
            phone_number=data.get("phone_number"),
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            user_id=data.get("user_id"),
            raw=data
        )


# --------------------------------------------------
# Forwarded Message
# --------------------------------------------------

@dataclass
class ForwardedFrom:
    sender_id: Optional[str] = None
    sender_name: Optional[str] = None
    message_id: Optional[str] = None
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return None

        return cls(
            sender_id=data.get("sender_id"),
            sender_name=data.get("sender_name"),
            message_id=data.get("message_id"),
            raw=data
        )


# --------------------------------------------------
# Auxiliary Data
# --------------------------------------------------

@dataclass
class AuxData:
    data: Optional[Dict[str, Any]] = None
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            return None

        return cls(
            data=data,
            raw=data
        )


# --------------------------------------------------
# Button
# --------------------------------------------------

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


# --------------------------------------------------
# Keyboard
# --------------------------------------------------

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


# --------------------------------------------------
# Started Event
# --------------------------------------------------

class StartedEvent:

    def __init__(self, bot, data):
        self.bot = bot
        self.raw = data or {}

        self.chat_id = self.raw.get("chat_id")
        self.update_time = self.raw.get("update_time")

    def reply(self, text, **kwargs):
        if not self.chat_id:
            raise ValueError(
                "This event has no chat_id."
            )

        return self.bot.send_message(
            self.chat_id,
            text,
            **kwargs
        )


# --------------------------------------------------
# Message
# --------------------------------------------------

class Message:

    def __init__(
        self,
        bot,
        data,
        chat_id=None,
        update=None
    ):
        self.bot = bot
        self.raw = data or {}
        self.raw_data = self.raw
        self.update = update or {}

        self.chat_id = (
            chat_id
            or self.raw.get("chat_id")
            or self.raw.get("object_guid")
        )

        self.object_guid = self.raw.get("object_guid")

        self.message_id = (
            self.raw.get("message_id")
            or self.raw.get("messageId")
        )

        self.sender_id = (
            self.raw.get("sender_id")
            or self.raw.get("author_id")
        )

        self.user_id = self.raw.get("user_id")
        self.author_guid = self.raw.get("author_guid")
        self.sender_type = self.raw.get("sender_type")

        self.text = self.raw.get("text") or ""
        self.time = self.raw.get("time")

        self.is_edited = bool(
            self.raw.get("is_edited", False)
        )

        self.update_time = self.update.get("update_time")

        self.reply_to_message_id = (
            self.raw.get("reply_to_message_id")
        )

        self.is_reply = (
            self.reply_to_message_id is not None
        )

        # Content models
        self.file = File.from_dict(
            self.raw.get("file")
        )

        self.sticker = Sticker.from_dict(
            self.raw.get("sticker")
        )

        self.poll = Poll.from_dict(
            self.raw.get("poll")
        )

        self.location = Location.from_dict(
            self.raw.get("location")
        )

        self.live_location = None

        live_data = self.raw.get("live_location")

        if isinstance(live_data, dict):
            self.live_location = LiveLocation(
                latitude=live_data.get("latitude"),
                longitude=live_data.get("longitude"),
                live_period=live_data.get("live_period"),
                raw=live_data
            )

        self.contact_message = ContactMessage.from_dict(
            self.raw.get("contact_message")
        )

        self.forwarded_from = ForwardedFrom.from_dict(
            self.raw.get("forwarded_from")
        )

        self.aux_data = AuxData.from_dict(
            self.raw.get("aux_data")
        )

        # Metadata
        self.metadata = self.raw.get("metadata")
        self.meta_parts = self.raw.get("meta_parts", [])
        self.meta_types = self.raw.get("meta_types", [])

        self.has_metadata = bool(
            self.metadata or self.meta_parts
        )

        self.meta_links = []

        if isinstance(self.meta_parts, list):
            self.meta_links = [
                item for item in self.meta_parts
                if isinstance(item, dict)
            ]

        # Message states
        self.is_command = self.text.startswith("/")

        self.is_forwarded = (
            self.forwarded_from is not None
        )

        self.is_poll = self.poll is not None

        self.is_location = self.location is not None

        self.is_live_location = (
            self.live_location is not None
        )

        self.is_contact = (
            self.contact_message is not None
        )

        self.is_sticker = (
            self.sticker is not None
        )

        self.has_buttons = bool(
            self.raw.get("inline_keypad")
            or self.raw.get("chat_keypad")
        )

        self.has_media = any([
            self.file is not None,
            self.sticker is not None
        ])

        self.has_any_media = self.has_media
        self.is_media = self.has_media
        self.is_text = bool(self.text)

        # File type detection
        file_name = ""

        if self.file and self.file.file_name:
            file_name = self.file.file_name.lower()

        self.is_photo = file_name.endswith(
            (".jpg", ".jpeg", ".png", ".webp")
        )

        self.is_gif = file_name.endswith(".gif")

        self.is_video = file_name.endswith(
            (".mp4", ".mov", ".mkv", ".webm")
        )

        self.is_audio = file_name.endswith(
            (".mp3", ".wav", ".ogg", ".m4a")
        )

        self.is_music = self.is_audio
        self.is_voice = file_name.endswith(
            (".ogg", ".opus", ".amr")
        )

        self.is_document = file_name.endswith(
            (".pdf", ".doc", ".docx", ".txt",
             ".xls", ".xlsx", ".ppt", ".pptx")
        )

        self.is_archive = file_name.endswith(
            (".zip", ".rar", ".7z", ".tar", ".gz")
        )

        self.is_executable = file_name.endswith(
            (".exe", ".apk", ".msi", ".bat")
        )

        self.is_font = file_name.endswith(
            (".ttf", ".otf", ".woff", ".woff2")
        )

        # Formatting metadata
        types = self.meta_types or []

        if not isinstance(types, list):
            types = []

        self.is_bold = "Bold" in types
        self.is_italic = "Italic" in types
        self.is_strike = "Strike" in types
        self.is_underline = "Underline" in types
        self.is_quote = "Quote" in types
        self.is_spoiler = "Spoiler" in types
        self.is_pre = "Pre" in types
        self.is_mono = "Mono" in types
        self.is_link_meta = "Link" in types
        self.is_mention = "Mention" in types

        self.is_formatted = any([
            self.is_bold,
            self.is_italic,
            self.is_strike,
            self.is_underline,
            self.is_quote,
            self.is_spoiler,
            self.is_pre,
            self.is_mono,
            self.is_link_meta,
            self.is_mention
        ])

        self.edited_text = self.text

        self.poll_question = (
            self.poll.question if self.poll else None
        )

        self.poll_options = (
            self.poll.options if self.poll else []
        )

        self.poll_status = (
            self.poll.status if self.poll else None
        )

        self.args = []

    # ----------------------------------------------
    # Reply
    # ----------------------------------------------

    def reply(self, text, **kwargs):
        if not self.chat_id:
            raise ValueError(
                "This message has no chat_id."
            )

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

    # ----------------------------------------------
    # Edit
    # ----------------------------------------------

    def edit(self, text, **kwargs):
        if not self.chat_id or not self.message_id:
            raise ValueError(
                "Message identifiers are missing."
            )

        return self.bot.edit_message_text(
            self.chat_id,
            self.message_id,
            text,
            **kwargs
        )

    # ----------------------------------------------
    # Delete
    # ----------------------------------------------

    def delete(self):
        if not self.chat_id or not self.message_id:
            raise ValueError(
                "Message identifiers are missing."
            )

        return self.bot.delete_message(
            self.chat_id,
            self.message_id
        )

    # ----------------------------------------------
    # Download
    # ----------------------------------------------

    def download(self, save_as=None):
        """Download the file attached to this message."""

        if not self.file or not self.file.file_id:
            raise ValueError(
                "This message does not contain a downloadable file."
            )

        return self.bot.download(
            self.file.file_id,
            save_as=save_as
        )

    # ----------------------------------------------
    # Message Type
    # ----------------------------------------------

    @property
    def message_type(self):

        if self.is_sticker:
            return "sticker"

        if self.is_poll:
            return "poll"

        if self.is_live_location:
            return "live_location"

        if self.is_location:
            return "location"

        if self.is_contact:
            return "contact"

        if self.is_photo:
            return "photo"

        if self.is_video:
            return "video"

        if self.is_gif:
            return "gif"

        if self.is_voice:
            return "voice"

        if self.is_music:
            return "music"

        if self.is_document:
            return "document"

        if self.is_archive:
            return "archive"

        if self.is_text:
            return "text"

        return "unknown"

    # ----------------------------------------------
    # Representation
    # ----------------------------------------------

    def __repr__(self):
        return (
            f"Message("
            f"chat_id={self.chat_id!r}, "
            f"message_id={self.message_id!r}, "
            f"text={self.text!r}"
            f")"
        )
