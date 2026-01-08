import os
import json
import discord
from discord.ext import commands
import openai

scene_registry = {}
scene_descriptions = {}
scene_backgrounds = {}
scene_maps = {}

class SceneCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='set_scene')
    async def set_scene_command(self, ctx, *, scene_name: str):
        scene_registry[ctx.guild.id] = scene_name
        await ctx.send(f"📍 Scene set to **{scene_name}**.")

    @commands.command(name='describe')
    async def describe_scene_command(self, ctx, *, description: str):
        async with ctx.typing():
            if ctx.guild.id not in scene_registry:
                await ctx.send("❌ No scene set. Use `!setscene <name>` first.")
                return
            scene_descriptions[ctx.guild.id] = description
            await ctx.send(f"📝 Description for **{scene_registry[ctx.guild.id]}** updated.")

    @commands.command(name='scene')
    async def show_scene(self, ctx):
        async with ctx.typing():
            scene = scene_registry.get(ctx.guild.id)
            if not scene:
                await ctx.send("❌ No scene set. Use `!setscene <name>` to set one.")
                return
            desc = scene_descriptions.get(ctx.guild.id, "(no description)")
            embed = discord.Embed(title=scene, description=desc, color=0x7289da)
            await ctx.send(embed=embed)

    @commands.command(name='save_scene')
    async def save_scene(self, ctx):
        async with ctx.typing():
            scene = scene_registry.get(ctx.guild.id)
            if not scene:
                await ctx.send("❌ No scene to save.")
                return

            desc = scene_descriptions.get(ctx.guild.id, "")
            bg = scene_backgrounds.get(ctx.guild.id, "")
            mp = scene_maps.get(ctx.guild.id, "")

            preview_lines = [
                f"**Scene:** {scene}",
                f"**Description:** {desc or '(no description)'}"
            ]
            if bg:
                preview_lines.append(f"**Background:** {bg}")
            if mp:
                preview_lines.append(f"**Map:** {mp}")

            await ctx.send("📝 Saving the following scene:")
            await ctx.send("\n".join(preview_lines))

            filename = scene.lower().replace(" ", "_") + ".json"
            base_dir = os.path.dirname(os.path.abspath(__file__))
            scene_dir = os.path.normpath(os.path.join(base_dir, "..", "data", "scenes"))
            os.makedirs(scene_dir, exist_ok=True)
            path = os.path.join(scene_dir, filename)

            try:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump({
                        "scene": scene,
                        "description": desc,

                    }, f, indent=2)
                await ctx.send(f"📂 Scene **{scene}** saved to `{os.path.normpath(os.path.abspath(path))}`.")
            except Exception as e:
                await ctx.send(f"❌ Error saving scene: {e}")

    @commands.command(name='load_scene')
    async def load_scene(self, ctx, *, scene_name: str):
        async with ctx.typing():
            filename = scene_name.lower().replace(" ", "_") + ".json"
            path = os.path.join("../data/scenes", filename)
            if not os.path.exists(path):
                await ctx.send("❌ Scene file not found.")
                return
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    scene_registry[ctx.guild.id] = data.get("scene", scene_name)
                    scene_descriptions[ctx.guild.id] = data.get("description", "")
                    scene_backgrounds[ctx.guild.id] = data.get("background", "")
                    scene_maps[ctx.guild.id] = data.get("map", "")
                await ctx.send(f"📂 Scene **{scene_registry[ctx.guild.id]}** loaded from `{os.path.normpath(os.path.abspath(path))}`.")
            except Exception as e:
                await ctx.send(f"❌ Error loading scene: {e}")

    @commands.command(name='scene_generate')
    async def generate_scene(self, ctx):
        guild_id = ctx.guild.id
        await ctx.send("🧠 AIDM is thinking...")
        async with ctx.typing():
            try:
                client = openai.OpenAI()
                title_prompt = "Give a short, evocative name (1-5 words) for a dark fantasy location, like 'Just a human tavern' or 'Haunted Hollowgrave Cathedral'. Return only the name."
                title_response = client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a fantasy RPG naming AI."},
                        {"role": "user", "content": title_prompt}
                    ],
                    max_tokens=20,
                    temperature=0.8
                )
                new_scene_name = title_response.choices[0].message.content.strip()
                scene_registry[guild_id] = new_scene_name

                prompt = f"Describe a vivid, immersive fantasy scene that could logically occur near or within a {new_scene_name}. Include evocative sensory details, and assume this is a scene transition in a dark fantasy setting."
                response = client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a scene-describing AI for a fantasy RPG."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=300,
                    temperature=0.9
                )
                generated = response.choices[0].message.content.strip()
                scene_descriptions[guild_id] = generated
                await ctx.send(f"📍 Scene set to **{new_scene_name}**.")
                await ctx.send(f"🎭 Scene transition:\n{generated}")
            except Exception as e:
                await ctx.send(f"❌ Error generating scene: {e}")

async def setup(bot):
    await bot.add_cog(SceneCommands(bot))
