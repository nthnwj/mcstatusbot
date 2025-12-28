import discord
from discord.ext import commands, tasks

import base64
import io


class Status(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.presence_updated = None
        self.presence_last_status = None

    async def cog_load(self):
        self.updater.start()

    @commands.command(description="Provides information about the server")
    async def status(self, ctx):
        status = await self.bot.server.async_status()

        motd = status.motd.to_plain()
        version = status.version.name
        latency = f"{int(status.latency)} ms"
        players = "\n".join([player.name for player in status.players.sample][:1023]) if status.players.sample else "No players listed"
        footer = self.bot.config["address"]

        embed = discord.Embed(title="Minecraft Server Status", description=motd, color=0x2ecc71)
        embed.add_field(name="Version", value=version)
        embed.add_field(name="Latency", value=latency)
        embed.add_field(name=f"Players ({status.players.online}/{status.players.max})", value=players, inline=False)
        embed.set_footer(text=footer)

        if status.icon:
            icon = base64.b64decode(status.icon.split(",")[1])
            image = io.BytesIO(icon)
            file = discord.File(image, filename="image.png")
            embed.set_thumbnail(url="attachment://image.png")
        else:
            file = None

        await ctx.send(embed=embed, file=file)

    @tasks.loop(seconds=5)
    async def updater(self):
        if self.presence_updated is not None and (discord.utils.utcnow() - self.presence_updated).total_seconds() < 60:
            return

        status = await self.bot.server.async_status()

        if self.presence_last_status is None or self.presence_last_status.players.online != status.players.online or self.presence_last_status.players.max != status.players.max:
            await self.bot.change_presence(activity=discord.CustomActivity(name=f"{status.players.online}/{status.players.max} players online"))
            self.presence_updated = discord.utils.utcnow()
            self.presence_last_status = status

    @updater.before_loop
    async def before_updater(self):
        await self.bot.wait_until_ready()


async def setup(bot):
    await bot.add_cog(Status(bot))