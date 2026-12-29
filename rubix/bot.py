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

    def call(self, method, data=None):
        url = f"{self.base_url}/{self.token}/{method}"

        body = json.dumps(data or {}).encode("utf-8")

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

        if (
            isinstance(result, dict)
            and result.get("status") == "ERROR"
        ):
            raise APIError(
                result.get("error_message")
                or result.get("message")
                or "API request failed.",
                result
            )

        return result

    def get_me(self):
        return self.call("getMe")

    def send_message(
        self,
        chat_id,
        text,
        *,
        buttons=None,
        reply_to_message_id=None,
        disable_notification=False,
        **extra
    ):
        payload = {
            "chat_id": str(chat_id),
            "text": str(text),
            "disable_notification": disable_notification,
        }

        if buttons is not None:
            keypad = (
                buttons.to_dict()
                if isinstance(buttons, Keyboard)
                else buttons
            )
            payload["inline_keypad"] = keypad

        if reply_to_message_id:
            payload["reply_to_message_id"] = reply_to_message_id

        payload.update(extra)

        return self.call("sendMessage", payload)

    def on_message(
        self,
        *,
        commands=None,
        filters: Optional[Callable[[Message], bool]] = None
    ):
        if isinstance(commands, str):
            commands = [commands]

        normalized = (
            {str(c).lstrip("/") for c in commands}
            if commands
            else None
        )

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

    @staticmethod
    def _updates_data(result):
        if isinstance(result, list):
            return {"updates": result}

        if not isinstance(result, dict):
            return {}

        data = result.get("data", result)

        if isinstance(data, dict):
            return data

        if isinstance(data, list):
            return {"updates": data}

        return {}

    @classmethod
    def _updates_from(cls, result):
        data = cls._updates_data(result)

        for key in ("updates", "update_list", "items"):
            value = data.get(key)
            if isinstance(value, list):
                return value

        return []

    def _dispatch(self, update):
        if not isinstance(update, dict):
            return

        if update.get("type") not in (None, "NewMessage"):
            return

        raw = (
            update.get("new_message")
            or update.get("message")
            or update
        )

        message = Message(
            self,
            raw,
            chat_id=update.get("chat_id")
        )

        text = message.text or ""

        for handler in list(self._handlers):
            commands = handler["commands"]

            if commands is not None:
                parts = text.strip().split()

                if not parts or not parts[0].startswith("/"):
                    continue

                command = parts[0][1:].split("@", 1)[0]

                if command not in commands:
                    continue

                message.args = parts[1:]

            predicate = handler["filters"]

            if predicate and not predicate(message):
                continue

            handler["function"](message)

    def run(self, *, poll_interval=1.0, limit=100):
        self._running = True

        try:
            while self._running:
                params = {"limit": limit}

                if self._offset_id:
                    params["offset_id"] = self._offset_id

                try:
                    result = self.call("getUpdates", params)

                    data = self._updates_data(result)

                    for update in self._updates_from(result):
                        self._dispatch(update)

                    next_offset = data.get("next_offset_id")

                    if next_offset is not None:
                        self._offset_id = str(next_offset)

                except (NetworkError, APIError) as exc:
                    print(f"[Rubix] {exc}")
                    time.sleep(max(poll_interval, 1.0))

                except KeyboardInterrupt:
                    break

                if self._running:
                    time.sleep(max(0.0, poll_interval))

        finally:
            self._running = False

    def stop(self):
        self._running = False
