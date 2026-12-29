from rubix import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.on_message()
def echo(message):
    if message.text:
        message.reply(message.text)


bot.run()
