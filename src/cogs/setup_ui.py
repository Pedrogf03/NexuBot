from typing import Optional
import discord
from discord import app_commands
from discord.ext import commands
from src.database import Database
from src.i18n import Translator

class ChannelConfigModal(discord.ui.Modal):
    def __init__(self, db: Database, channel: discord.abc.GuildChannel, lang: str):
        super().__init__(title=Translator.get(lang, "modal_title", name=channel.name)[:45])
        self.db = db
        self.channel = channel
        self.lang = lang

        self.list_id = discord.ui.TextInput(
            label=Translator.get(lang, "modal_list_label"),
            placeholder=Translator.get(lang, "modal_list_placeholder"),
            required=True
        )
        self.report_time = discord.ui.TextInput(
            label=Translator.get(lang, "modal_time_label"),
            placeholder=Translator.get(lang, "modal_time_placeholder"),
            min_length=5,
            max_length=5,
            required=True
        )
        self.add_item(self.list_id)
        self.add_item(self.report_time)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            parts = self.report_time.value.strip().split(":")
            if len(parts) != 2:
                raise ValueError
            h, m = int(parts[0]), int(parts[1])
            if not (0 <= h <= 23 and 0 <= m <= 59):
                raise ValueError
            formatted_time = f"{h:02d}:{m:02d}"
        except Exception:
            await interaction.response.send_message(
                Translator.get(self.lang, "error_invalid_time"),
                ephemeral=True
            )
            return

        await self.db.upsert_channel_config(
            channel_id=self.channel.id,
            guild_id=self.channel.guild.id,
            list_id=self.list_id.value.strip(),
            report_time=formatted_time
        )

        embed = discord.Embed(
            title=Translator.get(self.lang, "success_title"),
            description=Translator.get(self.lang, "success_desc", channel=self.channel.mention, time=formatted_time),
            color=discord.Color.green()
        )
        embed.set_footer(text=Translator.get(self.lang, "success_list_id", list_id=self.list_id.value.strip()))
        await interaction.response.send_message(embed=embed, ephemeral=True)

class ChannelSelect(discord.ui.ChannelSelect):
    def __init__(self, db: Database, lang: str):
        super().__init__(
            placeholder=Translator.get(lang, "setup_placeholder_channel"),
            channel_types=[discord.ChannelType.text]
        )
        self.db = db
        self.lang = lang

    async def callback(self, interaction: discord.Interaction):
        selected_channel = self.values[0]
        channel = interaction.guild.get_channel(selected_channel.id)
        if not channel:
            await interaction.response.send_message(
                Translator.get(self.lang, "error_channel_not_found"),
                ephemeral=True
            )
            return

        modal = ChannelConfigModal(self.db, channel, self.lang)
        await interaction.response.send_modal(modal)

class ChannelSelectView(discord.ui.View):
    def __init__(self, db: Database, lang: str, guild_id: int):
        super().__init__(timeout=180)
        self.db = db
        self.lang = lang
        self.guild_id = guild_id
        self.add_item(ChannelSelect(db, lang))

    @discord.ui.button(label="⚙️ Global Settings", style=discord.ButtonStyle.secondary, row=1)
    async def edit_global_settings(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title=Translator.get(self.lang, "setup_global_title"),
            description=Translator.get(self.lang, "setup_global_desc"),
            color=discord.Color.gold()
        )
        await interaction.response.edit_message(
            embed=embed,
            view=GuildSettingsView(self.db, self.lang)
        )

    @discord.ui.button(label="❌ Close", style=discord.ButtonStyle.danger, row=1)
    async def close_menu(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content="Menu cerrado.", view=None, embed=None)

