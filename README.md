
# Rubix 🧩

A simple and developer-friendly Python library for Rubika bots.

**Version:** 0.1.0-beta

## Installation

```bash
pip install rubix-rubika
```

## Quick Start

```python
from rubix import Bot

bot = Bot("TOKEN")

@bot.on_message()
def reply(m):
    if m.text == "سلام":
        m.reply("سلام! 👋")

bot.run()
```

## Commands

```python
@bot.on_command("start")
def start(m):
    m.reply("به ربات خوش آمدید!")
```

## Keyboard

```python
from rubix import Button, Keyboard

keys = Keyboard(
    [Button("شروع"), Button("راهنما")],
    [Button("وب‌سایت", url="https://example.com")]
)

m.reply("انتخاب کن:", buttons=keys)
```

## Features

- Simple message handlers
- Command handlers
- Message replies
- Inline keyboards
- Direct API calls
- Lightweight synchronous client

## Development

Rubix is an independent implementation for the Rubika Bot API.

Current version: `0.1.0-beta`
