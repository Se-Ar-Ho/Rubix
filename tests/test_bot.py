# File: Rubix-main/tests/test_bot.py

import json
from unittest.mock import patch

import pytest

from rubix import APIError, Bot, Message


class FakeResponse:

    def __init__(self, payload):
        self.payload = json.dumps(
            payload
        ).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def test_call_accepts_ok_status():
    bot = Bot("test-token")

    with patch(
        "rubix.bot.urllib.request.urlopen"
    ) as mocked:

        mocked.return_value = FakeResponse({
            "status": "OK",
            "data": {
                "id": "123"
            }
        })

        result = bot.call("getMe")

    assert result["status"] == "OK"
    assert result["data"]["id"] == "123"


def test_call_raises_for_server_error():
    bot = Bot("test-token")

    with patch(
        "rubix.bot.urllib.request.urlopen"
    ) as mocked:

        mocked.return_value = FakeResponse({
            "status": "SERVER_ERROR"
        })

        with pytest.raises(APIError) as caught:
            bot.call("getMe")

    assert caught.value.status == "SERVER_ERROR"


def test_call_raises_for_invalid_json():
    bot = Bot("test-token")

    class InvalidResponse(FakeResponse):

        def __init__(self):
            self.payload = b"invalid json"

    with patch(
        "rubix.bot.urllib.request.urlopen"
    ) as mocked:

        mocked.return_value = InvalidResponse()

        with pytest.raises(APIError):
            bot.call("getMe")


def test_call_rejects_invalid_data():
    bot = Bot("test-token")

    with pytest.raises(TypeError):
        bot.call("sendMessage", "invalid")


def test_message_edit_forwards_extra_arguments():

    class FakeBot:

        def edit_message_text(self, *args, **kwargs):
            return args, kwargs

    message = Message(
        FakeBot(),
        {
            "message_id": "m1",
            "text": "before"
        },
        chat_id="c1"
    )

    args, kwargs = message.edit(
        "after",
        parse_mode="Markdown"
    )

    assert args == ("c1", "m1", "after")
    assert kwargs == {
        "parse_mode": "Markdown"
    }
