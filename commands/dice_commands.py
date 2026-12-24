# dice_commands.py
from discord.ext import commands
from models.games.rolepy_dice import parse_dice_command, coinflip, roll_stats
from commands.user_commands import active_chars

import random

from commands.user_commands import active_chars
import random


class DiceCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="roll")
    async def roll(self, ctx, *, dice: str = ""):
        print ("hit dice roll context...")
        if dice:
            command_line = f"!roll{dice}"
        else:
            command_line = ctx.message.content

        dice_total, num_dice, results, dice_type, modifier = parse_dice_command(command_line)

        response = (
            f"{ctx.author.display_name} rolled a {dice_total} "
            f"on {num_dice}{dice_type}. Results: {results}{modifier}"
        )
        await ctx.send(response)

    @commands.command(name="coinflip")
    async def coinflip_cmd(self, ctx):
        result = coinflip()
        await ctx.send(f"{ctx.author.display_name} flips a coin! Result: {result}")

    @commands.command(name="rollstats")
    async def rollstats(self, ctx):
        stats, rolls_detail = roll_stats()

        detail_lines = [
            f"{r} → {sum(r[1:])}" for r in rolls_detail
        ]

        response = (
                f"🎲 **{ctx.author.display_name} rolls stats!**\n"
                f"Scores: **{stats}**\n"
                f"Details:\n" + "\n".join(detail_lines)
        )

        await ctx.send(response)

async def setup(bot):
    await bot.add_cog(DiceCommands(bot))
