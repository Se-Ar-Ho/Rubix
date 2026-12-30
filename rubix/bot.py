# File: Rubix-main/rubix/bot.py

"""Rubix Bot."""

import json
import mimetypes
import time
import uuid
import urllib.error
import urllib.request

from pathlib import Path

from .errors import APIError, NetworkError
from .models import Keyboard, Message, StartedEvent


API_BASE = "https://botapi.rubika.ir/v3"


class Bot:
    """Main Rubix bot client."""

    def __init__(
        self,
        token: str,
        *,
        timeout: int = 60,
        base_url: str = API_BASE
    ):
        if not token or not isinstance(token, str):
            raise ValueError("A valid bot token is required.")

        if timeout <= 0:
            raise ValueError("timeout must be greater than zero.")

        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("A valid base_url is required.")

        self.token = token.strip()
        self.timeout = timeout
        self.base_url = base_url.rstrip("/")

        self._handlers = []
        self._started_handlers = []
        self._update_handlers = []

        self._running = False
        self._offset_id = None

    # --------------------------------------------------
    # API REQUEST
    # --------------------------------------------------

    def call(self, method, data=None):
        """Send a request to the Rubika Bot API."""

        if not isinstance(method, str) or not method.strip():
            raise ValueError(
                "API method must be a non-empty string."
            )

        if not isinstance(data, (dict, type(None))):
            raise TypeError(
                "API data must be a dictionary."
            )

        method = method.strip()

        url = (
            f"{self.base_url}/"
            f"{self.token}/"
            f"{method}"
        )

        body = json.dumps(
            data or {},
            ensure_ascii=False
        ).encode("utf-8")

        request = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Rubix"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout
            ) as response:

                raw = response.read().decode(
                    "utf-8",
                    errors="replace"
                )

        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(
                "utf-8",
                errors="replace"
            )

            raise NetworkError(
                f"HTTP {exc.code}: {detail}"
            ) from exc

        except (
            urllib.error.URLError,
            TimeoutError,
            OSError
        ) as exc:
            raise NetworkError(str(exc)) from exc

        try:
            result = json.loads(raw)

        except json.JSONDecodeError as exc:
            raise APIError(
                "The API returned invalid JSON."
            ) from exc

        if not isinstance(result, dict):
            raise APIError(
                "Unexpected API response.",
                response=result
            )

        status = result.get("status")

        if status is not None and status != "OK":
            message = (
                result.get("error_message")
                or result.get("dev_message")
                or result.get("message")
                or f"API request failed: {status}"
            )

            raise APIError(
                message,
                response=result,
                status=status
            )

        return result

    # --------------------------------------------------
    # BASIC API METHODS
    # --------------------------------------------------

    def get_me(self):
        return self.call("getMe")

    def get_updates(
        self,
        offset_id=None,
        limit=None
    ):
        params = {}

        if offset_id is not None:
            params["offset_id"] = str(offset_id)

        if limit is not None:
            params["limit"] = limit

        return self.call(
            "getUpdates",
            params
        )

    def send_message(
        self,
        chat_id,
        text,
        *,
        buttons=None,
        inline_keypad=None,
        chat_keypad=None,
        chat_keypad_type=None,
        reply_to_message_id=None,
        disable_notification=False,
        **extra
    ):
        if not chat_id:
            raise ValueError("chat_id is required.")

        if text is None:
            raise ValueError("text is required.")

        payload = {
            "chat_id": str(chat_id),
            "text": str(text),
            "disable_notification": disable_notification
        }

        if buttons is not None:
            inline_keypad = buttons

        if isinstance(inline_keypad, Keyboard):
            inline_keypad = inline_keypad.to_dict()

        if inline_keypad is not None:
            payload["inline_keypad"] = inline_keypad

        if chat_keypad is not None:
            payload["chat_keypad"] = chat_keypad

        if chat_keypad_type is not None:
            payload["chat_keypad_type"] = chat_keypad_type

        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = str(
                reply_to_message_id
            )

        payload.update(extra)

        return self.call(
            "sendMessage",
            payload
        )

    def edit_message_text(
        self,
        chat_id,
        message_id,
        text,
        **extra
    ):
        if not chat_id or not message_id:
            raise ValueError(
                "chat_id and message_id are required."
            )

        payload = {
            "chat_id": str(chat_id),
            "message_id": str(message_id),
            "text": str(text)
        }

        payload.update(extra)

        return self.call(
            "editMessageText",
            payload
        )

    def delete_message(
        self,
        chat_id,
        message_id
    ):
        if not chat_id or not message_id:
            raise ValueError(
                "chat_id and message_id are required."
            )

        return self.call(
            "deleteMessage",
            {
                "chat_id": str(chat_id),
                "message_id": str(message_id)
            }
        )

    # --------------------------------------------------
    # FILE UPLOAD
    # --------------------------------------------------

    def get_upload_url(self, media_type="File"):
        allowed = (
            "File",
            "Image",
            "Voice",
            "Music",
            "Gif",
            "Video"
        )

        if media_type not in allowed:
            raise ValueError(
                f"Invalid media type. Choose one of: {allowed}"
            )

        result = self.call(
            "requestSendFile",
            {
                "type": media_type
            }
        )

        data = result.get("data")

        if not isinstance(data, dict):
            raise APIError(
                "Invalid upload URL response.",
                response=result
            )

        upload_url = data.get("upload_url")

        if not upload_url:
            raise APIError(
                "Upload URL was not returned by the API.",
                response=result
            )

        return upload_url

    def upload_media_file(
        self,
        upload_url,
        path,
        file_name=None
    ):
        """Upload a local file and return its file_id."""

        if not isinstance(upload_url, str) or not upload_url:
            raise ValueError("A valid upload URL is required.")

        path = Path(path)

        if not path.is_file():
            raise FileNotFoundError(
                f"File not found: {path}"
            )

        file_name = file_name or path.name

        if not isinstance(file_name, str) or not file_name.strip():
            raise ValueError("A valid file name is required.")

        file_name = (
            file_name
            .replace("\\", "_")
            .replace('"', "_")
            .replace("\r", "_")
            .replace("\n", "_")
        )

        boundary = "----Rubix" + uuid.uuid4().hex

        mime_type = (
            mimetypes.guess_type(file_name)[0]
            or "application/octet-stream"
        )

        with path.open("rb") as file:
            file_data = file.read()

        header = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; '
            f'filename="{file_name}"\r\n'
            f"Content-Type: {mime_type}\r\n"
            "\r\n"
        ).encode("utf-8")

        footer = (
            f"\r\n--{boundary}--\r\n"
        ).encode("utf-8")

        body = header + file_data + footer

        request = urllib.request.Request(
            upload_url,
            data=body,
            headers={
                "Content-Type": (
                    f"multipart/form-data; boundary={boundary}"
                ),
                "Content-Length": str(len(body)),
                "User-Agent": "Rubix"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout
            ) as response:

                raw = response.read().decode(
                    "utf-8",
                    errors="replace"
                )

        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(
                "utf-8",
                errors="replace"
            )

            raise NetworkError(
                f"Upload HTTP {exc.code}: {detail}"
            ) from exc

        except (
            urllib.error.URLError,
            TimeoutError,
            OSError
        ) as exc:
            raise NetworkError(
                f"Upload failed: {exc}"
            ) from exc

        try:
            result = json.loads(raw)

        except json.JSONDecodeError as exc:
            raise APIError(
                "Upload server returned invalid JSON."
            ) from exc

        if not isinstance(result, dict):
            raise APIError(
                "Unexpected upload response.",
                response=result
            )

        status = result.get("status")

        if status is not None and status != "OK":
            message = (
                result.get("error_message")
                or result.get("dev_message")
                or result.get("message")
                or f"Upload failed: {status}"
            )

            raise APIError(
                message,
                response=result,
                status=status
            )

        data = result.get("data")

        if not isinstance(data, dict):
            data = {}

        file_id = data.get("file_id")

        if not file_id:
            raise APIError(
                "Upload response did not contain file_id.",
                response=result,
                status=status
            )

        return file_id

    # --------------------------------------------------
    # SEND UPLOADED FILE
    # --------------------------------------------------

    def _send_uploaded_file(
        self,
        chat_id,
        file_id,
        *,
        caption=None,
        reply_to_message_id=None,
        disable_notification=False,
        inline_keypad=None,
        chat_keypad=None,
        chat_keypad_type="None"
    ):
        if not chat_id:
            raise ValueError("chat_id is required.")

        if not file_id:
            raise ValueError("file_id is required.")

        payload = {
            "chat_id": str(chat_id),
            "file_id": str(file_id),
            "text": caption,
            "disable_notification": disable_notification,
            "chat_keypad_type": chat_keypad_type
        }

        if inline_keypad is not None:
            if isinstance(inline_keypad, Keyboard):
                inline_keypad = inline_keypad.to_dict()

            payload["inline_keypad"] = inline_keypad

        if chat_keypad is not None:
            payload["chat_keypad"] = chat_keypad

        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = str(
                reply_to_message_id
            )

        return self.call(
            "sendFile",
            payload
        )

    def send_file(
        self,
        chat_id,
        path=None,
        *,
        file_id=None,
        caption=None,
        file_name=None,
        reply_to_message_id=None,
        disable_notification=False,
        inline_keypad=None,
        chat_keypad=None
    ):
        if path is not None:
            path = Path(path)

            if not file_name:
                file_name = path.name

            upload_url = self.get_upload_url("File")

            file_id = self.upload_media_file(
                upload_url,
                path,
                file_name
            )

        if not file_id:
            raise ValueError(
                "Either path or file_id must be provided."
            )

        return self._send_uploaded_file(
            chat_id,
            file_id,
            caption=caption,
            reply_to_message_id=reply_to_message_id,
            disable_notification=disable_notification,
            inline_keypad=inline_keypad,
            chat_keypad=chat_keypad
        )

    def _send_media(
        self,
        media_type,
        chat_id,
        path=None,
        *,
        file_id=None,
        caption=None,
        file_name=None,
        reply_to_message_id=None,
        disable_notification=False
    ):
        if path is not None:
            path = Path(path)

            if not file_name:
                file_name = path.name

            upload_url = self.get_upload_url(media_type)

            file_id = self.upload_media_file(
                upload_url,
                path,
                file_name
            )

        if not file_id:
            raise ValueError(
                "Either path or file_id must be provided."
            )

        return self._send_uploaded_file(
            chat_id,
            file_id,
            caption=caption,
            reply_to_message_id=reply_to_message_id,
            disable_notification=disable_notification
        )

    def send_image(self, chat_id, path=None, **kwargs):
        return self._send_media(
            "Image",
            chat_id,
            path,
            **kwargs
        )

    def send_video(self, chat_id, path=None, **kwargs):
        return self._send_media(
            "Video",
            chat_id,
            path,
            **kwargs
        )

    def send_music(self, chat_id, path=None, **kwargs):
        return self._send_media(
            "Music",
            chat_id,
            path,
            **kwargs
        )

    def send_voice(self, chat_id, path=None, **kwargs):
        return self._send_media(
            "Voice",
            chat_id,
            path,
            **kwargs
        )

    def send_gif(self, chat_id, path=None, **kwargs):
        return self._send_media(
            "Gif",
            chat_id,
            path,
            **kwargs
        )

    # --------------------------------------------------
    # FILE DOWNLOAD
    # --------------------------------------------------

    def get_file_url(self, file_id):
        if not file_id:
            raise ValueError("file_id is required.")

        result = self.call(
            "getFile",
            {
                "file_id": str(file_id)
            }
        )

        data = result.get("data")

        if not isinstance(data, dict):
            raise APIError(
                "Invalid file response.",
                response=result
            )

        url = data.get("download_url")

        if not url:
            raise APIError(
                "Download URL was not returned by the API.",
                response=result
            )

        return url

    def download(
        self,
        file_id,
        save_as=None,
        *,
        chunk_size=1024 * 256
    ):
        if chunk_size <= 0:
            raise ValueError(
                "chunk_size must be greater than zero."
            )

        url = self.get_file_url(file_id)

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Rubix"
            }
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout
            ) as response:

                if not save_as:
                    content_type = response.headers.get(
                        "Content-Type",
                        ""
                    ).split(";")[0]

                    extension = (
                        mimetypes.guess_extension(content_type)
                        or ".bin"
                    )

                    save_as = f"{file_id}{extension}"

                save_path = Path(save_as)

                with save_path.open("wb") as output:
                    while True:
                        chunk = response.read(chunk_size)

                        if not chunk:
                            break

                        output.write(chunk)

        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(
                "utf-8",
                errors="replace"
            )

            raise NetworkError(
                f"Download HTTP {exc.code}: {detail}"
            ) from exc

        except (
            urllib.error.URLError,
            TimeoutError,
            OSError
        ) as exc:
            raise NetworkError(
                f"Download failed: {exc}"
            ) from exc

        return str(save_path)

    # --------------------------------------------------
    # HANDLERS
    # --------------------------------------------------

    def on_message(
        self,
        *,
        commands=None,
        filters=None
    ):
        if isinstance(commands, str):
            commands = [commands]

        normalized = None

        if commands is not None:
            normalized = {
                str(command)
                .strip()
                .lstrip("/")
                .split("@", 1)[0]
                for command in commands
            }

        def decorator(function):
            self._handlers.append({
                "function": function,
                "commands": normalized,
                "filters": filters
            })

            return function

        return decorator

    def on_command(self, command):
        return self.on_message(
            commands=command
        )

    def on_started(self):
        def decorator(function):
            self._started_handlers.append(function)
            return function

        return decorator

    def on_update(self, filters=None):
        def decorator(function):
            self._update_handlers.append({
                "function": function,
                "filters": filters
            })

            return function

        return decorator

    # --------------------------------------------------
    # UPDATE HELPERS
    # --------------------------------------------------

    @staticmethod
    def _updates_data(result):
        if not isinstance(result, dict):
            return {}

        data = result.get("data", result)

        return data if isinstance(data, dict) else {}

    @classmethod
    def _updates_from(cls, result):
        data = cls._updates_data(result)

        updates = data.get("updates", [])

        return updates if isinstance(updates, list) else []

    # --------------------------------------------------
    # UPDATE DISPATCH
    # --------------------------------------------------

    def _dispatch(self, update):
        if not isinstance(update, dict):
            return

        # General update handlers

        for handler in list(self._update_handlers):
            predicate = handler["filters"]

            try:
                if predicate and not predicate(update):
                    continue

                handler["function"](update)

            except Exception as exc:
                print(
                    f"[Rubix] Update handler error: {exc}"
                )

        update_type = update.get("type")

        # StartedBot

        if update_type == "StartedBot":
            event = StartedEvent(
                self,
                update
            )

            for handler in list(self._started_handlers):
                try:
                    handler(event)

                except Exception as exc:
                    print(
                        f"[Rubix] Started handler error: {exc}"
                    )

            return

        # NewMessage

        if update_type != "NewMessage":
            return

        raw = update.get("new_message")

        if not isinstance(raw, dict):
            return

        message = Message(
            self,
            raw,
            chat_id=update.get("chat_id"),
            update=update
        )

        text = message.text.strip()

        for handler in list(self._handlers):
            commands = handler["commands"]

            if commands is not None:
                parts = text.split()

                if not parts:
                    continue

                first = parts[0]

                if not first.startswith("/"):
                    continue

                command_name = (
                    first[1:]
                    .split("@", 1)[0]
                )

                if command_name not in commands:
                    continue

                message.args = parts[1:]

            predicate = handler["filters"]

            try:
                if predicate and not predicate(message):
                    continue

                handler["function"](message)

            except Exception as exc:
                print(
                    f"[Rubix] Handler error: {exc}"
                )

    # --------------------------------------------------
    # PENDING UPDATES
    # --------------------------------------------------

    def skip_pending_updates(self, limit=100):
        result = self.get_updates(
            limit=limit
        )

        data = self._updates_data(result)

        next_offset = data.get("next_offset_id")

        if next_offset is not None:
            self._offset_id = str(next_offset)

        return len(
            self._updates_from(result)
        )

    # --------------------------------------------------
    # POLLING
    # --------------------------------------------------

    def run(
        self,
        *,
        poll_interval=1.0,
        limit=100,
        skip_pending=False
    ):
        if self._running:
            raise RuntimeError(
                "Rubix is already running."
            )

        if poll_interval < 0:
            raise ValueError(
                "poll_interval cannot be negative."
            )

        if skip_pending:
            try:
                count = self.skip_pending_updates(
                    limit
                )

                print(
                    f"[Rubix] Skipped {count} pending updates."
                )

            except (NetworkError, APIError) as exc:
                print(
                    f"[Rubix] Initial update error: {exc}"
                )

        self._running = True

        try:
            while self._running:
                try:
                    result = self.get_updates(
                        offset_id=self._offset_id,
                        limit=limit
                    )

                    data = self._updates_data(result)
                    updates = self._updates_from(result)

                    for update in updates:
                        if not self._running:
                            break

                        self._dispatch(update)

                    next_offset = data.get(
                        "next_offset_id"
                    )

                    if next_offset is not None:
                        self._offset_id = str(
                            next_offset
                        )

                except (NetworkError, APIError) as exc:
                    print(
                        f"[Rubix] API error: {exc}"
                    )

                    time.sleep(
                        max(poll_interval, 1.0)
                    )

                    continue

                except KeyboardInterrupt:
                    break

                if self._running:
                    time.sleep(
                        max(0.0, poll_interval)
                    )

        finally:
            self._running = False

    def stop(self):
        self._running = False
