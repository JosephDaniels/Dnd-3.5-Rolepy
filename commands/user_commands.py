import os
import json
from discord.ext import commands
from character.character import Character

HELP_LOGIN = "Usage: !login <character_name>"
LOGIN_FILE = "../data/logged_in.json"
CHAR_DIR = "data/character_sheets"
logins = {}
active_chars = {}

if os.path.exists(LOGIN_FILE):
    with open(LOGIN_FILE, encoding='utf-8') as f:
        logins = json.load(f)
    for user_key, name in logins.items():
        path = os.path.join(CHAR_DIR, f"{name.lower()}.json")
        if os.path.exists(path):
            char = Character.from_json(path)
            active_chars[user_key] = char

class UserCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="login")
    async def login(self, ctx, *, target_character: str = None):
        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        if not target_character:
            return await ctx.send(HELP_LOGIN)
        if username in active_chars:
            return
        if not os.path.isdir(CHAR_DIR):
            os.makedirs(CHAR_DIR, exist_ok=True)
        matches = [f for f in os.listdir(CHAR_DIR)
                   if target_character.lower() in f.lower() and f.lower().endswith('.json')]
        if not matches:
            return await ctx.send(f"Character '{target_character}' not found.")
        if len(matches) > 1:
            options = ', '.join(m[:-5] for m in matches)
            return await ctx.send(f"Multiple matches found: {options}. Please specify more precisely.")
        filename = matches[0]
        path = os.path.join(CHAR_DIR, filename)
        char = Character.from_json(path)
        active_chars[username] = char
        logins[username] = char.name
        os.makedirs(os.path.dirname(LOGIN_FILE) or '.', exist_ok=True)
        with open(LOGIN_FILE, 'w', encoding='utf-8') as f:
            json.dump(logins, f)
        await ctx.send(f"Successfully logged in as **{char.name}**.")

    @commands.command(name="logout")
    async def logout(self, ctx):
        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.pop(username, None)
        if char:
            logins.pop(username, None)
            with open(LOGIN_FILE, 'w', encoding='utf-8') as f:
                json.dump(logins, f)
            return await ctx.send(f"{username}, your character {char.name} has been logged out and saved.")
        await ctx.send("You're not logged in!")

async def setup(bot):
    await bot.add_cog(UserCog(bot))
