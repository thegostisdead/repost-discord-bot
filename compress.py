import asyncio
import logging
import os
import subprocess

logger = logging.getLogger(__name__)


def _probe_video_duration(
    *,
    input_file: str,
) -> float:
    try:
        result = subprocess.run(
            [
                'ffprobe',
                '-v', 'error',
                '-show_entries',
                'format=duration',
                '-of',
                'default=noprint_wrappers=1:nokey=1',
                input_file,
            ],
            capture_output=True,
            text=True,
        )

        return float(result.stdout.strip())
    except Exception as exception:
        logger.error(f"compression failed: count not probe duration: {exception}", exc_info=exception)
        return None


async def compress_video(
    *,
    input_file: str,
    target_size_mb: int,
):
    output_file = input_file.rsplit('.', 1)[0] + '.compressed.mp4'
    if os.path.exists(output_file):
        return output_file

    duration = _probe_video_duration(input_file=input_file)
    if duration is None:
        return None

    # target size in kilobits / duration - 10% for audio
    target_bitrate_kb = int((target_size_mb * 8 * 1024) / duration * 0.9)

    logger.info(f"compressing video - input_file={input_file} target_size_mb={target_size_mb} target_bitrate_kb={target_bitrate_kb}")

    try:
        process = await asyncio.create_subprocess_exec(
            *[
                'ffmpeg', '-i', input_file,
                '-b:v', f'{target_bitrate_kb}k',
                '-maxrate', f'{target_bitrate_kb}k',
                '-bufsize', f'{target_bitrate_kb * 2}k',
                '-b:a', '128k',
                '-y',  # overwrite
                output_file,
            ],
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        await process.communicate()

        logger.info(f"compressed video - input_file={input_file} new_size_mb={os.path.getsize(output_file) / 1024 / 1024}")

        return output_file
    except Exception as exception:
        logger.error(f"compression failed: could not compress: {exception}", exc_info=exception)
        return None
