"""Rubix message filters."""

import re


class Filter:
    """A callable predicate that supports filter composition."""

    def __init__(self, function):
        if not callable(function):
            raise TypeError("Filter function must be callable.")

        self.function = function

    def __call__(self, message):
        try:
            return bool(self.function(message))
        except Exception:
            return False

    def __and__(self, other):
        other = _as_filter(other)
        return Filter(
            lambda message: self(message) and other(message)
        )

    def __or__(self, other):
        other = _as_filter(other)
        return Filter(
            lambda message: self(message) or other(message)
        )

    def __invert__(self):
        return Filter(lambda message: not self(message))

    def __repr__(self):
        return "<Rubix Filter>"


def _as_filter(value):
    if isinstance(value, Filter):
        return value

    if callable(value):
        return Filter(value)

    raise TypeError("Expected a Filter or callable.")


def _text(message):
    value = getattr(message, "text", "")
    return value if isinstance(value, str) else ""


def _command_name(message):
    value = _text(message).strip()

    if not value.startswith("/"):
        return None

    first = value.split(maxsplit=1)[0]

    return first[1:].split("@", 1)[0]


# Basic filters

text = Filter(
    lambda message: bool(_text(message).strip())
)

is_command = Filter(
    lambda message: _command_name(message) is not None
)

reply = Filter(
    lambda message: bool(getattr(message, "is_reply", False))
)

edited = Filter(
    lambda message: bool(getattr(message, "is_edited", False))
)


# Command filters

def command(name=None):
    """Match any command or a specific command."""

    if name is None:
        return is_command

    expected = str(name).strip().lstrip("/").split("@", 1)[0]

    return Filter(
        lambda message: _command_name(message) == expected
    )


# Text filters

def contains(value, *, case_sensitive=False):
    value = str(value)

    if case_sensitive:
        return Filter(
            lambda message: value in _text(message)
        )

    target = value.casefold()

    return Filter(
        lambda message: target in _text(message).casefold()
    )


def startswith(value, *, case_sensitive=True):
    value = str(value)

    if case_sensitive:
        return Filter(
            lambda message: _text(message).startswith(value)
        )

    target = value.casefold()

    return Filter(
        lambda message: _text(message).casefold().startswith(target)
    )


def endswith(value, *, case_sensitive=True):
    value = str(value)

    if case_sensitive:
        return Filter(
            lambda message: _text(message).endswith(value)
        )

    target = value.casefold()

    return Filter(
        lambda message: _text(message).casefold().endswith(target)
    )


def regex(pattern, flags=0):
    compiled = re.compile(pattern, flags)

    return Filter(
        lambda message: compiled.search(_text(message)) is not None
    )


# User and chat filters

def sender_id(value):
    expected = str(value)

    return Filter(
        lambda message: str(
            getattr(message, "sender_id", "")
        ) == expected
    )


def chat_id(value):
    expected = str(value)

    return Filter(
        lambda message: str(
            getattr(message, "chat_id", "")
        ) == expected
    )


# File filters

def _file_data(message):
    raw = getattr(message, "raw_data", None)

    if not isinstance(raw, dict):
        raw = getattr(message, "raw", None)

    if not isinstance(raw, dict):
        return None

    file_data = raw.get("file")

    return file_data if isinstance(file_data, dict) else None


file = Filter(
    lambda message: _file_data(message) is not None
)

photo = Filter(
    lambda message: bool(
        _file_data(message)
        and str(
            _file_data(message).get("file_name", "")
        ).lower().endswith(
            (".jpg", ".jpeg", ".png", ".gif", ".webp")
        )
    )
)


# Custom filters

def custom(function):
    return Filter(function)
