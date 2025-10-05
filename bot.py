import asyncio
import logging
import os

import discord
from discord.ext import commands

from compress import compress_video
from constants import (DISCORD_CHANNEL_IDS, DISCORD_TOKEN, MAX_FILE_SIZE_BYTES,
                       MAX_FILE_SIZE_MB)
from handlers import HANDLERS

logger = logging.getLogger(__name__)

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)


@bot.event
async def on_ready():
    print(f'{bot.user} is now running!')

    os.makedirs('downloads', exist_ok=True)

    for handler in HANDLERS:
        os.makedirs(f'downloads/{handler.name}', exist_ok=True)
        logger.info(f"handler ready - name={handler.name}")


@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if message.channel.id not in DISCORD_CHANNEL_IDS:
        return

    for handler in HANDLERS:
        if handler.matches(message.content):
            break
    else:
        return  # no handler

    async with message.channel.typing():
        video_metadata = await handler.download_original_video(message.content)

        downloaded_file = video_metadata.downloaded_file
        if not os.path.exists(downloaded_file):
            await message.channel.send(
                f"-# Could not download media from {handler.name} link",
                reference=message,
            )
            return

        file_size = os.path.getsize(downloaded_file)
        if file_size >= MAX_FILE_SIZE_BYTES:
            downloaded_file = await compress_video(
                input_file=downloaded_file,
                target_size_mb=MAX_FILE_SIZE_MB,
            )

        if downloaded_file is None:
            await message.channel.send(
                f"-# -# File too large to upload ({file_size / 1024 / 1024:.1f}MB)",
                reference=message,
            )
            return

        new_message = await message.channel.send(
            f"## {video_metadata.title}\n\n{video_metadata.description or ''}",
            file=discord.File(downloaded_file),
            reference=message,
        )

        await message.edit(suppress=True)
        await new_message.edit(suppress=True)

        await asyncio.gather(
            message.edit(suppress=True),
            new_message.edit(suppress=True)
        )

    await bot.process_commands(message)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    bot.run(DISCORD_TOKEN)
