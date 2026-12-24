import os
import json
import discord
from discord.ext import commands
from TOKEN import DISCORD_BOT_TOKEN

from commands import user_commands, cheat_commands, dice_commands, inventory_commands, roleplay_commands, combat_commands, dm_commands, scene_commands
# from models.dungeon_master.AIDM import AIDM ## prolly dont use this cuz Tokens are expensive vro and im poor bih
from models.world.scene import Scene

LOGIN_FILE = "data/logged_in.json"
logins = {}
active_chars = {}

if os.path.exists(LOGIN_FILE):
    with open(LOGIN_FILE, 'r', encoding='utf-8') as f:
        logins = json.load(f)

class GameBot(commands.Bot):
    async def setup_hook(self):
        # self.dm = AIDM(debug=True)
        self.current_scene = None

        extensions = [
            "commands.user_commands",
            "commands.dm_commands",
            "commands.roleplay_commands",
            "commands.cheat_commands",
            "commands.inventory_commands",
            "commands.combat_commands",
            "commands.dice_commands",
            "commands.scene_commands",
            "commands.edit_commands",  # ← add this
        ]

        for ext in extensions:
            try:
                await self.load_extension(ext)
                print(f"✅ Loaded {ext}")
            except Exception as e:
                print(f"❌ Failed to load {ext}: {e}")

        print("✅ All command modules loaded.")

bot = GameBot(command_prefix="!", intents=discord.Intents.default().all())

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    content = message.content

    # Detect dice commands without a space
    if content.startswith("!roll"):

        # Only modify commands that don't already have a space
        if len(content) > 5 and content[5] != " ":

            # Insert a space after !roll
            message.content = "!roll " + content[5:]

    await bot.process_commands(message)

@bot.command(name="reload")
@commands.is_owner()
async def reload_cog(ctx, module: str):
    try:
        await bot.reload_extension(f"commands.{module}")
        await ctx.send(f"♻️ Reloaded `{module}`.")
    except Exception as e:
        await ctx.send(f"❌ Error reloading `{module}`: {e}")
        print(f"[Reload Error] Failed to reload {module}: {e}")

bot.run(DISCORD_BOT_TOKEN)
