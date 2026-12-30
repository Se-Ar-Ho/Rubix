# File: Rubix-main/tests/test_filters.py

from types import SimpleNamespace

from rubix import filters


def test_text_filter():
    message = SimpleNamespace(
        text="hello world"
    )

    assert filters.text(message)


def test_empty_text_filter():
    message = SimpleNamespace(
        text="   "
    )

    assert not filters.text(message)


def test_command_filter():
    message = SimpleNamespace(
        text="/start hello"
    )

    assert filters.is_command(message)
    assert filters.command("start")(message)
    assert filters.command()(message)

    assert not filters.command("help")(message)


def test_command_filter_with_bot_username():
    message = SimpleNamespace(
        text="/start@ExampleBot"
    )

    assert filters.command("start")(message)


def test_contains_filter():
    message = SimpleNamespace(
        text="Hello World"
    )

    assert filters.contains("hello")(message)
    assert not filters.contains(
        "hello",
        case_sensitive=True
    )(message)


def test_filter_composition():
    message = SimpleNamespace(
        text="hello world",
        sender_id="user1"
    )

    combined = (
        filters.contains("hello")
        & filters.sender_id("user1")
    )

    assert combined(message)

    assert (
        filters.contains("hello")
        | filters.contains("bye")
    )(message)

    assert (
        ~filters.contains("bye")
    )(message)


def test_custom_filter():
    message = SimpleNamespace(
        text="hello"
    )

    custom_filter = filters.custom(
        lambda msg: msg.text == "hello"
    )

    assert custom_filter(message)


def test_filter_handles_exceptions():
    broken = filters.custom(
        lambda msg: 1 / 0
    )

    message = SimpleNamespace(
        text="hello"
    )

    assert not broken(message)
