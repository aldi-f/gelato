import logging
import tempfile

from yt_dlp import YoutubeDL
from websites.base import Base

logger = logging.getLogger(__name__)


class TikTok(Base):
    yt_params: dict = {
        "format": "best",
        "quiet": False,
        "no_warnings": True,
        "geo_bypass": True,
        "overwrites": True,
        "playlist_items": "1",
        "format_sort": ["size:9.5M"],
    }

    @property
    def content_length_before(self) -> int:
        with YoutubeDL(self.yt_params) as ydl:
            info = ydl.extract_info(self.download_url["video"], download=False) or {}

        if "entries" in info:
            info = info["entries"][0]

        size = info.get("filesize", 0) or info.get("filesize_approx", 0)
        if not size:
            size = (info.get("tbr", 0) * info.get("duration", 0)) / 8

        return int(size)

    @property
    def title(self) -> str:
        """
        Title of the video
        """
        with YoutubeDL(self.yt_params) as ydl:
            info = ydl.extract_info(self.download_url["video"], download=False) or {}

        if info.get("entries", []):
            text = info["entries"][0].get("title", "")
        else:
            text = info.get("title", "")

        return "\n`" + text + "`"

    def download_video(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as temp_file:
            output_name = temp_file.name
            self.output_path.append(output_name)

        self.yt_params["outtmpl"] = output_name

        # download video
        with YoutubeDL(self.yt_params) as ydl:
            ydl.download([self.download_url["video"]])
