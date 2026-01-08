import discord
from discord.ext import commands
import random
from commands.user_commands import active_chars

class RoleplayCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='look')
    async def look(self, ctx, *, target: str = None):
        if target:
            await ctx.send(f"👀 {ctx.author.display_name} looks at {target}.")
        elif self.bot.dm and callable(getattr(self.bot.dm, 'explore', None)):
            description = await self.bot.dm.explore(ctx)
            await ctx.send(f"\ud83d\udc40 {ctx.author.display_name} looks around...\n{description}")
        else:
            await ctx.send(f"\ud83d\udc40 {ctx.author.display_name} looks around.")

    @commands.command(name='listen')
    async def listen(self, ctx, *, target: str = None):
        target_desc = f" to {target}" if target else " carefully"
        await ctx.send(f"🎵 {ctx.author.display_name} listens{target_desc}.")

    @commands.command(name='smell')
    async def smell(self, ctx, *, target: str = None):
        target_desc = f" {target}" if target else " the air"
        await ctx.send(f"👃 {ctx.author.display_name} smells{target_desc}.")

    @commands.command(name='search')
    async def search(self, ctx, *, item: str = "the area"):
        await ctx.send(f"🔎 {ctx.author.display_name} searches {item}.")

    @commands.command(name='open')
    async def open_item(self, ctx, *, item: str):
        await ctx.send(f"📬 {ctx.author.display_name} opens the {item}.")

    @commands.command(name='pickup', aliases=['get'])
    async def pickup(self, ctx, *, item: str):
        await ctx.send(f"👐 {ctx.author.display_name} picks up {item}.")

    @commands.command(name='picklock')
    async def picklock(self, ctx, *, target: str):
        await ctx.send(f"🧷 {ctx.author.display_name} kneels beside the {target} and begins picking the lock with practiced fingers.")

    @commands.command(name='hide')
    async def hide(self, ctx):
        await ctx.send(f"🌳 {ctx.author.display_name} hides skillfully.")

    @commands.command(name='move')
    async def move(self, ctx, *, destination: str):
        await ctx.send(f"🚶 {ctx.author.display_name} moves towards {destination}.")

    @commands.command(name='say')
    async def say(self, ctx, *, message: str):
        await ctx.send(f"🗣️ {ctx.author.display_name} says: \"{message}\"")

    @commands.command(name='note')
    async def note(self, ctx, *, message: str):
        await ctx.send(f"📄 {ctx.author.display_name} writes a note: \"{message}\" and tucks it away.")

    @commands.command(name='me')
    async def me(self, ctx, *, action: str):
        if self.bot.dm and callable(getattr(self.bot.dm, 'ask', None)):
            prompt = f"*{ctx.author.display_name} {action}*"
            response = await self.bot.dm.ask(prompt, ctx)
            await ctx.send(f"{prompt}\n{response}")
        else:
            await ctx.send(f"*{ctx.author.display_name} {action}*")

    @commands.command(name="status")
    async def status(self, ctx):
        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.get(username)
        if not char:
            return await ctx.send("You're not logged in!")
        hp = f"{char.physical_status.current_health}/{char.physical_status.max_health}"
        hunger = char.physical_status.hunger_state()
        thirst = char.physical_status.thirst_state()
        mood = char.mental_status.overall_mood()
        msg = (
            f"**{char.name}** | Level {char.total_level()} | "
            f"HP: {hp} | Hunger: {hunger} | Thirst: {thirst} | Mood: {mood}"
        )
        await ctx.send(msg)

    @commands.command(name="whoami")
    async def whoami(self, ctx):
        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.get(username)
        if not char:
            return await ctx.send("You're not logged in.")
        await ctx.send(f"**You are logged in as {char.name}**")

async def setup(bot):
    await bot.add_cog(RoleplayCommands(bot))
