"""No real game accounts or network services are needed for these regressions."""
import asyncio
from contextlib import AsyncExitStack
import ctypes
import ctypes.util
import json
import struct
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import main
import music_search as music


def song(title, artist="Artist", vid="sampleID001"):
    return dict(resultType="song", title=title, videoId=vid, artists=[{"name": artist}], duration="3:10")


class Search(unittest.IsolatedAsyncioTestCase):
    async def test_catalogue(self):
        with patch("music_search.YTMusic") as api:
            api.return_value.search.return_value = [
                song("Jackpot Remix", vid="sampleID002"), song("Jackpot"),
                song("Jackpot", "Casino Slots", "sampleID003")]
            hits = await music.search_youtube("Jackpot", 1)
            api.return_value.search.assert_called_once_with("Jackpot", filter="songs", limit=10)
            self.assertEqual(hits[0]["title"], "Jackpot - Artist")

    async def test_no_gambling_fallback(self):
        rows = [
            dict(id="example0001", title="EPIC 17-MINUTE BONUS →", channel="Jackpot Slots", duration=1020),
            dict(id="example0002", title="Jackpot spin official audio", duration=90),
            dict(id="example0003", title="Jackpot", channel="Casino Music", duration=190),
            dict(id="example0004", title="Unrelated official song", duration=190),
            dict(id="example0005", title="Jackpot", channel="Random channel", duration=260),
            dict(id="example0006", title="Jackpot official audio", duration=190, is_live=True),
        ]
        self.assertEqual(music.rank_songs("Jackpot", rows, catalog=False), [])
        rows.append(dict(id="example0007", title="Jackpot (Official Audio)", duration=215))
        data = b"\n".join(json.dumps(d).encode() for d in rows)
        with patch("music_search._songs", side_effect=TimeoutError), patch(
                "music_search._run_yt", AsyncMock(return_value=data)):
            hits = await music.search_youtube("Jackpot")
            self.assertEqual([hit["id"] for hit in hits], ["example0007"])

    def test_artist_and_numeric_titles(self):
        self.assertEqual(music.rank_songs("On Top Karan Aujla", [song("On Top", "Another")], catalog=True), [])
        for query, title, artist in [("On Top Karan Aujla", "On Top", "Karan Aujla"),
                                     ("Low fade", "LOW FADE", "Karan Aujla"),
                                     ("295", "295", "Sidhu Moose Wala")]:
            self.assertTrue(music.rank_songs(query, [song(title, artist)], catalog=True))


