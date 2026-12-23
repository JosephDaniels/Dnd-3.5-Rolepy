import os
import json
from discord.ext import commands
from character.character import Character

HELP_LOGIN = "Usage: !login <character_name>"
# Resolve paths relative to this file so they work no matter where the bot is started from
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
LOGIN_FILE = os.path.normpath(os.path.join(_THIS_DIR, "..", "data", "logged_in.json"))
CHAR_DIR = os.path.normpath(os.path.join(_THIS_DIR, "..", "data", "character_sheets"))

logins = {}
active_chars = {}

if os.path.exists(LOGIN_FILE):
    with open(LOGIN_FILE, encoding='utf-8') as f:
        logins = json.load(f)
    for user_key, name in logins.items():
        path = os.path.join(CHAR_DIR, f"{name.lower().replace(' ', '_')}.json")
        if os.path.exists(path):
            try:
                char = Character.from_json(path)
                active_chars[user_key] = char
            except Exception:
                pass

class UserCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="login")
    async def login(self, ctx, *, target_character: str = None):
        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        if not target_character:
            return await ctx.send(HELP_LOGIN)

        if username in active_chars:
            char = active_chars[username]
            return await ctx.send(f"Already logged in as **{char.name}**. Use `!logout` first.")

        # Debug info so we can see exactly where it's looking
        debug = f"Searching in: `{CHAR_DIR}`\n"
        if not os.path.isdir(CHAR_DIR):
            debug += "Directory does not exist!"
            return await ctx.send(debug)

        all_json = [f for f in os.listdir(CHAR_DIR) if f.lower().endswith(".json")]
        debug += f"JSON files found: {all_json or '(none)'}\n"

        # Normalize both sides (spaces ↔ underscores, case)
        def norm(s: str) -> str:
            return s.lower().replace(" ", "_").replace("-", "_").strip()

        query = norm(target_character)
        matches = [f for f in all_json if query in norm(f[:-5])]

        debug += f"Normalized query: `{query}`\n"
        debug += f"Matches: {matches or '(none)'}"

        if not matches:
            return await ctx.send(debug)

        if len(matches) > 1:
            options = ", ".join(m[:-5] for m in matches)
            return await ctx.send(debug + f"\nMultiple matches: {options}. Be more specific.")

        filename = matches[0]
        path = os.path.join(CHAR_DIR, filename)
        try:
            char = Character.from_json(path)
        except Exception as e:
            return await ctx.send(debug + f"\nFailed to load: {e}")

        active_chars[username] = char
        logins[username] = char.name
        os.makedirs(os.path.dirname(LOGIN_FILE), exist_ok=True)
        with open(LOGIN_FILE, "w", encoding="utf-8") as f:
            json.dump(logins, f, indent=2)

        classes = ", ".join(f"{c} {lvl}" for c, lvl in char.classes.items()) or "None"
        await ctx.send(f"Successfully logged in as **{char.name}** ({classes}).\n\n{debug}")

    @commands.command(name="logout")
    async def logout(self, ctx):
        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.pop(username, None)
        if char:
            logins.pop(username, None)
            os.makedirs(os.path.dirname(LOGIN_FILE), exist_ok=True)
            with open(LOGIN_FILE, "w", encoding="utf-8") as f:
                json.dump(logins, f, indent=2)
            return await ctx.send(f"Logged out of **{char.name}**.")
        await ctx.send("You're not logged in!")

async def setup(bot):
    await bot.add_cog(UserCog(bot))