class GuildSettingsView(discord.ui.View):
    def __init__(self, db: Database, lang_code: str):
        super().__init__(timeout=180)
        self.db = db
        self.selected_lang = lang_code
        self.selected_tz: Optional[str] = None

        self.lang_select = discord.ui.Select(
            placeholder=Translator.get(lang_code, "setup_placeholder_lang"),
            options=[
                discord.SelectOption(label="Español", value="es-ES", emoji="🇪🇸"),
                discord.SelectOption(label="English", value="en-US", emoji="🇺🇸")
            ],
            row=0
        )
        self.lang_select.callback = self.on_lang_select
        self.add_item(self.lang_select)

        common_timezones = [
            "Europe/Madrid", "Europe/London", "Europe/Paris", "Europe/Berlin",
            "America/New_York", "America/Mexico_City", "America/Bogota",
            "America/Argentina/Buenos_Aires", "America/Santiago",
            "Asia/Tokyo", "UTC"
        ]
        self.tz_select = discord.ui.Select(
            placeholder=Translator.get(lang_code, "setup_placeholder_tz"),
            options=[discord.SelectOption(label=tz, value=tz) for tz in common_timezones],
            row=1
        )
        self.tz_select.callback = self.on_tz_select
        self.add_item(self.tz_select)

    async def on_lang_select(self, interaction: discord.Interaction):
        self.selected_lang = self.lang_select.values[0]
        for option in self.lang_select.options:
            if option.value == self.selected_lang:
                self.lang_select.placeholder = option.label
                break
        await interaction.response.edit_message(view=self)

    async def on_tz_select(self, interaction: discord.Interaction):
        self.selected_tz = self.tz_select.values[0]
        for option in self.tz_select.options:
            if option.value == self.selected_tz:
                self.tz_select.placeholder = option.label
                break
        await interaction.response.edit_message(view=self)

    @discord.ui.button(label="Save & Continue", style=discord.ButtonStyle.primary, row=2)
    async def save_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.selected_tz:
            await interaction.response.send_message(
                Translator.get(self.selected_lang, "setup_error_no_tz"),
                ephemeral=True
            )
            return

        await self.db.upsert_guild_settings(interaction.guild_id, self.selected_tz, self.selected_lang)

        embed = discord.Embed(
            title=Translator.get(self.selected_lang, "setup_menu_title"),
            description=Translator.get(self.selected_lang, "setup_saved_global"),
            color=discord.Color.blue()
        )
        embed.set_footer(text=Translator.get(self.selected_lang, "setup_menu_footer"))

        await interaction.response.edit_message(
            embed=embed,
            view=ChannelSelectView(self.db, self.selected_lang, interaction.guild_id)
        )
        self.stop()

class SetupCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db: Database = getattr(bot, "db", Database())

    @app_commands.command(name="setup", description="Configura el bot (Idioma, Zona Horaria y Canales)")
    @app_commands.default_permissions(administrator=True)
    async def setup(self, interaction: discord.Interaction):
        if not interaction.guild_id:
            await interaction.response.send_message("Este comando solo puede ejecutarse en un servidor.", ephemeral=True)
            return

        guild_settings = await self.db.get_guild_settings(interaction.guild_id)
        ui_lang = guild_settings["language"] if guild_settings else "en-US"

        if not guild_settings:
            embed = discord.Embed(
                title=Translator.get(ui_lang, "setup_global_title"),
                description=Translator.get(ui_lang, "setup_global_desc"),
                color=discord.Color.gold()
            )
            await interaction.response.send_message(
                embed=embed,
                view=GuildSettingsView(self.db, ui_lang),
                ephemeral=True
            )
        else:
            configs = await self.db.get_guild_channels(interaction.guild_id)
            embed = discord.Embed(
                title=Translator.get(ui_lang, "setup_menu_title"),
                color=discord.Color.blue()
            )

            desc = f"🌍 **{guild_settings['language']}** | 🕒 **{guild_settings['timezone']}**\n\n"
            if configs:
                desc += Translator.get(ui_lang, "setup_active_channels")
                for cfg in configs:
                    ch = interaction.guild.get_channel(cfg["channel_id"])
                    ch_name = ch.mention if ch else Translator.get(ui_lang, "setup_channel_deleted", id=cfg["channel_id"])
                    desc += f"• {ch_name} | ⏰ {cfg['report_time']} | 📋 {cfg['tmdb_list_id']}\n"
            else:
                desc += Translator.get(ui_lang, "setup_no_configs")

            embed.description = desc
            embed.set_footer(text=Translator.get(ui_lang, "setup_menu_footer"))

            await interaction.response.send_message(
                embed=embed,
                view=ChannelSelectView(self.db, ui_lang, interaction.guild_id),
                ephemeral=True
            )

async def setup(bot: commands.Bot):
    await bot.add_cog(SetupCog(bot))