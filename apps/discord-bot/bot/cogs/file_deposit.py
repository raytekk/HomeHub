import logging

import discord
from discord.ext import commands

from bot.config import Settings
from bot.services.storage import build_stored_path, get_extension, save_attachment


logger = logging.getLogger(__name__)


class FileDepositCog(commands.Cog):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return

        if message.guild is None or message.guild.id != self.settings.guild_id:
            return

        if message.channel.id != self.settings.file_deposit_channel_id:
            return

        if message.author.id not in self.settings.allowed_user_ids:
            logger.warning(
                "Unauthorized file deposit attempt author_id=%s author=%s channel_id=%s",
                message.author.id,
                message.author,
                message.channel.id,
            )
            await message.reply("Refuse : ton utilisateur Discord n'est pas autorise pour HomeHub.")
            return

        if not message.attachments:
            logger.info(
                "File deposit message without attachment author_id=%s author=%s",
                message.author.id,
                message.author,
            )
            await message.reply("Ajoute une piece jointe dans ce salon pour la stocker sur HomeHub.")
            return

        saved_files: list[str] = []
        refused_files: list[str] = []

        for attachment in message.attachments:
            reason = self._validate_attachment(attachment)
            if reason:
                logger.warning(
                    "Attachment refused author_id=%s author=%s filename=%s size=%s reason=%s",
                    message.author.id,
                    message.author,
                    attachment.filename,
                    attachment.size,
                    reason,
                )
                refused_files.append(f"{attachment.filename} ({reason})")
                continue

            destination = build_stored_path(
                self.settings.discord_inbox_dir,
                attachment.filename,
            )
            await save_attachment(attachment, destination)
            logger.info(
                "Attachment saved author_id=%s author=%s filename=%s size=%s destination=%s",
                message.author.id,
                message.author,
                attachment.filename,
                attachment.size,
                destination,
            )
            saved_files.append(destination.name)

        response_parts: list[str] = []

        if saved_files:
            response_parts.append("Fichier(s) enregistre(s) :")
            response_parts.extend(f"- `{name}`" for name in saved_files)

        if refused_files:
            response_parts.append("Fichier(s) refuse(s) :")
            response_parts.extend(f"- `{name}`" for name in refused_files)

        await message.reply("\n".join(response_parts))

    def _validate_attachment(self, attachment: discord.Attachment) -> str | None:
        if attachment.size > self.settings.max_discord_file_size_bytes:
            return f"taille max {self.settings.max_discord_file_size_mb} Mo"

        extension = get_extension(attachment.filename)
        if not extension:
            return "extension manquante"

        if extension not in self.settings.allowed_discord_extensions:
            return f"extension .{extension} non autorisee"

        return None
