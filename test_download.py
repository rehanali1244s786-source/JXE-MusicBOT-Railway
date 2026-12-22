"""Fake cookie data and simulated yt-dlp, with no network requests."""
import asyncio
from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

import music_search as music

URL = "https://www.youtube.com/watch?v=sampleID001"
FIXTURE = "# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tTEST\tmock-only\n"


class Downloads(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.source = self.folder / "private.txt"
        self.source.write_text(FIXTURE)
        env = patch.dict(os.environ, {"YT_COOKIES_FILE": str(self.source)})
        env.start()
        self.addCleanup(env.stop)

    async def test_default_off(self):
        os.environ.pop("YT_COOKIES_FILE")
        (self.folder / "track.media").write_bytes(b"test")
        with patch.object(music, "_run_yt", AsyncMock()) as run:
            await music.download_track(URL, self.folder)
            self.assertNotIn("--cookies", run.await_args.args)

    async def test_scoped_file(self):
        locations = []
        async def run(*args, timeout):
            jar = Path(args[args.index("--cookies")+1])
            self.assertNotEqual(jar, self.source)
            self.assertEqual(jar.stat().st_mode & 0o777, 0o600)
            self.assertEqual(jar.read_text(), FIXTURE)
            self.assertNotIn("mock-only", str(args))
            locations.append(jar)
            jar.write_text("updated temporary jar")
            (self.folder / "track.media").write_bytes(b"test")
        with patch.object(music, "_run_yt", run):
            await music.download_track(URL, self.folder)
        self.assertFalse(locations[0].exists())
        self.assertEqual(self.source.read_text(), FIXTURE)

    async def test_no_cookie_search(self):
        with patch.object(music,"_songs",return_value=[]), patch.object(
                music, "_run_yt", AsyncMock(return_value=b"")) as run:
            await music.search_youtube("Jackpot")
        self.assertNotIn("--cookies", run.await_args.args)

    async def test_reject_unrelated_data(self):
        with patch.object(music, "_run_yt", AsyncMock()) as run:
            for bad in ("bad format", "", FIXTURE.replace("youtube.com", "notyoutube.com")):
                self.source.write_text(bad)
                with self.assertRaises(music.CookieConfigError):
                    await music.download_track(URL, self.folder)
            self.source.unlink()
            with self.assertRaises(music.CookieConfigError):
                await music.download_track(URL, self.folder)
            with self.assertRaises(ValueError):
                await music.download_track("https://example.com/test", self.folder)
            run.assert_not_called()

    async def test_cancellation_cleans_files(self):
        locations = []
        async def run(*args, **kw):
            locations.append(Path(args[1]))
            raise asyncio.CancelledError
        with patch.object(music, "_run_yt", run), self.assertRaises(asyncio.CancelledError):
            await music.download_track(URL, self.folder)
        self.assertFalse(locations[0].exists())

    async def test_error_redaction(self):
        proc = AsyncMock()
        proc.returncode = 1
        proc.communicate.return_value = (b"", b"WARNING: No title found\nERROR: cookie mock-only invalid")
        output = io.StringIO()
        with patch("asyncio.create_subprocess_exec", AsyncMock(return_value=proc)), redirect_stdout(output):
            with self.assertRaises(OSError):
                await music.download_track(URL, self.folder)
        self.assertNotIn("mock-only", output.getvalue())
        self.assertIn("cookie file or session error", output.getvalue())
        self.assertEqual(music._error_category(b"WARNING: No title found\nERROR: Sign in required"), "sign-in requested")
