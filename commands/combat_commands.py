import discord
from discord.ext import commands

class CombatCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='attack')
    async def attack(self, ctx, *, target: str):
        await ctx.send(f"⚔️ {ctx.author.display_name} launches an attack at **{target}**!")

    @commands.command(name='defend')
    async def defend(self, ctx):
        await ctx.send(f"🛡️ {ctx.author.display_name} braces for impact, taking a defensive stance.")

    @commands.command(name='flee')
    async def flee(self, ctx):
        await ctx.send(f"🏃 {ctx.author.display_name} attempts to flee the battle!")

    @commands.command(name='taunt')
    async def taunt(self, ctx, *, target: str):
        await ctx.send(f"😤 {ctx.author.display_name} taunts **{target}**, trying to provoke a reaction!")

    @commands.command(name='use')
    async def use_item(self, ctx, *, item: str):
        await ctx.send(f"🧪 {ctx.author.display_name} uses **{item}** in combat.")

    @commands.command(name='cast')
    async def cast_spell(self, ctx, *, spell: str):
        await ctx.send(f"✨ {ctx.author.display_name} casts **{spell}**!")

async def setup(bot):
    await bot.add_cog(CombatCommands(bot))