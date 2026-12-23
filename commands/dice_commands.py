# dice_commands.py
from discord.ext import commands
from models.games.rolepy_dice import parse_dice_command, coinflip, roll_stats
from commands.user_commands import active_chars

import random

from character.skills import SKILL_KEY_ABILITIES
from commands.user_commands import active_chars
import random

def ability_modifier(score: int) -> int:
    return (score - 10) // 2

def get_skill_ability(skill_name: str) -> str | None:
    key = skill_name.lower().replace(" ", "_")
    if key in SKILL_KEY_ABILITIES:
        return SKILL_KEY_ABILITIES[key]
    for prefix in ("craft_", "knowledge_", "perform_", "profession_"):
        if key.startswith(prefix):
            return SKILL_KEY_ABILITIES.get(prefix.rstrip("_"))
    return None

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

    @commands.command(name="skill")
    async def skill_roll(self, ctx, *, skill_name: str = None):
        """Usage: !skill climb"""
        if not skill_name:
            return await ctx.send("Usage: `!skill <skill name>`  (example: `!skill climb`)")

        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.get(username)
        if not char:
            return await ctx.send("You're not logged in. Use `!login <character name>` first.")

        ability = get_skill_ability(skill_name)
        if not ability:
            return await ctx.send(f"Unknown skill: **{skill_name}**")

        score = getattr(char, ability, 10)
        ability_mod = ability_modifier(score)

        # Skill ranks — currently 0 because ranks aren't stored on the character yet
        # Later you can do: ranks = char.skills.get(skill_name.lower().replace(" ", "_"), 0)
        ranks = 0

        roll = random.randint(1, 20)
        total = roll + ability_mod + ranks

        ability_name = ability.capitalize()
        await ctx.send(
            f"**{char.name}** rolls **{skill_name.title()}** "
            f"(1d20 **{roll}** + {ability_name} **{ability_mod:+}** + ranks **{ranks}**) = **{total}**"
        )

async def setup(bot):
    await bot.add_cog(DiceCommands(bot))
