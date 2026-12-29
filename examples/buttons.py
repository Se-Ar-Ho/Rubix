from rubix import Bot, Button, Keyboard

bot = Bot("YOUR_BOT_TOKEN")


@bot.on_message()
def menu(m):
    keys = Keyboard(
        [
            Button("شروع", id="start"),
            Button("راهنما", id="help")
        ],
        [
            Button(
                "وب‌سایت",
                url="https://example.com"
            )
        ]
    )

    m.reply("منوی ربات:", buttons=keys)


bot.run()
