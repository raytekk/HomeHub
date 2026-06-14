import logging

from discord.ext import commands

from bot.config import Settings
from bot.services.wol import load_machines, send_magic_packet


logger = logging.getLogger(__name__)


class WolCog(commands.Cog):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @commands.command(name="wol")
    async def wake_on_lan(self, ctx: commands.Context, machine_name: str | None = None) -> None:
        if ctx.guild is None or ctx.guild.id != self.settings.guild_id:
            return

        if ctx.channel.id != self.settings.wol_channel_id:
            return

        if ctx.author.id not in self.settings.allowed_user_ids:
            logger.warning(
                "Unauthorized WOL command author_id=%s author=%s channel_id=%s",
                ctx.author.id,
                ctx.author,
                ctx.channel.id,
            )
            await ctx.reply("Refuse : ton utilisateur Discord n'est pas autorise pour HomeHub.")
            return

        if not machine_name:
            await ctx.reply("Utilisation : `!wol pc-romain`")
            return

        machines = load_machines(self.settings.wol_machines_file)
        machine = machines.get(machine_name.lower())

        if machine is None:
            await ctx.reply(f"Machine inconnue : `{machine_name}`.")
            return

        if not machine.enabled:
            await ctx.reply(f"Machine `{machine.name}` desactivee dans la configuration.")
            return

        if not machine.mac_address:
            await ctx.reply(f"Adresse MAC manquante pour `{machine.name}`.")
            return

        if machine.allowed_discord_user_ids and ctx.author.id not in machine.allowed_discord_user_ids:
            logger.warning(
                "WOL machine permission denied author_id=%s author=%s machine=%s",
                ctx.author.id,
                ctx.author,
                machine.name,
            )
            await ctx.reply(f"Tu n'es pas autorise a demarrer `{machine.name}`.")
            return

        try:
            send_magic_packet(machine)
        except ValueError:
            logger.exception("Invalid WOL MAC address machine=%s", machine.name)
            await ctx.reply(f"Adresse MAC invalide pour `{machine.name}`.")
            return
        except OSError:
            logger.exception("WOL packet send failed machine=%s", machine.name)
            await ctx.reply(f"Impossible d'envoyer le paquet Wake on LAN pour `{machine.name}`.")
            return

        logger.info(
            "WOL packet sent author_id=%s author=%s machine=%s broadcast=%s port=%s",
            ctx.author.id,
            ctx.author,
            machine.name,
            machine.broadcast_address,
            machine.port,
        )
        await ctx.reply(f"Paquet Wake on LAN envoye pour `{machine.name}`.")
