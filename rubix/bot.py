"""Rubix Bot."""

import json
import time
import urllib.error
import urllib.request

from typing import Any, Callable, Dict, List, Optional

from .errors import APIError, NetworkError
from .models import Keyboard, Message


API_BASE = "https://botapi.rubika.ir/v3"


class Bot:

    def __init__(
        self,
        token: str,
        *,
        timeout: int = 20,
        base_url: str = API_BASE
    ):
        if not token or not isinstance(token, str):
            raise ValueError("A valid bot token is required.")

        self.token = token.strip()
        self.timeout = timeout
        self.base_url = base_url.rstrip("/")

        self._handlers: List[Dict[str, Any]] = []
        self._running = False
        self._offset_id: Optional[str] = None

    # -------------------------
    # API REQUEST
    # -------------------------

    def call(self, method: str, data=None):
        if not isinstance(method, str) or not method:
            raise ValueError("Invalid API method.")

        if data is None:
            data = {}

        if not isinstance(data, dict):
            raise TypeError("API data must be a dictionary.")

        url = f"{self.base_url}/{self.token}/{method}"

        body = json.dumps(
            data,
            ensure_ascii=False
        ).encode("utf-8")

        request = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout
            ) as response:
                raw = response.read().decode("utf-8")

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
                "Unexpected API response format.",
                response=result
            )

        status = result.get("status")

        if status is not None and status != "OK":
            message = (
                result.get("dev_message")
                or result.get("error_message")
                or result.get("message")
                or f"API request failed: {status}"
            )

            raise APIError(
                message,
                response=result,
                status=status
            )

        return result

    # -------------------------
    # BASIC API METHODS
    # -------------------------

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

        return self.call("getUpdates", params)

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
            payload["reply_to_message_id"] = reply_to_message_id

        payload.update(extra)

        return self.call("sendMessage", payload)

    # -------------------------
    # HANDLERS
    # -------------------------

    def on_message(
        self,
        *,
        commands=None,
        filters: Optional[Callable[[Message], bool]] = None
    ):
        if isinstance(commands, str):
            commands = [commands]

        normalized = None

        if commands:
            normalized = {
                str(command).lstrip("/")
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
        return self.on_message(commands=command)

    # -------------------------
    # UPDATE PROCESSING
    # -------------------------

    @staticmethod
    def _updates_data(result):
        if not isinstance(result, dict):
            return {}

        data = result.get("data", result)

        if isinstance(data, dict):
            return data

        return {}

    @classmethod
    def _updates_from(cls, result):
        data = cls._updates_data(result)

        updates = data.get("updates", [])

        if isinstance(updates, list):
            return updates

        return []

    def _dispatch(self, update):
        if not isinstance(update, dict):
            return

        if update.get("type") != "NewMessage":
            return

        raw = update.get("new_message")

        if not isinstance(raw, dict):
            return

        message = Message(
            self,
            raw,
            chat_id=update.get("chat_id")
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

                command = first[1:].split("@", 1)[0]

                if command not in commands:
                    continue

                message.args = parts[1:]

            predicate = handler["filters"]

            if predicate is not None:
                try:
                    if not predicate(message):
                        continue

                except Exception as exc:
                    print(f"[Rubix] Filter error: {exc}")
                    continue

            try:
                handler["function"](message)

            except Exception as exc:
                print(f"[Rubix] Handler error: {exc}")

    # -------------------------
    # POLLING
    # -------------------------

    def run(
        self,
        *,
        poll_interval=1.0,
        limit=100
    ):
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

                    next_offset = data.get("next_offset_id")

                    if next_offset is not None:
                        self._offset_id = str(next_offset)

                except (NetworkError, APIError) as exc:
                    print(f"[Rubix] API error: {exc}")

                except KeyboardInterrupt:
                    break

                if self._running:
                    time.sleep(max(0.0, poll_interval))

        finally:
            self._running = False

    def stop(self):
        self._running = False
