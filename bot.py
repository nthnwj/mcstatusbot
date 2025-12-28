import discord
from discord.ext import commands

import logging
import mcstatus
import yaml

log = logging.getLogger("statusbot")
logging.basicConfig(level=logging.INFO, format="(%(asctime)s) %(levelname)s %(message)s", datefmt="%m/%d/%y - %H:%M:%S %Z")

extensions = ["extensions.status"]


class StatusBot(commands.Bot):
    def __init__(self):
        with open("config.yml", "r") as file:
            self.config = yaml.safe_load(file)

        intents = discord.Intents(messages=True, message_content=True)
        super().__init__(intents=intents, command_prefix=commands.when_mentioned_or(";"))

    async def setup_hook(self):
        self.server = await mcstatus.JavaServer.async_lookup(self.config["address"])

        for extension in extensions:
            await self.load_extension(extension)

    async def on_ready(self):
        log.info(f"Logged in as {self.user.name} - {self.user.id}")

    def run(self):
        super().run(self.config["token"])


if __name__ == "__main__":
    bot = StatusBot()
    bot.run()
