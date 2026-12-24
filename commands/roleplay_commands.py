from discord.ext import commands
import random
from commands.user_commands import active_chars
import os
import ast

from models.character.dnd35srd import SKILL_KEY_ABILITIES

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
def build_full_profile(char) -> str:
    lines = []

    # DM-style intro
    name = char.name or "Unknown"
    desc = ""
    if char.identity and getattr(char.identity, "description", None):
        desc = char.identity.description.strip()

    lines.append(f"You are **{name}**.")
    if desc:
        lines.append("")
        lines.append(desc)
    lines.append("")
    lines.append("---")
    lines.append("")

    # Header
    classes = ", ".join(f"{c} {lvl}" for c, lvl in char.class_progression.items()) or "None"
    lines.append(f"**{char.name}**")
    lines.append(f"Classes: {classes} (total level {char.total_level()})")
    lines.append(f"Ruleset: {char.ruleset}")
    lines.append("")

    # Ability scores
    lines.append("**Ability Scores**")
    lines.append(
        f"STR {char.strength}  DEX {char.dexterity}  CON {char.constitution}  "
        f"INT {char.intelligence}  WIS {char.wisdom}  CHA {char.charisma}"
    )
    lines.append("")

    # Identity
    if char.identity:
        idn = char.identity
        lines.append("**Identity**")

        def parse_pairs(value):
            """Turn stringified Python tuples into real pairs, or return as-is."""
            if not value:
                return []
            if isinstance(value, str):
                try:
                    parsed = ast.literal_eval(value)
                    # Normalize single tuple vs list/tuple of tuples
                    if isinstance(parsed, tuple) and len(parsed) == 2 and isinstance(parsed[0], str):
                        return [parsed]
                    if isinstance(parsed, (list, tuple)):
                        return list(parsed)
                except (ValueError, SyntaxError):
                    return [value]
            if isinstance(value, (list, tuple)):
                return list(value)
            return [value]

        def format_pairs(pairs):
            pairs = parse_pairs(pairs)
            if not pairs:
                return "None"
            names = []
            for item in pairs:
                if isinstance(item, (list, tuple)) and len(item) >= 1:
                    names.append(str(item[0]))
                else:
                    names.append(str(item))
            return ", ".join(names)

        lines.append(f"Traits: {format_pairs(getattr(idn, 'personality_traits', None))}")
        lines.append(f"Ideals: {format_pairs(getattr(idn, 'ideals', None))}")
        lines.append(f"Bonds: {format_pairs(getattr(idn, 'bonds', None))}")
        lines.append(f"Flaws: {format_pairs(getattr(idn, 'flaws', None))}")

        bg = getattr(idn, "background", None)
        bg_pairs = parse_pairs(bg)
        if bg_pairs and isinstance(bg_pairs[0], (list, tuple)) and len(bg_pairs[0]) >= 1:
            lines.append(f"Background: {bg_pairs[0][0]}")
        else:
            lines.append(f"Background: {bg or 'None'}")
        lines.append("")

    # Special abilities
    lines.append("**Special Abilities**")
    lines.append(", ".join(char.special_abilities) if char.special_abilities else "None")
    lines.append("")

    # Physical
    if hasattr(char, "physical_status") and char.physical_status:
        ps = char.physical_status
        lines.append(f"HP: {getattr(ps, 'current_health', '?')}/{getattr(ps, 'max_health', '?')}")
        if hasattr(ps, "hunger_state"):
            lines.append(f"Hunger: {ps.hunger_state()}")
        if hasattr(ps, "thirst_state"):
            lines.append(f"Thirst: {ps.thirst_state()}")
        lines.append("")

    # Mental
    if hasattr(char, "mental_status") and char.mental_status:
        ms = char.mental_status
        lines.append("**Mental**")
        if hasattr(ms, "overall_mood"):
            lines.append(f"Mood: {ms.overall_mood()}")
        lines.append("")

    # Inventory
    lines.append("**Inventory**")
    if char.inventory:
        for item, qty in list(char.inventory.items())[:15]:
            lines.append(f"- {item}: {qty}")
        if len(char.inventory) > 15:
            lines.append(f"... and {len(char.inventory) - 15} more")
    else:
        lines.append("Empty")
    lines.append("")

    lines.append(f"World: {char.world}")
    lines.append(f"Created: {char.date_created}")

    return "\n".join(lines)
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
        await ctx.send(f"🌳 {ctx.author.display_name} blends with the the shadows...")

    @commands.command(name='move')
    async def move(self, ctx, *, destination: str):
        await ctx.send(f"🚶 {ctx.author.display_name} moves towards {destination}.")

    @commands.command(name='say')
    async def say(self, ctx, *, message: str):
        await ctx.send(f"🗣️ {ctx.author.display_name} says: \"{message}\"")

    @commands.command(name='note')
    async def note(self, ctx, *, message: str):
        await ctx.send(f"📄 {ctx.author.display_name} writes a note: \"{message}\" and tucks it away.")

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

    @commands.command(name="whoami", aliases=["me"])
    async def whoami(self, ctx):
        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.get(username)
        if not char:
            return await ctx.author.send("You're not logged in. Use `!login <name>` first.")

        profile = build_full_profile(char)

        # Discord messages are limited to 2000 characters — split if needed
        if len(profile) <= 2000:
            await ctx.author.send(profile)
        else:
            for i in range(0, len(profile), 1900):
                await ctx.author.send(profile[i:i + 1900])

        await ctx.send("Sent your full profile to your DMs.", delete_after=5)

    @commands.command(name="whois")
    async def whois(self, ctx, *, target: str = None):
        """Usage: !whois <character name>"""
        if not target:
            return await ctx.send("Usage: `!whois <character name>`")

        from commands.user_commands import CHAR_DIR
        from models.character.dnd35homebrew import Dnd35HomebrewCharacter

        def norm(s: str) -> str:
            return s.lower().replace(" ", "_").replace("-", "_").strip()

        query = norm(target)
        matches = []
        if os.path.isdir(CHAR_DIR):
            for f in os.listdir(CHAR_DIR):
                if f.lower().endswith(".json") and query in norm(f[:-5]):
                    matches.append(f)

        if not matches:
            return await ctx.send(f"No character found matching **{target}**.")
        if len(matches) > 1:
            options = ", ".join(m[:-5] for m in matches)
            return await ctx.send(f"Multiple matches: {options}. Be more specific.")

        path = os.path.join(CHAR_DIR, matches[0])
        try:
            char = Dnd35HomebrewCharacter.from_json(path)
        except Exception as e:
            return await ctx.send(f"Failed to load: {e}")

        classes = ", ".join(f"{c} {lvl}" for c, lvl in char.class_progression.items()) or "None"
        abilities = (
            f"STR {char.strength}  DEX {char.dexterity}  CON {char.constitution}  "
            f"INT {char.intelligence}  WIS {char.wisdom}  CHA {char.charisma}"
        )
        specials = ", ".join(char.special_abilities[:6]) or "None"

        await ctx.author.send(
            f"**{char.name}**\n"
            f"Classes: {classes} (level {char.total_level()})\n"
            f"{abilities}\n"
            f"Special: {specials}"
        )

    @commands.command(name="skill")
    async def skill_roll(self, ctx, *, skill_name: str = None):
        """Usage: !skill climb"""

        if not skill_name:
            return await ctx.send(
                "Usage: `!skill <skill name>` (example: `!skill climb`)"
            )

        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.get(username)

        if not char:
            return await ctx.send(
                "You're not logged in. Use `!login <character name>` first."
            )

        ability = get_skill_ability(skill_name)

        if not ability:
            return await ctx.send(f"Unknown skill: **{skill_name}**")

        score = getattr(char, ability, 10)
        ability_mod = ability_modifier(score)

        ranks = 0  # Skills are not stored on the character yet.

        roll = random.randint(1, 20)
        total = roll + ability_mod + ranks

        await ctx.send(
            f"**{char.name}** rolls a **{skill_name.title()} Check**!\n"
            f"🎲 D20: **{roll}**\n"
            f"{ability.capitalize()}: **{ability_mod:+}**\n"
            f"Skill Ranks: **{ranks:+}**\n"
            f"**TOTAL: {total}**"
        )

    @commands.command(name="save")
    async def saving_throw(self, ctx, *, save_type: str = None):
        """Usage: !save fortitude"""

        if not save_type:
            return await ctx.send(
                "Usage: `!save <fortitude/reflex/will>`"
            )

        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.get(username)

        if not char:
            return await ctx.send(
                "You're not logged in. Use `!login <character name>` first."
            )

        try:
            result = char.get_saving_throw(save_type)

        except ValueError:
            return await ctx.send(
                f"Unknown saving throw: **{save_type}**. "
                "Use fortitude, reflex, or will."
            )

        roll = random.randint(1, 20)
        total = roll + result["total_bonus"]

        ability = result["ability_name"].capitalize()

        await ctx.send(
            f"**{char.name}** rolls a **{save_type.title()} Save**!\n"
            f"🎲 D20: **{roll}**\n"
            f"{ability}: **{result['ability_modifier']:+}**\n"
            f"Base Save: **{result['base_bonus']:+}**\n"
            f"**TOTAL: {total}**"
        )

async def setup(bot):
    await bot.add_cog(RoleplayCommands(bot))
