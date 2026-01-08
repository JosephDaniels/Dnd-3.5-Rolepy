# dice_commands.py
from discord.ext import commands
from models.games.rolepy_dice import parse_dice_command, coinflip

class DiceCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="roll")
    async def roll(self, ctx, *, dice: str):
        username = ctx.author.display_name
        command_line = f"!roll {dice}"

        dice_total, num_dice, results, dice_type, modifier = parse_dice_command(command_line)

        response = (
            f"{username} rolled a {dice_total} "
            f"on a {num_dice}{dice_type}. "
            f"Results: {results}{modifier}"
        )
        await ctx.send(response)

    @commands.command(name="coinflip")
    async def coinflip_cmd(self, ctx):
        result = coinflip()
        await ctx.send(f"{ctx.author.display_name} flips a coin! Result: {result}")

async def setup(bot):
    await bot.add_cog(DiceCommands(bot))
