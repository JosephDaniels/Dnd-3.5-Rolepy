import discord
from discord.ext import commands
import json
import os
from commands.user_commands import active_chars, CHAR_DIR
from character.character import Character

pending_edits = {}  # request_id -> dict
next_id = 1

class EditCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="edit")
    async def edit(self, ctx, action: str = None, *, rest: str = None):
        if action != "request" or not rest:
            return await ctx.send("Usage: `!edit request <field> <new value>`\nExample: `!edit request description New description here`")

        username = f"{ctx.author.name}#{ctx.author.discriminator}"
        char = active_chars.get(username)
        if not char:
            return await ctx.send("You're not logged in.")

        # Split field from value
        parts = rest.split(maxsplit=1)
        if len(parts) < 2:
            return await ctx.send("You need both a field and a new value.")

        field, new_value = parts[0], parts[1].strip()

        global next_id
        req_id = next_id
        next_id += 1

        pending_edits[req_id] = {
            "username": username,
            "char_name": char.name,
            "field": field,
            "new_value": new_value,
            "requester": ctx.author.mention,
        }

        await ctx.send(
            f"**Edit Request #{req_id}** from {ctx.author.mention}\n"
            f"Character: **{char.name}**\n"
            f"Field: `{field}`\n"
            f"New value: {new_value}\n\n"
            f"DM can `!approve {req_id}` or `!deny {req_id}`"
        )

    @commands.command(name="approve")
    @commands.is_owner()
    async def approve(self, ctx, req_id: int):
        req = pending_edits.pop(req_id, None)
        if not req:
            return await ctx.send("No pending request with that ID.")

        username = req["username"]
        char = active_chars.get(username)
        if not char:
            return await ctx.send("Character is no longer loaded.")

        field = req["field"]
        new_value = req["new_value"]

        # Simple field setter (supports one level of nesting with .)
        try:
            if "." in field:
                parent, child = field.split(".", 1)
                obj = getattr(char, parent)
                # Try to convert numbers
                if new_value.isdigit():
                    new_value = int(new_value)
                elif new_value.replace(".", "", 1).isdigit():
                    new_value = float(new_value)
                setattr(obj, child, new_value)
            else:
                if new_value.isdigit():
                    new_value = int(new_value)
                elif new_value.replace(".", "", 1).isdigit():
                    new_value = float(new_value)
                setattr(char, field, new_value)

            # Save
            char.save_to_json()
            await ctx.send(f"✅ Approved request #{req_id}. Updated `{field}` for **{char.name}**.")
        except Exception as e:
            await ctx.send(f"❌ Failed to apply change: {e}")

    @commands.command(name="deny")
    @commands.is_owner()
    async def deny(self, ctx, req_id: int):
        req = pending_edits.pop(req_id, None)
        if not req:
            return await ctx.send("No pending request with that ID.")
        await ctx.send(f"❌ Denied request #{req_id} from {req['requester']}.")

async def setup(bot):
    await bot.add_cog(EditCommands(bot))