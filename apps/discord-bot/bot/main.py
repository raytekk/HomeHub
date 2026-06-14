import asyncio
import logging
from logging.handlers import RotatingFileHandler

import discord
from discord.ext import commands

from bot.cogs.file_deposit import FileDepositCog
from bot.cogs.wol import WolCog
from bot.config import load_settings


LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s - %(message)s"


def configure_logging(log_file) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(LOG_FORMAT))

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=2 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


async def run_bot() -> None:
    settings = load_settings()
    configure_logging(settings.discord_bot_log_file)

    intents = discord.Intents.default()
    intents.message_content = True

    bot = commands.Bot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready() -> None:
        logging.info("HomeHub Discord bot connected as %s", bot.user)
        logging.info("File deposit channel ID: %s", settings.file_deposit_channel_id)
        logging.info("WOL channel ID: %s", settings.wol_channel_id)
        logging.info("Inbox directory: %s", settings.discord_inbox_dir)
        logging.info("Log file: %s", settings.discord_bot_log_file)

    await bot.add_cog(FileDepositCog(settings))
    await bot.add_cog(WolCog(settings))
    await bot.start(settings.discord_token)


def main() -> None:
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
