
import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

import yt_dlp


@dataclass
class VideoMetadata:
    downloaded_file: str
    title: str
    description: Optional[None] = None


class Handler(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        ...  # pragma: no cover

    @abstractmethod
    def matches(self, url: str) -> bool:
        ...  # pragma: no cover

    @abstractmethod
    def download_original_video(self, url: str) -> VideoMetadata:
        ...  # pragma: no cover


class YoutubeDlpHandler(Handler):

    async def do_download_original_video(self, url: str) -> VideoMetadata:
        ydl_opts = {
            # 'format': 'best',
            'outtmpl': f'downloads/{self.name}/%(id)s/video.%(ext)s',
            'quiet': False,
            'no_warnings': False,
            'verbose': True,
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            base_filename = filename.rsplit('.', 1)[0] + '.mp4'

            metadata = {
                'id': info.get('id'),
                'url': url,
                'title': info.get('alt_title') or info.get('title'),
                'description': info.get('description'),
                'uploader': info.get('uploader'),
                'uploader_url': info.get('uploader_url'),
                'upload_date': info.get('upload_date'),
                'duration': info.get('duration'),
                'view_count': info.get('view_count'),
                'like_count': info.get('like_count'),
                'thumbnail': info.get('thumbnail'),
                'webpage_url': info.get('webpage_url'),
            }
            metadata_path = base_filename.rsplit('.', 1)[0] + '.metadata.json'
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)

            return VideoMetadata(
                downloaded_file=base_filename,
                title=info.get("alt_title") or info.get('title') or 'Unknown Title',
                description=info.get('description'),
            )


class TwitterHandler(YoutubeDlpHandler):

    PATTERN = re.compile(r'https?://(?:www\.)?(twitter\.com|x\.com)/\S+')

    name = 'twitter'

    def matches(self, message_content: str) -> bool:
        return self.PATTERN.search(message_content) is not None

    async def download_original_video(self, message_content: str) -> VideoMetadata:
        match = self.PATTERN.search(message_content)
        assert match is not None

        url = match.group(0)

        return await self.do_download_original_video(url)


class RedditHandler(YoutubeDlpHandler):

    PATTERN = re.compile(r'https?://(?:www\.)?reddit\.com/\S+')

    name = 'reddit'

    def matches(self, message_content: str) -> bool:
        return self.PATTERN.search(message_content) is not None

    async def download_original_video(self, message_content: str) -> VideoMetadata:
        match = self.PATTERN.search(message_content)
        assert match is not None

        url = match.group(0)

        return await self.do_download_original_video(url)


class InstagramHandler(YoutubeDlpHandler):

    PATTERN = re.compile(r'https?://(?:www\.)?instagram\.com/reel/\S+')

    name = 'instagram'

    def matches(self, message_content: str) -> bool:
        return self.PATTERN.search(message_content) is not None

    async def download_original_video(self, message_content: str) -> VideoMetadata:
        match = self.PATTERN.search(message_content)
        assert match is not None

        url = match.group(0)

        return await self.do_download_original_video(url)


HANDLERS: List[Handler] = [
    TwitterHandler(),
    RedditHandler(),
    InstagramHandler(),
]