class Playback(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.bot = main.BotInstance("1", "dummy")
        self.bot.account_uid = 1
        self.bot.current_room_id = "BD_123"
        self.bot.room_mode = "raw"
        self.bot.current_squad_id = 2
        self.bot._send_chat_reply = AsyncMock()
        self.addAsyncCleanup(self.bot.close)

    async def cmd(self, message, wait=True):
        await self.bot._handle_chat_packet(main.pb_encode({5:{1:2, 2:3, 3:1, 4:message}}))
        task = self.bot._search_task if message.startswith("/search ") else self.bot._music_task
        if wait and task and not task.cancelled():
            await task

    def messages(self):
        return " ".join(c.args[-1] for c in self.bot._send_chat_reply.await_args_list)

    async def test_play_295(self):
        self.bot.music_playlist = [{"title":"Existing", "url":"old"}]
        self.bot._download_and_play_youtube = AsyncMock()
        with patch("music_search._songs", return_value=[song("295", "Sidhu Moose Wala")]):
            await self.cmd("/play 295")
            await self.cmd("/play 1")
        calls = self.bot._download_and_play_youtube.await_args_list
        self.assertIn("295", calls[0].args[1])
        self.assertEqual("old", calls[1].args[0])

    async def test_choose_result(self):
        self.bot._download_and_play_youtube = AsyncMock()
        with patch("music_search._songs", return_value=[song("Jackpot", "A"), song("Jackpot", "B", "sampleID002")]):
            await self.cmd("/search Jackpot")
            await self.cmd("2")
        self.assertIn("Jackpot - B", self.bot._download_and_play_youtube.await_args.args[1])

    async def test_no_false_success(self):
        with patch("main.send_voice_server", AsyncMock(return_value=None)) as dispatch:
            await self.cmd("/test")
        self.assertEqual(2, dispatch.await_count)
        self.assertIn("unavailable", self.messages())
        self.assertNotIn("Now playing", self.messages())

    async def test_stop_pending_download(self):
        entered = asyncio.Event()
        folders = []
        async def blocked(url, folder):
            folders.append(Path(folder))
            entered.set()
            await asyncio.Event().wait()
        with patch("music_search._songs", return_value=[song("Low Fade")]), patch(
                "main.download_track", side_effect=blocked):
            await self.cmd("/play Low Fade", wait=False)
            await asyncio.wait_for(entered.wait(), 2)
            await self.cmd("/stop")
        self.assertTrue(self.bot._music_task.cancelled())
        self.assertFalse(folders[0].exists())
        self.assertIn("Music stopped", self.messages())
        self.assertNotIn("Now playing", self.messages())

    async def test_unconfirmed_voice(self):
        udp = main.VoiceUDP("127.0.0.1", 1, 1)
        self.bot._active_voice_client = udp
        class Sender:
            def sendto(self, data): pass
            def close(self): pass
        udp.transport = Sender()
        udp.start_stream()
        self.addAsyncCleanup(udp.stop)
        await self.cmd("/test")
        self.assertIn("Voice unconfirmed", self.messages())
        self.assertNotIn("Now playing", self.messages())
        await self.cmd("/stop")
        self.assertFalse(udp.queue)

    async def test_search_outage(self):
        with patch("main.search_youtube", AsyncMock(side_effect=music.MusicSearchError)):
            await self.cmd("/play Low Fade")
        self.assertIn("search unavailable", self.messages())
        self.assertNotIn("Now playing", self.messages())

    async def test_voice_setup_failure_then_retry(self):
        async def fake_session(bot, ip, port, room, uid):
            bot.voice_status = "Voice setup failed"
        with patch("main.send_voice_server", AsyncMock(return_value={1:"localhost",2:1000})), patch(
                "main.run_voice_session", AsyncMock(side_effect=fake_session)) as session:
            await self.cmd("/test")
            self.assertEqual(session.await_count, 2)
            self.assertIn("Voice setup failed", self.messages())
            self.assertNotIn("Now playing", self.messages())

    async def test_room_modes(self):
        with patch("main.send_voice_server", AsyncMock(return_value=None)) as dispatch:
            for mode, room in (("short","123"), ("raw","BD_123")):
                await self.cmd("/test " + mode)
                self.assertEqual(room, dispatch.await_args.args[0])

    async def test_incoming_voice_count(self):
        udp = main.VoiceUDP("127.0.0.1", 1, 20)
        self.bot._active_voice_client = udp
        udp.ssrc = 101
        udp._rx(main.built_udp_audio(1, 0, 20, b"self", 101))
        udp._rx(main.built_udp_audio(2, 0, 21, main.UDP_SILENCE, 102))
        await self.cmd("/status")
        self.assertIn("TeamRX=0", self.messages())
        udp._rx(main.built_udp_audio(3, 0, 21, b"sample", 102))
        await self.cmd("/status")
        self.assertIn("TeamRX=1", self.messages())

    async def test_local_voice(self):
        # The local peer echoes UDP and acknowledges the join over TCP.
        frames = []
        ready = asyncio.Event()
        class Peer(asyncio.DatagramProtocol):
            def connection_made(self, transport):
                self.transport = transport
            def datagram_received(self, data, peer):
                if data.startswith(b"\x71"):
                    self.transport.sendto(data, peer)
                elif len(data) > 17:
                    frames.append(data)
                    if len(frames) >= 10:
                        ready.set()

        loop = asyncio.get_running_loop()
        transport, _ = await loop.create_datagram_endpoint(Peer, local_addr=("127.0.0.1", 0))
        self.addCleanup(transport.close)
        port = transport.get_extra_info("sockname")[1]

        async def local_voice(reader, writer):
            def send(obj):
                body = main.pb_encode(obj)
                writer.write(struct.pack(">I", len(body)) + body)
            try:
                n = int.from_bytes(await reader.readexactly(4), "big")
                await reader.readexactly(n)
                send({2:port, 3:123})
                for typ in (0x38, 0x1f, 0x24):
                    send({1:{1:typ}})
                await writer.drain()
                await reader.read()
            finally:
                writer.close()
                await writer.wait_closed()

        async with AsyncExitStack() as stack:
            server = await stack.enter_async_context(await asyncio.start_server(local_voice, "127.0.0.1", 0))
            stack.push_async_callback(self.bot.close)
            response = {1:"127.0.0.1", 2:server.sockets[0].getsockname()[1]}
            with patch("main.send_voice_server", AsyncMock(return_value=response)) as dispatcher:
                main.trigger_music_pipeline(self.bot, self.bot.current_room_id, 2)
                await self.cmd("/test", wait=False)
                await asyncio.sleep(0.1)
                self.assertNotIn("Now playing", self.messages())
                await asyncio.wait_for(self.bot._music_task, 10)
                await asyncio.wait_for(ready.wait(), 3)
                self.assertIn("Now playing", self.messages())
                await self.cmd("/status")
                self.assertIn("UDP=yes Join=yes", self.messages())
                await self.cmd("/stop")
                self.assertFalse(self.bot._active_voice_client.queue)
                dispatcher.assert_awaited_once()
                with patch("music_search._songs", return_value=[song("Low Fade")]), patch(
                        "main.download_track", AsyncMock(return_value=main.TRACK)):
                    await self.cmd("/play Low Fade")
                    self.assertIn("Now playing: [00FFFF]Low Fade", self.messages())
                await self.cmd("/leave")
                self.assertIsNone(self.bot._active_voice_client)
        for prev, curr in zip(frames, frames[1:10]):
            self.assertEqual((int.from_bytes(curr[4:8],"big") - int.from_bytes(prev[4:8],"big")) % (1<<32), 960)
        self.check_audio(frames[:10])

    def check_audio(self, packets):
        lib = ctypes.util.find_library("opus")
        if not lib:
            self.skipTest("libopus not installed for decode check")
        opus = ctypes.CDLL(lib)
        opus.opus_decoder_create.restype = ctypes.c_void_p
        opus.opus_decode.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int,
                                     ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_int]
        opus.opus_decoder_destroy.argtypes = [ctypes.c_void_p]
        err = ctypes.c_int()
        decoder = opus.opus_decoder_create(48000, 1, ctypes.byref(err))
        self.assertTrue(decoder)
        pcm = (ctypes.c_short * 960)()
        peak = 0
        try:
            for packet in packets:
                data = packet[16:]
                self.assertEqual(960, opus.opus_decode(decoder, data, len(data), pcm, 960, 0))
                peak = max(peak, max(map(abs, pcm)))
        finally:
            opus.opus_decoder_destroy(decoder)
        self.assertGreater(peak, 300)
        print(f"Local UDP decode: {len(packets)} frames, peak={peak}")


if __name__ == "__main__":
    unittest.main()
