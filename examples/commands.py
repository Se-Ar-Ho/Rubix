from rubix import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.on_command("start")
def start(message):
    message.reply("سلام! به روبیکس خوش آمدی 👋")


@bot.on_command("help")
def help_command(message):
    message.reply(
        "دستورات ربات:\n"
        "/start - شروع\n"
        "/help - راهنما"
    )


bot.run()
