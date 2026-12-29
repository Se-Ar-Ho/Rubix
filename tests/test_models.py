from rubix import Button, Keyboard, Message


class FakeBot:

    def send_message(self, *args, **kwargs):
        return args, kwargs


def test_button():
    button = Button("A", id="a")

    assert button.to_dict()["type"] == "Simple"


def test_keyboard():
    data = Keyboard(
        [Button("A"), Button("B")],
        ["C"]
    ).to_dict()

    assert len(data["rows"]) == 2
    assert len(data["rows"][0]["buttons"]) == 2


def test_message_reply():
    msg = Message(
        FakeBot(),
        {
            "message_id": "m1",
            "text": "hi"
        },
        "c1"
    )

    args, kwargs = msg.reply("hello")

    assert args == ("c1", "hello")
    assert kwargs["reply_to_message_id"] == "m1"
