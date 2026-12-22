import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, AsyncMock, Mock
import main
import JXE_XT as xt
from bot_config import TRACK


class Offline(unittest.IsolatedAsyncioTestCase):
    def test_config(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "accounts.txt"
            path.write_text("# comment\n123:pass:word\n", encoding="utf-8-sig")
            with patch("bot_config.ROOT", path.parent), patch.object(xt, "ROOT", path.parent):
                self.assertEqual(xt.load_account(), (123, "pass:word"))
                self.assertEqual(main.AccountManager().bots[0].password, "pass:word")
                (path.parent / "account.json").write_text('{"uid":456,"password":"test"}')
                self.assertEqual(xt.load_account(), (456, "test"))

    async def test_audio(self):
        frames = await main.opus_frames_from_file(TRACK)
        self.assertGreater(len(frames), 50)
        self.assertEqual(frames, await xt.opus_frames_from_file(TRACK))
        print("Opus frames:", len(frames))

    async def test_reconnect(self):
        bot = main.BotInstance("1", "dummy")
        bot.login_and_connect = AsyncMock(side_effect=ConnectionError())
        await bot.start()
        self.assertIsNotNone(bot.reconnect_task)
        await bot.close()
        await asyncio.gather(bot.reconnect_task, return_exceptions=True)

    async def test_update_timeout(self):
        with patch.object(xt, "play_scraper", return_value={}), patch.object(xt.aiohttp, "ClientSession", side_effect=asyncio.TimeoutError):
            self.assertEqual(await xt.update(), (None,) * 8)

    async def test_join(self):
        bot = main.BotInstance("1", "dummy")
        bot.is_online = True
        bot.online_writer = Mock()
        bot.online_writer.is_closing.return_value = False
        bot.pgen = Mock()
        bot._subscribe_team_chat = AsyncMock()
        async def reply():
            for msg in ({2:1}, {5:{1:12345,17:"BD_5678"}}):
                payload = main.pb_encode(msg)
                bot.packet_queue.put_nowait(b'\x05'+len(payload).to_bytes(4,'big')+payload)
        bot.online_writer.drain = reply
        with patch.object(main, 'trigger_music_pipeline') as play:
            ok, msg = await bot.run_host_bot("123456", True)
            self.assertTrue(ok, msg)
            play.assert_called_once_with(bot, "BD_5678", 12345)

    def test_status(self):
        with patch.object(main, 'manager', main.AccountManager("missing.test")):
            client = main.app.test_client()
            self.assertEqual(client.get('/status').json['total'], 0)
            self.assertEqual(client.get('/join?tc=bad').status_code, 400)

    async def test_play_title_and_number(self):
        bot = main.BotInstance("1", "dummy")
        bot._send_chat_reply = AsyncMock()
        bot._download_and_play_youtube = AsyncMock()
        bot.temp_search_results = [{"title": "Earlier search"}]
        with patch("music_search._songs", return_value=[
            {"videoId":"firstSong01", "title":"On Top", "resultType":"song"},
            {"videoId":"otherSong02", "title":"Other", "resultType":"song"},
        ]) as launch:
            for cmd in ("/play on top", "/play 1", "/play"):
                packet = main.pb_encode({5:{1:12345,2:67890,3:1,4:cmd}})
                await bot._handle_chat_packet(packet)
                await bot._music_task
            launch.assert_called_once_with("on top")
            self.assertEqual(len(bot.music_playlist), 1)
            self.assertEqual(bot.temp_search_results, [{"title": "Earlier search"}])
            self.assertEqual(bot._download_and_play_youtube.await_count, 2)
            for call in bot._download_and_play_youtube.await_args_list:
                self.assertEqual(call.args[0], "https://www.youtube.com/watch?v=firstSong01")

    async def test_no_match(self):
        bot = main.BotInstance("1", "dummy")
        bot._send_chat_reply = AsyncMock()
        bot._download_and_play_youtube = AsyncMock()
        with patch("main.search_youtube", AsyncMock(return_value=[])):
            await bot._handle_chat_packet(main.pb_encode({5:{1:12345,4:"/play missing"}}))
            await bot._music_task
        self.assertIn("No song match", bot._send_chat_reply.await_args.args[-1])
        self.assertFalse(bot.music_playlist)
        bot._download_and_play_youtube.assert_not_called()

    async def test_alternative_launcher_play_title(self):
        reader, writer = Mock(), Mock()
        writer.drain = AsyncMock()
        reader.readexactly = AsyncMock(side_effect=[b'\x12\0\0\0\1', b'x', asyncio.CancelledError()])
        message = {5: {1: 12345, 2: 67890, 3: 1, 4: "/play on top"}}
        song = {"url": "test:first", "title": "On Top"}
        play = AsyncMock()
        with patch("asyncio.open_connection", AsyncMock(return_value=(reader, writer))), patch.multiple(
            xt, chat_writer=None, voice_udp=Mock(), music_playlist=[], _heartbeat=AsyncMock(),
            decode_packet=Mock(return_value=message), send_chat=Mock(), send_packet=AsyncMock(),
            search_youtube=AsyncMock(return_value=[song]), download_and_play_youtube=play
        ):
            with self.assertRaises(asyncio.CancelledError):
                await xt.tcp_chat("localhost", 1, b"", None, None, asyncio.Event())
            await asyncio.sleep(0)
            self.assertEqual(play.await_args.args[0], song["url"])
