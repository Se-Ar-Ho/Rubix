from rubix import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.on_message()
def echo(m):
    if m.text:
        m.reply(m.text)


bot.run()
