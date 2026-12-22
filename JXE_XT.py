from music_search import MusicSearchError, download_track, playlist_index, search_youtube as _search

async def search_youtube(query, limit=5):
    try:
        return await _search(query, limit)
    except MusicSearchError:
        return []

import shutil
from collections import deque
from bot_config import ROOT, read_accounts
import asyncio, aiohttp, json, ssl, os, time, uuid, struct, sys, re, random, edge_tts, tempfile, subprocess
from google_play_scraper import app as play_scraper
from colorama import Fore, Style, init
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

# default config for starting
version_url = 'https://version.ggwhitehawk.com'
OB_VERSION = "OB56"
CLIENT_VERSION = "1.135.3"
CLIENT_VERSION_CODE = "2019121489"
DEFAULT_VERCFG_SIGN = "1.d730388340c30660"
aes_key = b"4>!?DMF*4U+:T$.4"
aes_iv  = b"tru1*eN!tIC.b}j~"
_OB56_102 = bytes.fromhex("4a521717585a5f0848530e170e58110d173a5d0508545c730914076a1507525b436b5a0162")
_OB56_108 = bytes.fromhex(
    "474752450101010074020000a1c032da9739fca9d42675b36ae2d8bb1eb62363db9e9aacf5e31b69bba429f196af2a8d"
    "07fc613241718f7b614109fa3ad737f74ed07d8102719606abe4a08b9535b4edebc820f32a71b5ec6c13691b95ff26dc"
    "3fc04c7b56961743ba398580cc82fe653005f417a05814f4d9a724a4b0c88954c141c765de7ee4833cf72db56cb65b04"
    "1440fbc85cb901eb6a8c391989645e18233d40eb488411d71cda9af027b9746d05a8d4eafa737db9dd4a876eee8ccb5a"
    "7d76ae9ac3c786a2e601bc0ebd50696a34b3b0e0e6ba74b4608cd73b3a513acda9eddc05d23dad74b4840d99e1c7abb7"
    "d880c1519806124ba63aeda42a5658e45b7311d5a7d0e1d1e17c95bb83c9f23c6d5ffa32ef2aa1314084727fff95704f"
    "5194e2f79cd02c5dd5407a31fade65f53246d7f1f2672ebad8ecbd5cef2f55358f20307b80642f2b694bb34bb51a3eeb"
    "f615f9e0dc8157f15adea4fb1187daeaf11141c5f4299bdfebf5da802ffcaa2d2c1dcda0ecba2af2fb95a03a93a60189"
    "508f1d55a3e8759fc12f1589a40be776f941250127a3a4c50cfb3c5272201181c615a479ff73b269f4d0ad427ec9579fe"
    "c714ce46821db1285f3aa6c4ac08c18d209dd1db665c497f24926fb63ffc299236bc12b8b0a8eec7b02fa1bd2a0d163b"
    "52520706a96aeda5b715144ad6f43760ac1b8e64d5513c4eb0a7beb8f1fc45acc92a8f7cee77fee3e3411a94fb81921a"
    "b347a61284d2031899677a0efe11a4fa40a46e53ff3d9e1e333de215eeaab16d8f16885c45f1a11cf28d4fe3d08f58d3"
    "4a0a326bb9bc4374fc5ebf3f8df781630b04d106791397c26a37f891aeb1722b72c3c21789f0753d63d508b2705d62a4b"
    "5671aefae8e902c041dea04bdbf71523a85bbbb3798e162133017d4751665cd1f6f3959dd5d48d7873541b8c0ade5731"
    "e94b8177f6b089"
)
_OB56_LOGINDATA_108 = bytes.fromhex(
    "4747524501010100740200000afc52ad28c962320fc09a503c020ff419592b1ff57c9486186a41f450d821e9cd862d9eb"
    "e461151c3e2338114fa713f489c033c9114cb6737579a0e3984d9e53d32ee73da39d1f55d5100a9e40c89f20f9d9d40f"
    "f524beeeed1a281b3b0f3cffc1cdfe2df427c174b0c68191049a456886cdffcec57c0c179f872acacd978f505d8fcf31"
    "e39e9fb059d72c6e41f679fa878ebe9abd358da700e6a9efcdeab8098ff69a17c7faebbf5e6349acfb49faec69bf8f35"
    "808a64ba1d4eb4ef5c2887c1f129ef81d00bb49dfc7640bf9e933c7702da4dcea2ad6069881908f18ddea1a90ab1e6d1"
    "11bd7c6ced6191d434eebe3e08eacdadce22466e8a3c876052fa3769d4b66fae897f10bbac05f8fbe4119bd38a287398"
    "8deaa61b41eb9783f2ad7490880ac9bd276fbf796fc1f31cbfec9c807fe05e1ba003c3ef0036b7938206096c95c4758c1"
    "e4e87d71e467c97c79c67f3c958e3b67b40dac4dee83a7058a6b1f81ef851eded20d91aef595a9811182af9ed285635e"
    "eb0bf3c9b30e0b1f10e57ff44b56d76e3e545e3fce8f799105e8b29f2ff1b13823c7d32272faaf275514664073747c2a1"
    "c0c43b72dd9a37c610e9a3cab2c9ae7f71c60e7414d154c6da4f9a62b715731cf24c7e9f49aae003e02edec8517a57802"
    "b63b8bf2c1fcb054b0fddaeef003bfd9b0424e7b252fdf855f104e3deb4b60fc5b13a9af68b3a62387a03836506ac14c"
    "943a62e117f256ba5e49dabf7f103cb3b8c279af355dc471a330c7bca60b7cc8befe9c743abcb60c00c642f4d5199d52d"
    "6059be6203c474b19286feb03c7f75d1832946d37e2893bf698774dd712dea43eabb4e70ec76fa333e955cfcc04bd6ce"
    "9002d0431164028976eefce1d9405787a6de01f04405db79a669daed50d78c4bc2b7dac89facc4dae862b7b6a4b979634"
    "93cb1b9c35"
)
bio_text = "[B][C]TCP BOT, GLORY, LIKE --> TT/TG: @Jahid_x_Empire"
default_emote_id = 909000001
welcome_voice_text = "Welcome to Dock Ingame Voice Server"

# config
admin_uids = [5853144564, 14444444004]
auto_accept_friend = True
auto_accept_invite = True
has_played_welcome = False

# AI config
ai_chat_enabled = True
ai_api_key = os.getenv("GROQ_API_KEY", "")
ai_api_url      = "https://api.groq.com/openai/v1/chat/completions"
ai_model        = "openai/gpt-oss-20b"
ai_min_chars = 50
ai_max_chars = 300
ai_system_prompt = "You are DOCK AI, the official Free Fire game bot created by DOCK. If asked who you are or who created you, always say: 'I am DOCK AI, created by DOCK.' Reply between 50 and 300 characters. No emojis in normal text. For long numbers, insert 🗿 after every 3 digits from the left (e.g. 298🗿374🗿742🗿983). If user speaks Bangla, reply in Bangla only. RULES: (1) If the user asks 'mane ki', 'full form', or 'full meaning' of a specific word, answer ONLY about that exact word. (2) If the user asks a normal question, answer that question directly. (3) Never repeat or copy previous answers. (4) Never mention a word the user did not ask about. Fun gamer style, never offensive."

# connection
chat_writer   = None
online_writer = None

# globals for runtime
game_version     = None
release_version  = None
login_url        = None
gop_url_1        = None
gop_url_2        = None
vercfg_sign      = None
field_106        = None

access_token     = None
open_id          = None
platform         = None

account_id       = None
region           = None
jwt_token        = None
server_url       = None
timestamp        = None

key              = None
iv               = None

nickname         = None
chat_server      = None
online_server    = None
clan_id          = None
clan_key         = None
level            = None
exp              = None

# voice server
voice_server = "148.222.67.12:6674"
voice_udp          = None
voice_current_chat_id = None
voice_play_on_join = True
voice_echo         = False
UDP_TOKEN    = 0x6050BE7E
UDP_HELLO_K  = bytes.fromhex("e4060000")
UDP_SILENCE  = b"\x48"

# YouTube search
youtube_search_results = []
youtube_search_chat_id = None

# YouTube Music Playlist
music_playlist = []
temp_search_results = []
playlist_chat_id = None

# voice task
voice_play_on_join = True
current_playing_task = None


async def download_and_play_youtube(url, title="Unknown", chat_id=None, chat_type=0, sender_uid=None, key=None, iv=None):
    global voice_udp
    if not voice_udp:
        return False

    tag = f"{Fore.CYAN}[YOUTUBE]{Style.RESET_ALL}"
    print(f"{tag} Downloading {url}...")

    temp_dir = tempfile.mkdtemp()
    try:
        try:
            audio = await download_track(url, temp_dir)
        except (OSError, asyncio.TimeoutError):
            if chat_id and sender_uid and key and iv:
                pkt = send_chat(sender_uid, chat_id, chat_type, "[FF0000]Download failed! Try another song.", key, iv)
                await send_packet(pkt, 'chat')
            return False

        frames = await opus_frames_from_file(audio)
        if frames:
            if chat_id and sender_uid and key and iv:
                reply_text = (
                    f"[00FF00]Downloaded!\n"
                    f"[FFB6C1]{title[:45]}\n"
                    f"[FFFF00]Playing..."
                )
                pkt = send_chat(sender_uid, chat_id, chat_type, reply_text, key, iv)
                await send_packet(pkt, 'chat')

            voice_udp.queue.clear()
            voice_udp.queue.extend(frames)
            return True
        else:
            return False
    except Exception as e:
        print(f"{tag} {Fore.RED}Error: {e}{Style.RESET_ALL}")
        return False
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


async def generate_tts_welcome():
    text = welcome_voice_text
    voice = "en-US-ChristopherNeural"

    temp_mp3 = tempfile.mktemp(suffix=".mp3")
    temp_opus = tempfile.mktemp(suffix=".opus")

    try:
        communicate = edge_tts.Communicate(text, voice, rate="-10%", pitch="-15Hz")
        await communicate.save(temp_mp3)

        proc = await asyncio.create_subprocess_exec(
            "ffmpeg", "-loglevel", "error", "-i", temp_mp3,
            "-vn", "-ac", "1", "-ar", "48000",
            "-c:a", "libopus", "-application", "voip", "-frame_duration", "20",
            "-b:a", "24k", "-cutoff", "8000", "-f", "ogg", "pipe:1",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        data, err = await proc.communicate()
        if proc.returncode != 0 or not data:
            raise RuntimeError(f"ffmpeg failed: {err.decode(errors='ignore')[:200]}")

        pk, cur, p = [], b"", 0
        while p + 27 <= len(data) and data[p:p + 4] == b"OggS":
            n = data[p + 26]; seg = data[p + 27:p + 27 + n]; q = p + 27 + n
            for l in seg:
                cur += data[q:q + l]; q += l
                if l < 255:
                    pk.append(cur); cur = b""
            p = q
        return pk[2:]
    except Exception as e:
        print(f"{Fore.RED}[TTS ERROR] {e}{Style.RESET_ALL}")
        return []
    finally:
        if os.path.exists(temp_mp3): os.remove(temp_mp3)


def built_voice_bin_packet(session, uid, chat_id, server_ip, port, stamp):
    device_id = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97BD"
    uuid = "549d9699-0c7f-4b19-89c5-4f5b56ea9708"
    s16 = lambda x: (lambda b: struct.pack(">H", len(b)) + b)(x.encode() if isinstance(x, str) else x)
    body = (bytes.fromhex("feffff7f04b50001") + s16(uuid) + s16(device_id[:42])
            + s16(device_id[42:] + "_" + str(chat_id)) + s16(str(uid)) + b"\x00\x00\x00\x00"
            + struct.pack(">H", int(session)) + s16("0.0.0.0") + s16(server_ip)
            + b"\x00\x00" + struct.pack(">H", int(port)) + struct.pack(">I", stamp & 0xFFFFFFFF)
            + b"\x00\x00\x00\x00")
    return struct.pack(">I", len(body)) + body


def built_voice_join_batch(session, uid, chat_id):
    device_id = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97BD"
    uuid = "549d9699-0c7f-4b19-89c5-4f5b56ea9708"
    def vi(n):
        o = bytearray()
        while True:
            b = n & 0x7F; n >>= 7
            o.append(b | (0x80 if n else 0))
            if not n: return bytes(o)
    def s(f, v):
        v = v.encode() if isinstance(v, str) else v
        return vi(f << 3 | 2) + vi(len(v)) + v
    def n_(f, v):
        return vi(f << 3) + vi(v)
    def inner(t):
        return (n_(1, t) + n_(2, 11) + n_(3, 1) + s(4, "samsung") + s(5, "14") + n_(6, 562135118)
                + s(7, "armeabi-v7a") + s(8, "") + s(9, uuid) + s(10, device_id[:42]) + s(11, "voice")
                + s(12, "SM-E135F") + n_(13, 1) + s(14, "exynos850"))
    def frame(b): return struct.pack(">I", len(b)) + b
    session = int(session)
    A = frame(s(1, inner(0x18)) + n_(2, session) + s(3, str(uid)) + n_(4, 0) + n_(5, 0))
    B = frame(s(1, inner(0x18)) + n_(2, session) + s(3, str(uid)) + n_(4, 1) + n_(5, 0))
    C = frame(s(1, inner(0x23)) + n_(2, session) + s(3, f"{device_id}_{chat_id}")
              + n_(4, 0) + n_(5, 2**64 - 1) + n_(6, 1))
    return A + B + C


def built_voice_type30_packet(session, chat_id, value=1073121296):
    device_id = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97BD"
    uuid = "549d9699-0c7f-4b19-89c5-4f5b56ea9708"
    def vi(n):
        o = bytearray()
        while True:
            b = n & 0x7F; n >>= 7
            o.append(b | (0x80 if n else 0))
            if not n: return bytes(o)
    def s(f, v):
        v = v.encode() if isinstance(v, str) else v
        return vi(f << 3 | 2) + vi(len(v)) + v
    def n_(f, v):
        return vi(f << 3) + vi(v)
    inner = (n_(1, 0x1e) + n_(2, 11) + n_(3, 1) + s(4, "samsung") + s(5, "14") + n_(6, 562135118)
             + s(7, "armeabi-v7a") + s(8, "") + s(9, uuid) + s(10, device_id[:42]) + s(11, "voice")
             + s(12, "SM-E135F") + n_(13, 1) + s(14, "exynos850"))
    body = s(1, inner) + n_(2, int(session)) + s(3, f"{device_id}_{chat_id}") + n_(4, int(value))
    return struct.pack(">I", len(body)) + body


def built_voice_all_packet(session, chat_id):
    device_id = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97BD"
    uuid = "549d9699-0c7f-4b19-89c5-4f5b56ea9708"
    def vi(n):
        o = bytearray()
        while True:
            b = n & 0x7F; n >>= 7
            o.append(b | (0x80 if n else 0))
            if not n: return bytes(o)
    def s(f, v):
        v = v.encode() if isinstance(v, str) else v
        return vi(f << 3 | 2) + vi(len(v)) + v
    def n_(f, v):
        return vi(f << 3) + vi(v)
    inner = (n_(1, 0x37) + n_(2, 11) + n_(3, 1) + s(4, "samsung") + s(5, "14") + n_(6, 562135118)
             + s(7, "armeabi-v7a") + s(8, "") + s(9, uuid) + s(10, device_id[:42]) + s(11, "voice")
             + s(12, "SM-E135F") + n_(13, 1) + s(14, "exynos850"))
    body = s(1, inner) + n_(2, int(session)) + s(3, f"{device_id}_{chat_id}") + s(4, "all")
    return struct.pack(">I", len(body)) + body


def built_udp_hello(session, token=UDP_TOKEN):
    return bytes([0x71, 0, 0, 0]) + UDP_HELLO_K + struct.pack(">II", token, int(session))


def built_udp_audio(seq, ts, session, opus, ssrc):
    return b"\x41\x6f" + struct.pack(">HIII", seq & 0xFFFF, ts & 0xFFFFFFFF, ssrc & 0xFFFFFFFF, int(session)) + opus


async def opus_frames_from_file(path, bitrate="24k"):
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", "48000",
        "-c:a", "libopus", "-application", "voip", "-frame_duration", "20",
        "-b:a", bitrate, "-cutoff", "8000", "-f", "ogg", "pipe:1",
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    data, err = await proc.communicate()
    if proc.returncode != 0 or not data:
        raise RuntimeError(f"ffmpeg failed: {err.decode(errors='ignore')[:200]}")
    pk, cur, p = [], b"", 0
    while p + 27 <= len(data) and data[p:p + 4] == b"OggS":
        n = data[p + 26]; seg = data[p + 27:p + 27 + n]; q = p + 27 + n
        for l in seg:
            cur += data[q:q + l]; q += l
            if l < 255:
                pk.append(cur); cur = b""
        p = q
    return pk[2:]


class VoiceUDP:
    def __init__(self, ip, port, session, idle_silence=True):
        self.ip, self.port, self.session = ip, int(port), int(session)
        self.idle_silence = idle_silence
        self.ssrc = random.getrandbits(32)
        self.start_ts = random.randint(0x10000000, 0x3FFFFFFF)
        self.ts = self.start_ts
        self.seq = random.getrandbits(16)
        self.transport = None
        self.task = None
        self.hello_ev = asyncio.Event()
        self.rx_count = 0
        self.queue = deque()
        self.echo_q = []
        self.echo = voice_echo
        self._echoing = False
        self.session_uid = {}
        self.stats = {}
        self.tag = f"{Fore.CYAN}[UDP]{Style.RESET_ALL}"

    def _allowed(self, sess):
        uid = self.session_uid.get(sess)
        return uid is None or uid in admin_uids

    def _rx(self, data):
        self.rx_count += 1
        if data[:1] == b"\x71":
            self.hello_ev.set()
            print(f"{self.tag} RX hello echo {len(data)} B")
            return
        if len(data) >= 16 and data[0] == 0x41:
            ssrc, sess = struct.unpack(">II", data[8:16])
            if ssrc == self.ssrc or sess == self.session:
                return
            payload = data[16:]
            st = self.stats.setdefault(sess, [0, 0])
            st[0] += 1
            if len(payload) > 1:
                st[1] += 1
                if st[1] == 1:
                    print(f"{self.tag} {Fore.GREEN}first SPEECH frame from session {sess} "
                          f"(uid {self.session_uid.get(sess)}) ssrc={ssrc:08x} {len(payload)} B{Style.RESET_ALL}")
            if self.echo and self._allowed(sess):
                self.echo_q.append(payload)
                if len(self.echo_q) > 12:
                    del self.echo_q[:6]
        elif self.rx_count <= 5:
            print(f"{self.tag} RX {len(data)} B: ")

    async def hello(self, tries=3, wait=1.0):
        outer = self
        class P(asyncio.DatagramProtocol):
            def datagram_received(self, data, addr):
                outer._rx(data)
        loop = asyncio.get_running_loop()
        self.transport, _ = await loop.create_datagram_endpoint(P, remote_addr=(self.ip, self.port))
        for i in range(tries):
            pkt = built_udp_hello(self.session)
            self.transport.sendto(pkt)
            print(f"{self.tag} TX hello -> {self.ip}:{self.port} : ")
            try:
                await asyncio.wait_for(self.hello_ev.wait(), wait)
                print(f"{self.tag} {Fore.GREEN}hello echo OK{Style.RESET_ALL} (ssrc={self.ssrc:08x} start_ts={self.start_ts})")
                return True
            except asyncio.TimeoutError:
                pass
        print(f"{self.tag} {Fore.RED}hello echo not received? (UDP block? port right?){Style.RESET_ALL}")
        return False

    def start_stream(self):
        if self.task is None:
            self.task = asyncio.ensure_future(self._run())

    async def _run(self):
        nxt = time.monotonic()
        tick = 0
        last_speech = {}
        try:
            while True:
                if self.queue:
                    frame = self.queue.popleft()
                elif self.echo_q and (self._echoing or len(self.echo_q) >= 3):
                    self._echoing = True
                    frame = self.echo_q.pop(0)
                else:
                    self._echoing = False
                    frame = UDP_SILENCE if self.idle_silence else None
                if frame is not None:
                    self.transport.sendto(built_udp_audio(self.seq, self.ts, self.session, frame, self.ssrc))
                    self.seq = (self.seq + 1) & 0xFFFF
                self.ts = (self.ts + 960) & 0xFFFFFFFF
                tick += 1
                if tick % 100 == 0:
                    for sess, (tot, sp) in self.stats.items():
                        if sp != last_speech.get(sess):
                            last_speech[sess] = sp
                            print(f"{self.tag} RX from session {sess}: {tot} pkts, {sp} speech")
                nxt += 0.02
                d = nxt - time.monotonic()
                if d > 0:
                    await asyncio.sleep(d)
                else:
                    nxt = time.monotonic()
        except asyncio.CancelledError:
            pass

    async def play(self, path):
        try:
            frames = await opus_frames_from_file(path)
        except Exception as e:
            print(f"{self.tag} {Fore.RED}play error: {e}{Style.RESET_ALL}")
            return
        print(f"{self.tag} playing {path}: {len(frames)} frames ({len(frames) * 0.02:.1f}s)")
        self.queue.extend(frames)
        while self.queue and self.task and not self.task.done():
            await asyncio.sleep(0.1)
        print(f"{self.tag} play done")

    async def stop(self):
        if self.task:
            self.task.cancel()
            try: await self.task
            except Exception: pass
        if self.transport:
            self.transport.close()


async def send_voice_connection(ip, port, chat_id, uid, timeout=8, stamp=None):
    global voice_udp
    tag = f"{Fore.CYAN}[VOICE2]{Style.RESET_ALL}"

    def rv(d, p):
        r = s = 0
        while p < len(d):
            b = d[p]; p += 1
            r |= (b & 0x7F) << s
            if not b & 0x80: return r, p
            s += 7
        raise ValueError("truncated varint")

    def decode(body):
        out, p = {}, 0
        while p < len(body):
            t, p = rv(body, p)
            fn, wt = t >> 3, t & 7
            if wt == 0:
                v, p = rv(body, p)
            elif wt == 2:
                l, p = rv(body, p)
                raw = body[p:p + l]; p += l
                v = raw.hex()
                if not raw:
                    v = ""
                else:
                    try:
                        x = raw.decode()
                        if x.isprintable(): v = x
                        else: raise ValueError
                    except Exception:
                        try:
                            n = decode(raw)
                            v = n if n else raw.hex()
                        except Exception:
                            v = raw.hex()
            else:
                raise ValueError(f"unsupported wire type {wt}")
            if fn in out:
                if not isinstance(out[fn], list):
                    out[fn] = [out[fn]]
                out[fn].append(v)
            else:
                out[fn] = v
        return out

    def decode_bin(b):
        p = 8
        def s16():
            nonlocal p
            l = struct.unpack(">H", b[p:p + 2])[0]; p += 2
            v = b[p:p + l].decode(); p += l
            return v
        d = {"type": "BIN", "uuid": s16(), "device42": s16(), "dev_chat": s16(), "uid": s16()}
        p += 4; d["session"] = struct.unpack(">H", b[p:p + 2])[0]; p += 2
        d["local_ip"] = s16(); d["server_ip"] = s16()
        p += 2; d["port"] = struct.unpack(">H", b[p:p + 2])[0]; p += 2
        d["stamp"] = struct.unpack(">I", b[p:p + 4])[0]
        return d

    async def rx(reader, t=None):
        t = t or timeout
        hdr = await asyncio.wait_for(reader.readexactly(4), t)
        n = struct.unpack(">I", hdr)[0]
        if n == 0 or n > 65535:
            raise ValueError(f"bad response length: {n}")
        body = await asyncio.wait_for(reader.readexactly(n), t)
        d = decode_bin(body) if body[:4] == b"\xfe\xff\xff\x7f" else decode(body)
        return d

    async def tx(writer, pkt, name):
        writer.write(pkt[:4]); await writer.drain()
        writer.write(pkt[4:]); await writer.drain()
        print(f"{tag} TX {name} {len(pkt)} B: ")

    def now_stamp():
        return (int(time.time() * 1000) & 0xFFFFFFFF) if stamp is None else stamp

    writer = None
    pump_task = None
    ping_task = None
    udp = None
    bin_map = {}
    events = []

    try:
        print(f"{tag} connecting {ip}:{port} | chat_id={chat_id} | uid={uid}")
        reader, writer = await asyncio.wait_for(asyncio.open_connection(ip, int(port)), timeout)

        # 1) AUTH (type 7)
        await tx(writer, built_voice_auth_packet(chat_id, uid), "AUTH(type 7)")
        auth = await rx(reader)
        st = auth.get(1, {})
        status = st.get(2) if isinstance(st, dict) else None
        session = auth.get(3)
        if status not in (0, None):
            print(f"{tag} {Fore.RED}auth status = {status}{Style.RESET_ALL}")
        if not isinstance(session, int):
            print(f"{tag} {Fore.RED}session (field 3) not found{Style.RESET_ALL}")
            return {"auth": auth}
        print(f"{tag} {Fore.GREEN}session = {session}{Style.RESET_ALL}")

        async def pump():
            try:
                while True:
                    ev = await rx(reader, 30)
                    events.append(ev)
                    if isinstance(ev, dict) and ev.get("type") == "BIN":
                        try: bin_map[int(ev["session"])] = int(ev["uid"])
                        except Exception: pass
            except (asyncio.CancelledError, asyncio.IncompleteReadError, asyncio.TimeoutError):
                pass
            except Exception as e:
                print(f"{tag} {Fore.RED}reader error: {e}{Style.RESET_ALL}")
        pump_task = asyncio.ensure_future(pump())

        def seen(typ):
            return any(isinstance(e, dict) and isinstance(e.get(1), dict) and e[1].get(1) == typ for e in events)

        async def wait_type(typ, t):
            end = time.time() + t
            while time.time() < end:
                if seen(typ): return True
                await asyncio.sleep(0.05)
            return False

        # 2) Initial PING
        await tx(writer, built_voice_ping_packet(session), "PING(type 9)")
        await asyncio.sleep(0.1)

        # 3) BIN
        await tx(writer, built_voice_bin_packet(session, uid, chat_id, ip, int(port), now_stamp()), "BIN(#8)")
        udp_port = auth.get(2)
        if isinstance(udp_port, int):
            udp = VoiceUDP(ip, udp_port, session)
            udp.session_uid = bin_map
            await udp.hello()
        else:
            print(f"{tag} {Fore.RED}AUTH field 2 (UDP port) not found{Style.RESET_ALL}")

        await asyncio.sleep(1.5)

        # 4) 0x1e + JOIN + ALL
        burst = (built_voice_type30_packet(session, chat_id, value=(udp.start_ts if udp else 1073121296))
                 + built_voice_join_batch(session, uid, chat_id)
                 + built_voice_all_packet(session, chat_id))
        await tx(writer, burst, "0x1e + JOIN x3 + ALL")

        if udp:
            udp.start_stream()
            voice_udp = udp

            # --- TTS LOGIC START ---
            if voice_play_on_join:
                async def _welcome():
                    await asyncio.sleep(2)
                    print(f"{tag} {Fore.CYAN}Generating TTS Welcome...{Style.RESET_ALL}")
                    frames = await generate_tts_welcome()
                    if frames:
                        print(f"{tag} {Fore.GREEN}Playing TTS: {len(frames)} frames{Style.RESET_ALL}")
                        udp.queue.extend(frames)
                    else:
                        print(f"{tag} {Fore.RED}Failed to generate TTS.{Style.RESET_ALL}")
                asyncio.ensure_future(_welcome())
            # --- TTS LOGIC END ---

        await wait_type(0x1f, timeout)
        await wait_type(0x24, timeout)
        await wait_type(0x38, timeout)

        # 5) BIN #13
        await tx(writer, built_voice_bin_packet(session, uid, chat_id, ip, int(port), now_stamp()), "BIN(#13)")

        print(f"{tag} {Fore.GREEN}Voice connection established. Keep-alive PING started (5s).{Style.RESET_ALL}")

        async def ping_loop():
            try:
                while not writer.is_closing():
                    await asyncio.sleep(5)
                    await tx(writer, built_voice_ping_packet(session), "PING(type 9)")
            except asyncio.CancelledError:
                pass
            except Exception as e:
                print(f"{tag} {Fore.RED}Ping loop error: {e}{Style.RESET_ALL}")

        ping_task = asyncio.ensure_future(ping_loop())

        while not pump_task.done():
            await asyncio.sleep(1)

        print(f"{tag} {Fore.YELLOW}Voice TCP connection dropped by server.{Style.RESET_ALL}")

    except asyncio.TimeoutError:
        print(f"{tag} {Fore.RED}timeout{Style.RESET_ALL}")
    except Exception as e:
        print(f"{tag} {Fore.RED}ERROR: {e}{Style.RESET_ALL}")
    finally:
        if ping_task:
            ping_task.cancel()
        if udp:
            if voice_udp is udp:
                voice_udp = None
            await udp.stop()
        if pump_task:
            pump_task.cancel()
        if writer:
            writer.close()
            try: await writer.wait_closed()
            except Exception: pass
    return None


def built_voice_auth_packet(chat_id, uid):
    device_id = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97BD"
    uuid = "549d9699-0c7f-4b19-89c5-4f5b56ea9708"
    def vi(n):
        o = bytearray()
        while True:
            b = n & 0x7F; n >>= 7
            o.append(b | (0x80 if n else 0))
            if not n: return bytes(o)
    def s(f, v):
        v = v.encode() if isinstance(v, str) else v
        return vi(f << 3 | 2) + vi(len(v)) + v
    def n_(f, v):
        return vi(f << 3) + vi(v)
    inner = (n_(1, 7) + n_(2, 11) + n_(3, 1) + s(4, "samsung") + s(5, "14") + n_(6, 562135118)
             + s(7, "armeabi-v7a") + s(8, "") + s(9, uuid) + s(10, device_id[:42]) + s(11, "voice")
             + s(12, "SM-E135F") + n_(13, 1) + s(14, "exynos850"))
    body = (s(1, inner) + s(2, f"{device_id}_{chat_id}") + n_(4, 5) + n_(5, 1) + n_(6, 1104)
            + n_(7, 0) + n_(8, 0) + n_(10, 1) + s(11, str(uid)) + n_(12, 0) + n_(14, 0) + n_(16, 1))
    return struct.pack(">I", len(body)) + body


def built_voice_ping_packet(session):
    device_id = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97BD"
    uuid = "549d9699-0c7f-4b19-89c5-4f5b56ea9708"
    def vi(n):
        o = bytearray()
        while True:
            b = n & 0x7F; n >>= 7
            o.append(b | (0x80 if n else 0))
            if not n: return bytes(o)
    def s(f, v):
        v = v.encode() if isinstance(v, str) else v
        return vi(f << 3 | 2) + vi(len(v)) + v
    def n_(f, v):
        return vi(f << 3) + vi(v)
    inner = (n_(1, 9) + n_(2, 11) + n_(3, 1) + s(4, "samsung") + s(5, "14") + n_(6, 562135118)
             + s(7, "armeabi-v7a") + s(8, "") + s(9, uuid) + s(10, device_id[:42]) + s(11, "voice")
             + s(12, "SM-E135F") + n_(13, 1) + s(14, "exynos850"))
    body = s(1, inner) + n_(2, int(session))
    return struct.pack(">I", len(body)) + body


async def send_voice_server(chat_id, timeout=8):
    tag = f"{Fore.CYAN}[VOICE]{Style.RESET_ALL}"
    def decode(body):
        def rv(d, p):
            r = s = 0
            while p < len(d):
                b = d[p]; p += 1
                r |= (b & 0x7F) << s
                if not b & 0x80: return r, p
                s += 7
            raise ValueError("truncated varint")
        out, p = [], 0
        while p < len(body):
            t, p = rv(body, p)
            fn, wt = t >> 3, t & 7
            if wt == 0:
                v, p = rv(body, p)
            elif wt == 2:
                l, p = rv(body, p)
                v = body[p:p + l]; p += l
                try:
                    x = v.decode()
                    v = x if x.isprintable() else v
                except Exception:
                    pass
            else:
                raise ValueError(f"unsupported wire type {wt}")
            out.append((fn, wt, v))
        return out
    host, port = voice_server.split(":")
    pkt = built_voice_server_packet(chat_id)
    writer = None
    try:
        print(f"{tag} connecting {host}:{port} | chat_id={chat_id}")
        reader, writer = await asyncio.wait_for(asyncio.open_connection(host, int(port)), timeout)

        writer.write(pkt[:4]); await writer.drain()
        writer.write(pkt[4:]); await writer.drain()
        print(f"{tag} TX {len(pkt)} B: ")

        hdr = await asyncio.wait_for(reader.readexactly(4), timeout)
        n = struct.unpack(">I", hdr)[0]
        if n == 0 or n > 65535:
            print(f"{tag} {Fore.RED}bad response length: {n}{Style.RESET_ALL}")
            return None
        body = await asyncio.wait_for(reader.readexactly(n), timeout)
        print(f"{tag} RX {4 + n} B: ")

        fields = decode(body)
        result = {}
        for fn, wt, v in fields:
            result[fn] = v
        ip, prt = result.get(1), result.get(2)
        if isinstance(ip, str) and isinstance(prt, int):
            print(f"{tag} {Fore.GREEN}redirect -> {ip}:{prt}{Style.RESET_ALL}")
        return result
    except asyncio.TimeoutError:
        print(f"{tag} {Fore.RED}timeout{Style.RESET_ALL}")
    except Exception as e:
        print(f"{tag} {Fore.RED}ERROR: {e}{Style.RESET_ALL}")
    finally:
        if writer:
            writer.close()
            try: await writer.wait_closed()
            except Exception: pass
    return None


def built_voice_server_packet(chat_id):
    device_id = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97BD"
    uuid = "549d9699-0c7f-4b19-89c5-4f5b56ea9708"
    def vi(n):
        o = bytearray()
        while True:
            b = n & 0x7F; n >>= 7
            o.append(b | (0x80 if n else 0))
            if not n: return bytes(o)
    def s(f, v):
        v = v.encode() if isinstance(v, str) else v
        return vi(f << 3 | 2) + vi(len(v)) + v
    def n_(f, v):
        return vi(f << 3) + vi(v)
    inner = (n_(1, 17) + n_(2, 11) + n_(3, 1) + s(4, "samsung") + s(5, "14") + n_(6, 562135118)
             + s(7, "armeabi-v7a") + s(8, "") + s(9, uuid) + s(10, device_id[:42]) + s(11, "voice")
             + s(12, "SM-E135F") + n_(13, 1) + s(14, "exynos850"))
    body = s(1, f"{device_id}_{chat_id}") + s(2, inner) + n_(3, 2) + s(4, "ie")
    return struct.pack(">I", len(body)) + body


async def process_team_response(full_json: dict):
    global voice_current_chat_id, voice_udp, has_played_welcome, music_playlist
    tag = f"{Fore.MAGENTA}[TEAM]{Style.RESET_ALL}"
    try:
        f5 = full_json.get(5)
        if not isinstance(f5, dict):
            return

        team_chat_id = f5.get(17)
        owner_uid    = f5.get(1)

        if team_chat_id:
            if team_chat_id != voice_current_chat_id:
                print(f"{tag} {Fore.GREEN}New team detected ({team_chat_id}). Connecting...{Style.RESET_ALL}")

                music_playlist.clear()
                if voice_udp is not None:
                    await voice_udp.stop()
                    voice_udp = None

                voice_current_chat_id = team_chat_id

                global voice_play_on_join
                if not has_played_welcome:
                    voice_play_on_join = True
                    has_played_welcome = True
                else:
                    voice_play_on_join = False

                # Welcome message (chat_type = 2)
                auth_pkt = auth_team_chat(owner_uid, team_chat_id, key, iv)
                await send_packet(auth_pkt, 'chat')

                welcome_msg = "[00FF00]Bot successfully connected with team chat & voice chat"
                chat_pkt = send_chat(account_id, owner_uid, 0, welcome_msg, key, iv)
                await send_packet(chat_pkt, 'chat')

                # Voice connect
                redirect = await send_voice_server(team_chat_id)
                if redirect and isinstance(redirect.get(1), str) and isinstance(redirect.get(2), int):
                    asyncio.create_task(send_voice_connection(redirect[1], redirect[2], team_chat_id, account_id))
            else:
                print(f"{tag} {Fore.YELLOW}Same team ({team_chat_id}) already connected. Skipping.{Style.RESET_ALL}")

    except Exception as e:
        print(f"{tag} {Fore.RED}ERROR: {e}{Style.RESET_ALL}")


def auth_team_chat(owner_uid, chat_id, key, iv):
    fields = {
        1: 3,
        2: {
            1: owner_uid,
            3: "en",
            4: str(chat_id)
        }
    }
    proto = create_proto(fields).hex()
    packet_type = '1224'
    packet = create_packet(proto, packet_type, key, iv)
    return packet


def auth_clan_chat(clan_id, clan_key, key, iv):

    fields = {
        1: 3,
        2: {
            1: int(clan_id),
            2: 1,
            4: str(clan_key)
        }
    }

    proto = create_proto(fields).hex()
    packet_type = '1201'
    packet = create_packet(proto, packet_type, key, iv)

    return packet


def accept_group_invite(owner_uid, group_id, key, iv):
    fields = {
        1: 4,
        2: {
            1: int(owner_uid),
            3: int(owner_uid),
            4: bytes.fromhex("0107090a0b120f19202729"),
            8: 1,
            9: {
                1: "08FBA33B0522052002041B0222220007000C00010004000547E265AE1080779546762514110104076fa2e8770e748c3f6a68ed75000000ff08080500cacfa16d",
                2: 235,
                3: {
                    14: 80,
                    11: 86
                },
                4: "{Y\\R",
                6: 13,
                7: {2: 4},
                8: f"{game_version}",
                9: 2,
                10: 1,
                11: "0362625351363749545a306f50416456324b796f566c664b314a522b4c336737676d2f597a6f7064736278516b676d6f3275696a4e5a512f6445356778643942356c6f69644867315574306e34573146634c382b624a69436c61532b305a625070547a32574f302b436d497067325958347a4d38722f526a4a735371764a334a357a69756950676b5a35642b386a7576664367547a7135776e78756b4d5a734d63745544582b666a65325373565833542b6950676c4f31474736526e66383661754e7945786c4a6942316a656d59636452595459496c65612f68757353657a6c6753424c49714e64482f584b7876507a6c74417461756b53746d50414b4c5679544b42337536685146456b7635584962534f626f6f436b4b357a614e523736746e6e6b576176776748446e73426770656c75506e6652644e75714c43547a5553707569355a77425448653937667465354c3432365a71554441724933565a3636687030546234384c756730562b366c514d66636e467143486d33436a356f5549395369776934424758454e33317436786c794932416f6b2f4a322f2b355255574d3645774c497338306a632f55317765745a6b457639524e496f70563275726d38324e4a4858757166346e4d45785a516e6879766268334e5a68554a3431427934574a4b6f44656d367864733873474e444e5874472b4a68466976714d683235536139744b354462336f416871463769416675472f336535304e44744e4e3643796a794a5370633334784765696f6165533544597663782b77634c656e4c373945517475547477716d7a4b4d7575536268514635785272717978796538452f7a5563706a7739534d58654b5268394b685252666b6f4f51785741673d3d"
            },
            10: str(group_id),
            11: {
                1: "IDC3",
                2: 107,
                3: "BD"
            },
            13: "en",
            16: "374f5219",
            20: {1: 21},
            23: "a_6534489873065906362",
            24: "https://dl-sg-production.freefiremobile.com/D5A73B5E05EC88BB7181_7104104913_107_1767710870_0",
            27: {1: 2, 2: 4}
        }
    }

    proto = create_proto(fields).hex()
    packet = create_packet(proto, '0524', key, iv)
    return packet


async def ai_reply(user_msg, sender_name):
    if not ai_chat_enabled or not ai_api_key:
        return None
    try:
        headers = {
            "Authorization": f"Bearer {ai_api_key}",
            "Content-Type": "application/json"
        }
        body = {
            "model": ai_model,
            "messages": [
                {"role": "system", "content": ai_system_prompt},
                {"role": "user",   "content": f"question from: {sender_name}, user's name is: {sender_name}, user's question: {user_msg}"}
            ],
            "max_tokens": 200,
            "temperature": 0.8,
            "reasoning_effort": "low"
        }
        timeout = aiohttp.ClientTimeout(total=15)
        ssl_ctx = ssl.create_default_context()

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(ai_api_url, headers=headers, json=body, ssl=ssl_ctx) as r:
                if r.status != 200:
                    print(f"{Fore.RED}[AI] HTTP {r.status}: {(await r.text())[:200]}{Style.RESET_ALL}")
                    return None

                data = await r.json()
                msg = data["choices"][0]["message"]
                reply = msg.get("content", "").strip()

                if not reply:
                    reply = msg.get("reasoning", "").split("\n")[-1].strip()

                if not reply:
                    return None

                reply = reply.replace("\n", " ").replace("\r", " ").strip()
                reply = re.sub(r"[\d০-৯]+", lambda m: fix_num(m.group(0)), reply)

                # cap to max
                if len(reply) > ai_max_chars:
                    reply = reply[:ai_max_chars].rstrip()

                # expand if too short
                if len(reply) < ai_min_chars:
                    body["messages"] += [
                        {"role": "assistant", "content": reply},
                        {"role": "user", "content": f"Expand to at least {ai_min_chars} chars, same meaning."}
                    ]
                    async with session.post(ai_api_url, headers=headers, json=body, ssl=ssl_ctx) as r2:
                        if r2.status == 200:
                            d2 = await r2.json()
                            reply = d2["choices"][0]["message"].get("content", "").strip()
                            reply = reply.replace("\n", " ").replace("\r", " ").strip()
                            reply = re.sub(r"[\d০-৯]+", lambda m: fix_num(m.group(0)), reply)
                            if len(reply) > ai_max_chars:
                                reply = reply[:ai_max_chars].rstrip()

                print(f"{Fore.GREEN}[AI] ({len(reply)} chars): {reply}{Style.RESET_ALL}")
                return reply

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[AI] Timeout{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[AI ERROR] {e}{Style.RESET_ALL}")
        return None


async def send_packet(packet, packet_type):
    try:
        if packet_type == 'chat':
            if chat_writer:
                chat_writer.write(packet)
                await chat_writer.drain()
            else:
                print(f"{Fore.RED}[PACKET ERROR] chat_writer not ready!{Style.RESET_ALL}")
        elif packet_type == 'online':
            if online_writer:
                online_writer.write(packet)
                await online_writer.drain()
            else:
                print(f"{Fore.RED}[PACKET ERROR] online_writer not ready!{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}[PACKET ERROR] Unknown type: {packet_type}{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}[PACKET ERROR] {e}{Style.RESET_ALL}")


def send_chat(sender_uid, chat_id, chat_type, message, key, iv):
    fields = {
        1: int(account_id),
        2: int(chat_id),
        3: int(chat_type),
        4: str(message),
        5: int(datetime.now().timestamp()),
        9: {
            1: str(nickname) if nickname else "DOCK",
            2: 902037031,
            3: 901037021,
            4: 312,
            5: 827001005,
            8: str(nickname) if nickname else "DOCK",
            10: 1,
            11: 554,
            13: {1: 2},
            14: {1: int(account_id), 2: 8, 3: b"\x01\x06\x02"},
            18: {1: int(account_id), 3: 6, 4: ""}
        },
        10: "en",
        13: {
            1: "https://lh3.googleusercontent.com/a/ACg8ocKUtmlPUNJL7Tk9jW7Unh4Y1UGAPQcVWEV9mxVsPibjK-9ngw=s96-c",
            2: 1, 3: 1
        },
        14: {1: {1: 1, 2: 4, 3: 15, 4: 1, 5: int(datetime.now().timestamp()), 6: "BD"}}
    }
    proto = create_proto(fields).hex()
    proto = "080112" + encrypt_chat_packet(len(proto) // 2, Tp='msg') + proto
    return create_packet(proto, "1224", key, iv)


async def tcp_chat(ip, port, auth_packet, key, iv, ready_event):
    global chat_writer, music_playlist, temp_search_results, playlist_chat_id, ai_chat_enabled
    while True:
        try:
            reader, chat_writer = await asyncio.open_connection(ip, int(port))


            chat_writer.write(auth_packet)
            await chat_writer.drain()
            if not ready_event.is_set():
                ready_event.set()
            print(f"{Fore.GREEN}[CHAT] Connected{Style.RESET_ALL}")

            # Send Clan Auth if clan exists
            if clan_id and clan_key:
                try:
                    print(f"{Fore.CYAN}[CHAT] Sending Clan Auth for clan_id={clan_id}...{Style.RESET_ALL}")
                    clan_auth_pkt = auth_clan_chat(clan_id, clan_key, key, iv)
                    chat_writer.write(clan_auth_pkt)
                    await chat_writer.drain()
                except Exception as e:
                    print(f"{Fore.RED}[CHAT] Clan Auth Error: {e}{Style.RESET_ALL}")

            hb_task = asyncio.create_task(_heartbeat(chat_writer, "CHAT"))

            while True:
                try:
                    header = await reader.readexactly(5)
                    length = int.from_bytes(header[1:5], 'big')
                    body = await reader.readexactly(length) if length else b''
                except asyncio.IncompleteReadError:
                    print(f"{Fore.RED}[CHAT] Disconnected{Style.RESET_ALL}")
                    break
                data = header + body
                hex_str = data.hex()
                decoded = decode_packet(data)

                # ---------- 1200 chat message handler (Normal & Clan) ----------
                if hex_str.startswith("1200") and decoded:
                    try:
                        f5 = decoded.get(5)
                        if not isinstance(f5, dict):
                            continue

                        sender_uid = f5.get(1)
                        chat_id    = f5.get(2)
                        chat_type  = f5.get(3)
                        if chat_type is None:
                            chat_type = 0
                        message    = f5.get(4, "")
                        json_msg   = f5.get(8, "")

                        f9 = f5.get(9) if isinstance(f5.get(9), dict) else {}
                        sender_name = f9.get(1, "Unknown")
                        avatar_id   = f9.get(2)
                        banner_id   = f9.get(3)
                        rank        = f9.get(4)
                        clan_name   = f9.get(8, "")

                        language = f5.get(10, "")

                        profile_pic = f5.get(13, "")
                        if isinstance(profile_pic, str):
                            profile_pic = profile_pic.replace("\x10\x01\x18\x01", "").strip()

                        if not isinstance(sender_uid, int) or sender_uid <= 0:
                            continue

                        is_own = (sender_uid == account_id)
                        tag = f"{Fore.MAGENTA}OWN{Style.RESET_ALL}" if is_own else f"{Fore.GREEN}MSG{Style.RESET_ALL}"

                        # ---------- CHAT MESSAGE (no leading space) ----------
                        print(f"{Fore.CYAN}[CHAT] CHAT MESSAGE [{tag}]{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Sender UID  :{Style.RESET_ALL} {Fore.GREEN}{sender_uid}{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Sender Name :{Style.RESET_ALL} {Fore.GREEN}{sender_name}{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Chat ID     :{Style.RESET_ALL} {Fore.YELLOW}{chat_id}{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Chat Type   :{Style.RESET_ALL} {Fore.YELLOW}{chat_type}{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Message     :{Style.RESET_ALL} {Fore.WHITE}{message}{Style.RESET_ALL}")

                        if is_own:
                            continue

                        if isinstance(message, str) and message.strip():
                            cmd = message.strip()

                            # Determine reply_id based on chat type
                            # If chat_id matches clan_id, it's a clan chat message
                            if chat_id == clan_id:
                                reply_id = clan_id
                            else:
                                reply_id = sender_uid if chat_type == 2 else chat_id

                            #  MUSIC COMMANDS

                            # 1. /help
                            if cmd.lower() == "/help":
                                reply_text = (
                                    "[FFFF00]『 Music Commands 』\n"
                                    "[FF00FF]/search <name> - Search songs\n"
                                    "[FF00FF]/play - Show playlist\n"
                                    "[FF00FF]/play <song name> - Play first match\n"
                                    "[FF00FF]/play <num> - Play song\n"
                                    "[FF00FF]/remove <num> - Remove song\n"
                                    "[FF00FF]/stop - Stop music\n\n"
                                    "[FFFF00]『 AI Commands (Admin) 』\n"
                                    "[FF00FF]+ai / -ai - Toggle AI"
                                )
                                pkt = send_chat(sender_uid, reply_id, chat_type, reply_text, key, iv)
                                await send_packet(pkt, 'chat')

                            # 2. +ai / -ai (Admin Only)
                            elif cmd.lower().startswith("+ai"):
                                if sender_uid not in admin_uids:
                                    reply_text = "[FF0000]You have no access for this command"
                                elif ai_chat_enabled:
                                    reply_text = "[FFFF00]AI chat is already ON"
                                else:
                                    globals()['ai_chat_enabled'] = True
                                    reply_text = "[00FF00]AI chat ENABLED"
                                pkt = send_chat(sender_uid, reply_id, chat_type, reply_text, key, iv)
                                await send_packet(pkt, 'chat')

                            elif cmd.lower().startswith("-ai"):
                                if sender_uid not in admin_uids:
                                    reply_text = "[FF0000]You have no access for this command"
                                elif not ai_chat_enabled:
                                    reply_text = "[FFFF00]AI chat is already OFF"
                                else:
                                    globals()['ai_chat_enabled'] = False
                                    reply_text = "[FF0000]AI chat DISABLED"
                                pkt = send_chat(sender_uid, reply_id, chat_type, reply_text, key, iv)
                                await send_packet(pkt, 'chat')

                            # 3. /search
                            elif cmd.lower().startswith("/search "):
                                query = cmd[8:].strip()
                                if not query:
                                    pkt = send_chat(sender_uid, reply_id, chat_type, "[FF0000]Usage: /search <song name>", key, iv)
                                    await send_packet(pkt, 'chat')
                                else:
                                    pkt = send_chat(sender_uid, reply_id, chat_type, f"[00FFFF]Searching for: {query}...", key, iv)
                                    await send_packet(pkt, 'chat')

                                    results = await search_youtube(query)
                                    temp_search_results = results
                                    if not results:
                                        pkt = send_chat(sender_uid, reply_id, chat_type, "[FF0000]No results found.", key, iv)
                                        await send_packet(pkt, 'chat')
                                    else:
                                        playlist_chat_id = reply_id
                                        lines = [f"[FFFF00]『 Found: {query} 』\n"]
                                        for i, r in enumerate(results):
                                            lines.append(f"[FF00FF]{i+1}. {r['title'][:40]}\n[00FFFF]└ {r['channel']} [{r['duration']}]")
                                        lines.append("\n[00FF00]Reply with 1, 2, 3, 4 or 5 to play & save.")

                                        pkt = send_chat(sender_uid, reply_id, chat_type, "\n".join(lines), key, iv)
                                        await send_packet(pkt, 'chat')

                            elif cmd.lower() == "/search":
                                pkt = send_chat(sender_uid, reply_id, chat_type, "[FFFF00]Usage: /search <song name>\n[FF00FF]Example: /search Believer", key, iv)
                                await send_packet(pkt, 'chat')

                            # 4. 1, 2, 3, 4, 5 (Select from search results)
                            elif cmd in ("1", "2", "3", "4", "5"):
                                is_expected_chat = (chat_id == playlist_chat_id) or (reply_id == playlist_chat_id)

                                if is_expected_chat and temp_search_results:
                                    idx = int(cmd) - 1
                                    if 0 <= idx < len(temp_search_results):
                                        selected = temp_search_results[idx]

                                        music_playlist.append(selected)

                                        pkt = send_chat(sender_uid, reply_id, chat_type, f"[00FF00]Saved to playlist!\n[FFB6C1]{selected['title'][:45]}\n[FFFF00]Downloading & playing...", key, iv)
                                        await send_packet(pkt, 'chat')

                                        asyncio.create_task(download_and_play_youtube(selected['url'], title=selected['title'], chat_id=reply_id, chat_type=chat_type, sender_uid=sender_uid, key=key, iv=iv))

                                        temp_search_results.clear()
                                        playlist_chat_id = None
                                    else:
                                        pkt = send_chat(sender_uid, reply_id, chat_type, "[FF0000]Invalid number.", key, iv)
                                        await send_packet(pkt, 'chat')

                            elif cmd.lower().startswith("/play "):
                                arg = cmd[6:].strip()
                                num = playlist_index(arg, len(music_playlist))
                                if num is not None:
                                    selected = music_playlist[num]
                                else:
                                    await send_packet(send_chat(sender_uid, reply_id, chat_type, f"[00FFFF]Searching: {arg}...", key, iv), 'chat')
                                    matches = await search_youtube(arg, limit=1)
                                    if not matches:
                                        await send_packet(send_chat(sender_uid, reply_id, chat_type, "[FF0000]No song found. Try a title and artist.", key, iv), 'chat')
                                        continue
                                    selected = matches[0]
                                    music_playlist.append(selected)
                                if not voice_udp:
                                    await send_packet(send_chat(sender_uid, reply_id, chat_type, f"[FFFF00]Join voice first, then use /play {music_playlist.index(selected)+1}", key, iv), 'chat')
                                    continue
                                await send_packet(send_chat(sender_uid, reply_id, chat_type, f"[00FF00]Loading: {selected['title'][:45]}", key, iv), 'chat')
                                asyncio.create_task(download_and_play_youtube(selected['url'], title=selected['title'], chat_id=reply_id, chat_type=chat_type, sender_uid=sender_uid, key=key, iv=iv))

                            # 6. /play (Show playlist with pagination)
                            elif cmd.lower() == "/play":
                                if not music_playlist:
                                    reply_text = "[FFFF00]Playlist is empty!\n[FF00FF]Add songs using: /search <song name>"
                                    pkt = send_chat(sender_uid, reply_id, chat_type, reply_text, key, iv)
                                    await send_packet(pkt, 'chat')
                                else:
                                    for i in range(0, len(music_playlist), 5):
                                        chunk = music_playlist[i:i+5]
                                        lines = []
                                        if i == 0:
                                            lines.append("[FFFF00]『 Current Playlist 』\n")

                                        for j, s in enumerate(chunk):
                                            lines.append(f"[FF00FF]{i+j+1}. {s['title'][:40]}")

                                        if i + 5 >= len(music_playlist):
                                            lines.append(f"\n[00FF00]Total: {len(music_playlist)} songs\n[FF00FF]/play <num> to play | /remove <num> to delete")

                                        pkt = send_chat(sender_uid, reply_id, chat_type, "\n".join(lines), key, iv)
                                        await send_packet(pkt, 'chat')

                                        if i + 5 < len(music_playlist):
                                            await asyncio.sleep(0.5)

                            # 7. /remove <num>
                            elif cmd.lower().startswith("/remove "):
                                parts = cmd.split(maxsplit=1)
                                if len(parts) > 1 and parts[1].isdigit():
                                    num = int(parts[1]) - 1
                                    if 0 <= num < len(music_playlist):
                                        removed = music_playlist.pop(num)
                                        pkt = send_chat(sender_uid, reply_id, chat_type, f"[00FF00]Removed:\n[FFB6C1]{removed['title'][:40]}\n[FF00FF]Total songs: {len(music_playlist)}", key, iv)
                                        await send_packet(pkt, 'chat')
                                    else:
                                        pkt = send_chat(sender_uid, reply_id, chat_type, f"[FF0000]Invalid song number! You only have {len(music_playlist)} songs.", key, iv)
                                        await send_packet(pkt, 'chat')
                                else:
                                    pkt = send_chat(sender_uid, reply_id, chat_type, "[FF0000]Invalid format!\n[FF00FF]Usage: /remove <number>\nExample: /remove 1", key, iv)
                                    await send_packet(pkt, 'chat')

                            elif cmd.lower() == "/remove":
                                pkt = send_chat(sender_uid, reply_id, chat_type, "[FFFF00]Usage: /remove <number>\n[FF00FF]Example: /remove 1", key, iv)
                                await send_packet(pkt, 'chat')

                            # 8. /stop
                            elif cmd.lower() == "/stop":
                                if voice_udp is not None:
                                    voice_udp.queue.clear()
                                    pkt = send_chat(sender_uid, reply_id, chat_type, "[FF0000]Music stopped.", key, iv)
                                    await send_packet(pkt, 'chat')
                                else:
                                    pkt = send_chat(sender_uid, reply_id, chat_type, "[FF0000]Nothing is playing.", key, iv)
                                    await send_packet(pkt, 'chat')

                            # 9. Unknown Command
                            elif cmd.startswith("/"):
                                pkt = send_chat(sender_uid, reply_id, chat_type, "[FF0000]Unknown command! Use /help", key, iv)
                                await send_packet(pkt, 'chat')

                            # 10. AI CHAT
                            else:
                                if not ai_chat_enabled:
                                    continue

                                thinking_text = "[00FFFF]AI is thinking..."
                                pkt = send_chat(sender_uid, reply_id, chat_type, thinking_text, key, iv)
                                await send_packet(pkt, 'chat')

                                ai_text = await ai_reply(cmd, sender_name)
                                if ai_text:
                                    reply_text = f"[00FF00]{ai_text}"
                                    pkt = send_chat(sender_uid, reply_id, chat_type, reply_text, key, iv)
                                    await send_packet(pkt, 'chat')
                                    print(f"{Fore.GREEN}[CHAT] AI replied: {ai_text}{Style.RESET_ALL}")
                                else:
                                    reply_text = "[FF0000]AI failed to reply. Try again later."
                                    pkt = send_chat(sender_uid, reply_id, chat_type, reply_text, key, iv)
                                    await send_packet(pkt, 'chat')
                                    print(f"{Fore.RED}[CHAT] AI failed for uid={sender_uid}{Style.RESET_ALL}")

                    except Exception as e:
                        print(f"{Fore.RED}[CHAT HANDLER ERROR] {e}{Style.RESET_ALL}")

            hb_task.cancel()
            try:
                await hb_task
            except asyncio.CancelledError:
                pass

        except Exception as e:
            print(f"{Fore.RED}[CHAT ERROR] {e}{Style.RESET_ALL}")
            chat_writer = None


async def tcp_online(ip, port, auth_packet, key, iv):
    global online_writer
    while True:
        try:
            reader, online_writer = await asyncio.open_connection(ip, int(port))


            online_writer.write(auth_packet)
            await online_writer.drain()
            print(f"{Fore.GREEN}[ONLINE] Connected{Style.RESET_ALL}")

            hb_task = asyncio.create_task(_heartbeat(online_writer, "ONLINE"))

            while True:
                try:
                    header = await reader.readexactly(5)
                    length = int.from_bytes(header[1:5], 'big')
                    body = await reader.readexactly(length) if length else b''
                except asyncio.IncompleteReadError:
                    print(f"{Fore.RED}[ONLINE] Disconnected{Style.RESET_ALL}")
                    break
                data = header + body
                hex_str = data.hex()
                decoded = decode_packet(data)

                # ---------- 0600 friend event handler ----------
                if hex_str.startswith("0600") and decoded:
                    f1 = decoded.get(1)
                    f2 = decoded.get(2)
                    f4 = decoded.get(4)
                    f5 = decoded.get(5) if isinstance(decoded.get(5), dict) else None
                    if f5:
                        target_uid = f5.get(1)

                        if (f1 == account_id and f2 == 6 and f4 == 1
                            and isinstance(target_uid, int) and target_uid > 0 and target_uid != account_id):
                            f7  = f5.get(7)
                            f12 = f5.get(12)
                            if f12 == 8:
                                src = f"{Fore.BLUE}LOBBY{Style.RESET_ALL}" if f7 == 22 else (f"{Fore.MAGENTA}GAME FRIENDS{Style.RESET_ALL}" if f7 == 26 else f"SRC({f7})")
                                print(f"{Fore.CYAN}[ONLINE]{Style.RESET_ALL} {Fore.GREEN}Friend request{Style.RESET_ALL} from {src} → {Fore.YELLOW}uid={target_uid}{Style.RESET_ALL}")
                                if auto_accept_friend:
                                    await accept_friend_request(target_uid, account_id, jwt_token, server_url, release_version)
                                else:
                                    print(f"{Fore.YELLOW}[ONLINE] auto_accept_friend=False — skipped{Style.RESET_ALL}")

                        elif (f1 == account_id and f2 == 6 and f4 == 3
                              and isinstance(target_uid, int) and target_uid > 0):
                            print(f"{Fore.CYAN}[ONLINE]{Style.RESET_ALL} {Fore.RED}Friend REMOVED me{Style.RESET_ALL} → {Fore.YELLOW}uid={target_uid}{Style.RESET_ALL}")

                # ---------- 0500 invite event handler ----------
                if hex_str.startswith("0500") and decoded:
                    try:
                        f2 = decoded.get(2)
                        f4 = decoded.get(4)
                        f5 = decoded.get(5) if isinstance(decoded.get(5), dict) else None

                        if f2 == 5 and f4 == 3 and f5:
                            owner_uid = f5.get(1)
                            group_id  = f5.get(8)

                            print(f"{Fore.CYAN}[ONLINE]{Style.RESET_ALL} {Fore.GREEN}INVITE event{Style.RESET_ALL} "
                                  f"owner_uid={Fore.YELLOW}{owner_uid}{Style.RESET_ALL} "
                                  f"group_id={Fore.YELLOW}{group_id}{Style.RESET_ALL}")

                            if auto_accept_invite and owner_uid and group_id:
                                pkt = accept_group_invite(owner_uid, group_id, key, iv)
                                await send_packet(pkt, 'online')
                                print(f"{Fore.GREEN}[ONLINE] Invite accepted → owner={owner_uid} group={group_id}{Style.RESET_ALL}")
                            elif not auto_accept_invite:
                                print(f"{Fore.YELLOW}[ONLINE] auto_accept_invite=False — skipped{Style.RESET_ALL}")
                            else:
                                print(f"{Fore.RED}[ONLINE] invite missing owner_uid/group_id{Style.RESET_ALL}")

                        elif f2 == 5 and f4 in (6, 58):
                            asyncio.create_task(process_team_response(decoded))

                    except Exception as e:
                        print(f"{Fore.RED}[ONLINE 0500 ERROR] {e}{Style.RESET_ALL}")

            hb_task.cancel()
            try:
                await hb_task
            except asyncio.CancelledError:
                pass

        except Exception as e:
            print(f"{Fore.RED}[ONLINE ERROR] {e}{Style.RESET_ALL}")
            online_writer = None


async def _heartbeat(writer, tag, interval=10):
    try:
        reg = str(region or "BD").upper()
        ka_hex = "0219" if reg in ("BD", "ID") else ("0214" if reg == "IND" else "0215")
        while True:
            await asyncio.sleep(interval)
            if writer is None or writer.is_closing():
                break
            try:
                writer.write(bytes.fromhex(ka_hex))
                await writer.drain()
                print(f"{Fore.BLUE}[{tag}] heartbeat sent: {ka_hex}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}[{tag}] heartbeat error: {e}{Style.RESET_ALL}")
                break
    except asyncio.CancelledError:
        pass


def build_auth_packet(account_id, jwt_token, timestamp, key, iv, typee, region="BD"):
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(jwt_token.encode(), AES.block_size))
    reg = str(region or "BD").upper()
    ts_bytes = int(timestamp).to_bytes(4, 'big')
    if typee == 'online':
        pfx = "7319" if reg in ("BD", "ID") else ("7314" if reg == "IND" else "7315")
        header = bytes.fromhex(pfx) + int(account_id).to_bytes(8, 'big') + ts_bytes + b'\x00\x00\x00\x00' + ts_bytes + len(ct).to_bytes(4, 'big')
    else:
        pfx = "9219" if reg in ("BD", "ID") else ("9214" if reg == "IND" else "9215")
        header = bytes.fromhex(pfx) + int(account_id).to_bytes(8, 'big') + ts_bytes + len(ct).to_bytes(4, 'big')
    return (header + ct).hex()


def fix_num(x):
    s = str(x)
    if len(s) < 4:
        return s
    parts = [s[i:i+3] for i in range(0, len(s), 3)]
    return "🗿".join(parts)


async def change_bio(bio_text, account_id, jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/UpdateSocialBasicInfo"
        fields = {
            5: "",
            6: "",
            8: str(bio_text),
            9: 1,
            11: "",
            12: "",
            16: ""
        }
        proto_bytes = create_proto(fields).hex()
        payload = bytes.fromhex(encrypt_aes(proto_bytes))

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": f"{release_version}",
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[CHANGE BIO] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[CHANGE BIO] Success — bio set to: {Fore.YELLOW}{bio_text}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[CHANGE BIO] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[CHANGE BIO] Exception: {e}{Style.RESET_ALL}")
        return None


async def choose_emote(emote_id, account_id, jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/ChooseEmote"
        fields = {
            "6": {
                "1": 1,
                "2": int(emote_id)
            }
        }
        proto_bytes = create_proto(fields).hex()
        payload = bytes.fromhex(encrypt_aes(proto_bytes))

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": f"{release_version}",
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[CHOOSE EMOTE] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[CHOOSE EMOTE] Success — emote={emote_id}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[CHOOSE EMOTE] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[CHOOSE EMOTE] Exception: {e}{Style.RESET_ALL}")
        return None


async def accept_friend_request(target_uid, account_id, jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/ConfirmFriendRequest"
        fields = {
            "1": int(target_uid),
            "2": int(account_id)
        }
        proto_bytes = create_proto(fields).hex()
        payload = bytes.fromhex(encrypt_aes(proto_bytes))
        headers = {
            "authorization": f"Bearer {jwt_token}",
            "host": server_url.replace("https://", "").replace("http://", "").split("/")[0],
            "x-ga": "v1 1",
            "x-ga-sv": str(int(time.time())),
            "content-type": "application/x-www-form-urlencoded",
            "accept-encoding": "deflate, gzip",
            "releaseversion": f"{release_version}",
            "user-agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "accept": "*/*",
            "x-unity-version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()

        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                if response.status == 200:
                    resp = await response.read()
                    print(f"{Fore.GREEN}[FRIEND ACCEPT] uid={target_uid} OK{Style.RESET_ALL}")
                    return decode_protobuf(resp)
                print(f"{Fore.RED}[FRIEND ACCEPT] HTTP {response.status}{Style.RESET_ALL}")
                return None
    except Exception as e:
        print(f"{Fore.RED}[FRIEND ACCEPT ERROR] {e}{Style.RESET_ALL}")
        return None


async def get_login_data(payload, jwt_token, server_url, release_version):
    try:
        url = f"{server_url.rstrip('/')}/GetLoginData"
        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": f"{release_version}",
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()

        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[LOGIN DATA] Status: {response.status}{Style.RESET_ALL}")
                    return None

                print(f"{Fore.CYAN}[LOGIN DATA]{Style.RESET_ALL} length: {Fore.YELLOW}{len(content)}{Style.RESET_ALL}")

                decoded = decode_protobuf(content, raw_fields={44})
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[LOGIN DATA] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[LOGIN DATA] Exception: {e}{Style.RESET_ALL}")
        return None


async def major_login(payload, login_url, release_version):
    try:
        url = f"{login_url.rstrip('/')}/MajorLogin"
        headers = {
            "Accept": "*/*",
            "Authorization": "Bearer ",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": f"{release_version}",
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()

        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[MAJOR LOGIN] Status: {response.status}{Style.RESET_ALL}")
                    return None

                for off in (64, 0):
                    if off >= len(content):
                        continue
                    decoded = decode_protobuf(content[off:], raw_fields={22, 23})
                    if 1 in decoded and 8 in decoded:
                        return decoded

                return None

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[MAJOR LOGIN] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[MAJOR LOGIN] Exception: {e}{Style.RESET_ALL}")
        return None


async def get_payload(access_token, open_id, platform, version, field_106, vercfg_sign):
    device_id = f"Google|{uuid.uuid5(uuid.NAMESPACE_DNS, f'musicff_{open_id}')}"

    # common base matching DOCK_GLORY_V5 OB56 mobile login profile
    base = {
        "3":   str(datetime.now())[:-7],
        "4":   "free fire",
        "5":   1,
        "7":   CLIENT_VERSION,
        "8":   "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)",
        "9":   "Handheld",
        "10":  "airtel",
        "11":  "CarrierDataNetwork",
        "12":  1672,
        "13":  750,
        "14":  "338",
        "15":  "ARMv7 VFPv3 NEON | 2002 | 8",
        "16":  3702,
        "17":  "Mali-G52",
        "18":  "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8",
        "19":  device_id,
        "20":  "103.145.210.141",
        "21":  "en",
        "22":  f"{open_id}",
        "23":  f"{platform}",
        "24":  "Handheld",
        "25":  "samsung SM-E135F",
        "26":  "BD",
        "29":  f"{access_token}",
        "30":  1,
        "41":  "airtel",
        "42":  "Cellular",
        "57":  "7428b253defc164018c604a1ebbfebdf",
        "60":  52037,
        "61":  5355,
        "62":  3723,
        "63":  3,
        "64":  5483,
        "65":  52037,
        "66":  5483,
        "67":  52037,
        "73":  1,
        "74":  "/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/lib/arm64",
        "76":  1,
        "77":  "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/base.apk",
        "78":  3,
        "79":  2,
        "81":  "64",
        "83":  CLIENT_VERSION_CODE,
        "85":  3,
        "86":  "OpenGLES2",
        "87":  8191,
        "88":  int(platform),
        "90":  "Dhaka",
        "91":  "A",
        "92":  9622,
        "93":  "android",
        "94":  "KqsHT3Yeqo3RLRl8efNiL3aL/1SHwlSrtK0DwNAqdkNBQz70TeVy+icaIwuR3UK4b65Uf3IG5xBFEv0uu+jQZI+rOYCmNCsXjJT4QcZaYgoaaUGG",
        "95":  111107,
        "96":  '{"cur_rate":null,"support_etc2":false}',
        "97":  1,
        "98":  1,
        "100": f"{platform}",
        "102": _OB56_102,
        "104": 53792,
        "105": 1,
        "106": field_106,
        "107": DEFAULT_VERCFG_SIGN,
        "108": _OB56_108,
    }

    major = dict(base)
    major["99"] = str(platform)

    login_data = dict(base)
    login_data["99"]  = "0"
    login_data["103"] = 1

    proto1 = create_proto(major).hex()
    proto2 = create_proto(login_data).hex()

    return bytes.fromhex(encrypt_aes(proto1)), bytes.fromhex(encrypt_aes(proto2))


async def get_pc_payload(access_token, open_id, platform, version, field_106, vercfg_sign):
    return await get_payload(access_token, open_id, platform, version, field_106, vercfg_sign)


def encrypt_aes(hex_data):
    cipher = AES.new(aes_key, AES.MODE_CBC, aes_iv)
    return cipher.encrypt(pad(bytes.fromhex(hex_data), AES.block_size)).hex()


def create_vr(n):
    if n < 0:
        return b''
    out = []
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def create_variant(field, value):
    return create_vr((field << 3) | 0) + create_vr(value)


def create_length(field, value):
    header = (field << 3) | 2
    encoded = value.encode() if isinstance(value, str) else value
    return create_vr(header) + create_vr(len(encoded)) + encoded


def create_proto(fields):
    out = bytearray()
    for field in sorted(fields.keys(), key=lambda k: int(k)):
        value = fields[field]
        if isinstance(field, str):
            field = int(field)
        if value is None:
            continue
        if isinstance(value, dict):
            out.extend(create_length(field, create_proto(value)))
        elif isinstance(value, int):
            out.extend(create_variant(field, value))
        elif isinstance(value, (str, bytes)):
            out.extend(create_length(field, value))
    return bytes(out)


def decode_protobuf(data, depth=8, strict=False, raw_fields=None):
    raw_fields = raw_fields or set()

    def _rv(buf, off):
        res = 0; shift = 0; n = len(buf)
        while off < n:
            b = buf[off]; res |= (b & 0x7F) << shift; off += 1
            if not (b & 0x80):
                return res, off
            shift += 7
            if shift > 70:
                return None, off
        return None, off

    _PRINT = set(range(0x20, 0x7F)) | {0x09, 0x0A, 0x0D}

    def _decode(buf, d):
        out = {}; off = 0; n = len(buf)

        def _add(k, v):
            if k in out:
                if isinstance(out[k], list): out[k].append(v)
                else: out[k] = [out[k], v]
            else: out[k] = v

        while off < n:
            hdr, off = _rv(buf, off)
            if hdr is None: break
            f = hdr >> 3; w = hdr & 7
            if f == 0: break

            if w == 0:
                v, off = _rv(buf, off)
                if v is None: break
                _add(f, v)

            elif w == 1:
                if off + 8 > n: break
                raw = buf[off:off+8]; off += 8
                fv = struct.unpack("<d", raw)[0]
                _add(f, fv if fv == fv and abs(fv) != float("inf")
                       else int.from_bytes(raw, "little"))

            elif w == 2:
                ln, off = _rv(buf, off)
                if ln is None or off + ln > n: break
                raw = buf[off:off+ln]; off += ln

                if f in raw_fields:
                    _add(f, raw); continue

                nested = None
                if d > 0 and len(raw) >= 2:
                    sub, consumed = _decode(raw, d - 1)
                    if sub and consumed == len(raw):
                        nested = sub
                if nested is not None:
                    _add(f, nested); continue

                try:
                    txt = raw.decode("utf-8")
                    ok = bool(txt) and all(
                        ord(c) >= 0x80 or ord(c) in _PRINT for c in txt
                    )
                    _add(f, txt if ok else raw)
                except UnicodeDecodeError:
                    _add(f, raw)

            elif w == 5:
                if off + 4 > n: break
                raw = buf[off:off+4]; off += 4
                fv = struct.unpack("<f", raw)[0]
                _add(f, fv if fv == fv and abs(fv) != float("inf")
                       else int.from_bytes(raw, "little"))
            else:
                break

        return out, off

    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes")
    try:
        result, consumed = _decode(bytes(data), depth)
        if strict and consumed != len(data):
            raise ValueError(f"truncated {consumed}/{len(data)}")
        return result
    except Exception:
        if strict: raise
        return {}


def decode_packet(data):
    def _varint(data, offset):
        result, shift = 0, 0
        while offset < len(data):
            b = data[offset]; offset += 1
            result |= (b & 0x7F) << shift
            if not (b & 0x80):
                return result, offset
            shift += 7
            if shift > 70:
                return None, offset
        return None, offset

    def _printable(raw):
        try:
            s = raw.decode('utf-8')
        except:
            return False
        if not s:
            return False
        return sum(1 for c in s if c.isprintable() or c in '\n\r\t') / len(s) >= 0.9

    def _parse(data, depth=0):
        if not data or depth > 20:
            return None, 0
        result = {}
        offset = 0
        n = len(data)
        while offset < n:
            try:
                key, offset = _varint(data, offset)
                if key is None or key == 0:
                    return None, 0
                field, wire = key >> 3, key & 7
                if field == 0:
                    return None, 0
                if wire == 0:
                    val, offset = _varint(data, offset)
                    if val is None:
                        return None, 0
                elif wire == 1:
                    if offset + 8 > n:
                        return None, 0
                    val = struct.unpack('<Q', data[offset:offset+8])[0]
                    offset += 8
                elif wire == 2:
                    length, offset = _varint(data, offset)
                    if length is None or offset + length > n:
                        return None, 0
                    raw = data[offset:offset+length]
                    offset += length
                    if not raw:
                        val = ""
                    elif _printable(raw):
                        val = raw.decode('utf-8', errors='replace')
                    else:
                        nested, consumed = _parse(raw, depth+1)
                        val = nested if nested and consumed == len(raw) else raw.hex()
                elif wire == 5:
                    if offset + 4 > n:
                        return None, 0
                    val = struct.unpack('<I', data[offset:offset+4])[0]
                    offset += 4
                else:
                    return None, 0
                if field in result:
                    if not isinstance(result[field], list):
                        result[field] = [result[field]]
                    result[field].append(val)
                else:
                    result[field] = val
            except:
                return None, 0
        return (result, offset) if offset == n else (None, 0)

    try:
        data = bytes.fromhex(data.replace(" ", "")) if isinstance(data, str) else data
        if not data:
            return None
        if len(data) > 5:
            declared = int.from_bytes(data[2:5], 'big')
            if declared == len(data) - 5:
                data = data[5:]
        result, _ = _parse(data)
        return result
    except:
        return None


def create_packet(Pk, N, K, V):
    Pk = bytes.fromhex(Pk) if isinstance(Pk, str) else bytes(Pk)
    N  = bytes.fromhex(N)  if isinstance(N, str)  else bytes(N)
    K  = bytes.fromhex(K)  if isinstance(K, str) else K
    V  = bytes.fromhex(V)  if isinstance(V, str) else V
    ct = AES.new(K, AES.MODE_CBC, V).encrypt(pad(Pk, 16))
    return N + len(ct).to_bytes(4, 'big') + ct


def encrypt_chat_packet(H, Tp):
    e, H = [], int(H)
    while H:
        e.append((H & 0x7F) | (0x80 if H > 0x7F else 0))
        H >>= 7
    return bytes(e).hex() if Tp == 'msg' else None


def load_account(path=None):
    try:
        if path is None:
            path = ROOT / "account.json"
            if not path.exists():
                accounts = read_accounts()
                if accounts:
                    uid, password = accounts[0]
                    return int(uid), password
                return None, None
        if not os.path.exists(path):
            print(f"{Fore.RED}[LOAD] File not found: {path}{Style.RESET_ALL}")
            return None, None

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, list):
            data = data[0] if data else {}

        uid      = data.get("uid")
        password = data.get("password")

        if not uid or not password:
            print(f"{Fore.RED}[LOAD] uid/password missing in {path}{Style.RESET_ALL}")
            return None, None

        return int(uid), str(password)

    except Exception as e:
        print(f"{Fore.RED}[LOAD] Error: {e}{Style.RESET_ALL}")
        return None, None


async def update():
    try:
        try:
            game_version = play_scraper("com.dts.freefireth").get("version") or CLIENT_VERSION
        except Exception:
            game_version = CLIENT_VERSION
        print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} play_version: {Fore.YELLOW}{game_version}{Style.RESET_ALL}")

        ssl_context = ssl.create_default_context()

        url = f'{version_url}/live/ver.php?version={game_version}&lang=en&device=android&channel=android&appsttore=googleplay&region=BD&whitelist_version=1.3.0&whitelist_sp_version=1.0.0&device_name=google%20G011A&device_CPU=ARMv7%20VFPv3%20NEON%20VMH&device_GPU=Adreno%20(TM)%20640&device_mem=1993'

        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, ssl=ssl_context) as response:
                text_data = await response.text()
                json_data = json.loads(text_data)

                release_version = json_data.get('latest_release_version', None)
                login_url = json_data.get('server_url', None)
                game_version = json_data.get('remote_version', game_version)

                gop_url_raw = json_data.get('gop_url', '')
                gop_urls = [u.strip() for u in gop_url_raw.split(';') if u.strip()]
                gop_url_1 = gop_urls[0] if len(gop_urls) > 0 else "https://ffmconnect.ppmainecoonghj.com"
                gop_url_2 = gop_urls[1] if len(gop_urls) > 1 else "https://ffmmsdk.ppmainecoonghj.com"

                vercfg_sign = json_data.get('vercfg_sign', None)

                cdn_url = json_data.get('cdn_url', '')
                abhotupdate_cdn_url = json_data.get('abhotupdate_cdn_url', '')
                field_106 = f'{cdn_url}|{abhotupdate_cdn_url}|6a424c8e961f5b2ca2bb70259b5a2685'

                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} game_version: {Fore.GREEN}{game_version}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} release_version: {Fore.GREEN}{release_version}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} login_url: {Fore.MAGENTA}{login_url}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} gop_url_1: {Fore.MAGENTA}{gop_url_1}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} gop_url_2: {Fore.MAGENTA}{gop_url_2}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} vercfg_sign: {Fore.YELLOW}{vercfg_sign}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} field_106: {Fore.BLUE}{field_106}{Style.RESET_ALL}")

                return game_version, release_version, login_url, gop_url_1, gop_url_2, vercfg_sign, field_106

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[UPDATE] TimeoutError: Request timed out{Style.RESET_ALL}")
        return (None,) * 8
    except Exception as e:
        print(f"{Fore.RED}[UPDATE] Exception: {e}{Style.RESET_ALL}")
        return (None,) * 8


async def token_grant(uid, password, gop_url, game_version):
    try:
        gop_url = gop_url.rstrip("/")
        url  = f"{gop_url}/api/v2/oauth/guest/token:grant"
        host = gop_url.replace("https://", "").replace("http://", "").split("/")[0]
        ua_ver = game_version

        data = {
            "uid": int(uid),
            "password": str(password),
            "client_id": 100067,
            "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
            "client_type": 2,
            "response_type": "token"
        }

        headers = {
            "Host": host,
            "User-Agent": f"GarenaMSDK/4.0.42(SM-E135F ;Android 14;en;GB;app {ua_ver} 2019118332;)",
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }

        ssl_context = ssl.create_default_context()

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, json=data, ssl=ssl_context) as response:
                text = await response.text()

                if response.status != 200:
                    return None, None, None

                json_data = json.loads(text)
                if json_data.get("code") != 0:
                    print(f"{Fore.RED}[TOKEN GRANT] Error: {json_data.get('error')}{Style.RESET_ALL}")
                    return None, None, None

                d = json_data.get("data", {})
                access_token = d.get("access_token")
                open_id      = d.get("open_id")
                platform     = d.get("platform")

                print(f"{Fore.CYAN}[TOKEN GRANT]{Style.RESET_ALL} platform: {Fore.GREEN}{platform}{Style.RESET_ALL}")

                return access_token, open_id, platform

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[TOKEN GRANT] TimeoutError{Style.RESET_ALL}")
        return None, None, None
    except Exception as e:
        print(f"{Fore.RED}[TOKEN GRANT] Exception: {e}{Style.RESET_ALL}")
        return None, None, None


async def main():
    global game_version, release_version, login_url, gop_url_1, gop_url_2, vercfg_sign, field_106, access_token, open_id, platform, account_id, region, jwt_token, server_url, timestamp, key, iv, nickname, chat_server, online_server, clan_id, clan_key, level, exp, bio_text

    # Load account
    guest_uid, guest_password = load_account()
    if not guest_uid or not guest_password:
        raise SystemExit("Configure accounts.txt (UID:password) or account.json beside JXE_XT.py")

    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} uid: {Fore.YELLOW}{guest_uid}{Style.RESET_ALL}")

    # Update
    game_version, release_version, login_url, gop_url_1, gop_url_2, vercfg_sign, field_106 = await update()

    if not gop_url_1 or not login_url or not game_version:
        print(f"{Fore.RED}[MAIN] update() failed — network/DNS issue{Style.RESET_ALL}")
        return

    # Token Grant
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} requesting token grant...")
    access_token, open_id, platform = await token_grant(guest_uid, guest_password, gop_url_1, game_version)

    if not access_token:
        print(f"{Fore.RED}[MAIN] Token grant failed!{Style.RESET_ALL}")
        return

    # Payload
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} building payload...")
    major_login_payload, login_data_payload = await get_pc_payload(access_token, open_id, platform, game_version, field_106, vercfg_sign)

    # MajorLogin
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} requesting MajorLogin...")
    major_login_response = await major_login(major_login_payload, login_url, release_version)

    if not major_login_response:
        print(f"{Fore.RED}[MAIN] MajorLogin failed!{Style.RESET_ALL}")
        return

    # Extract MajorLogin fields
    account_id = major_login_response.get(1)
    region     = major_login_response.get(2)
    jwt_token  = major_login_response.get(8)
    server_url = major_login_response.get(10)
    if server_url and not str(server_url).startswith(("http://", "https://")):
        server_url = "https://" + str(server_url)
    timestamp  = major_login_response.get(21)

    key = major_login_response.get(22)
    iv  = major_login_response.get(23)


    stronghold_raw = major_login_response.get(16, "")
    stronghold = stronghold_raw.split(";")[0] if stronghold_raw else None

    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} account_id: {Fore.GREEN}{account_id}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} region: {Fore.GREEN}{region}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} server_url: {Fore.MAGENTA}{server_url}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} timestamp: {Fore.YELLOW}{timestamp}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} stronghold: {Fore.BLUE}{stronghold}{Style.RESET_ALL}")

    # GetLoginData first (before post-login social/emote calls)
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} requesting GetLoginData...")
    login_data_response = await get_login_data(login_data_payload, jwt_token, server_url, release_version)

    if not login_data_response:
        print(f"{Fore.RED}[MAIN] GetLoginData failed!{Style.RESET_ALL}")
        return

    # Extract login data fields
    nickname      = login_data_response.get(4)
    chat_server   = login_data_response.get(32)
    online_server = login_data_response.get(14)
    clan_id       = login_data_response.get(20)
    clan_key      = login_data_response.get(55)
    level         = login_data_response.get(6)
    exp           = login_data_response.get(7)

    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} nickname: {Fore.GREEN}{nickname}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} chat_server: {Fore.MAGENTA}{chat_server}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} online_server: {Fore.MAGENTA}{online_server}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} clan_id: {Fore.YELLOW}{clan_id}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} level: {Fore.YELLOW}{level}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} exp: {Fore.YELLOW}{exp}{Style.RESET_ALL}")

    # Extract voice server (field 44 = raw bytes)
    raw_voice = login_data_response.get(44)
    if raw_voice:
        raw_list = raw_voice if isinstance(raw_voice, list) else [raw_voice]
        print(f"{Fore.CYAN}[IDC SERVER]{Style.RESET_ALL} {len(raw_list)} IDC servers:")
        for raw_item in raw_list:
            srv = decode_protobuf(raw_item, raw_fields={3}) if isinstance(raw_item, bytes) else raw_item

            region  = srv.get(1, "?")
            idc     = srv.get(2, "?")
            ip_port = srv.get(3, "?")

            if isinstance(ip_port, bytes):
                ip_port = ip_port.decode("utf-8", errors="ignore")
            elif isinstance(ip_port, dict):
                ip_port = ip_port.get(1) or str(ip_port)

            print(f"{Fore.MAGENTA}region={region}{Style.RESET_ALL} idc={idc} ip_port={Fore.YELLOW}{ip_port}{Style.RESET_ALL}")
    else:
        print(f"{Fore.YELLOW}[VOICE]{Style.RESET_ALL} no IDC servers in field 44")

    # parse servers
    chat_ip,   chat_port   = chat_server.split(":")
    online_ip, online_port = online_server.split(":")

    # build auth packets
    auth_chat   = bytes.fromhex(build_auth_packet(account_id, jwt_token, timestamp, key, iv, 'chat'))
    auth_online = bytes.fromhex(build_auth_packet(account_id, jwt_token, timestamp, key, iv, 'online'))

    print(f"{Fore.CYAN}[MAIN]{Style.RESET_ALL} connecting TCP...")

    ready_event = asyncio.Event()

    chat_task   = asyncio.create_task(tcp_chat(chat_ip, chat_port, auth_chat, key, iv, ready_event))
    await ready_event.wait()
    online_task = asyncio.create_task(tcp_online(online_ip, online_port, auth_online, key, iv))

    print(f"{Fore.GREEN}[MAIN] Bot LIVE!{Style.RESET_ALL}")
    await asyncio.gather(chat_task, online_task)


async def run():
    try:
        print(f"{Fore.CYAN}[RUNNER] Starting bot...{Style.RESET_ALL}")
        await asyncio.wait_for(main(), timeout=6 * 60 * 60)   # 6 hours
    except asyncio.TimeoutError:
        print(f"{Fore.YELLOW}[RUNNER] 6h reached — restarting process...{Style.RESET_ALL}")
    except asyncio.CancelledError:
        raise
    except Exception as e:
        print(f"{Fore.RED}[RUNNER] Error: {e}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[RUNNER] Restarting in 3s...{Style.RESET_ALL}")
        await asyncio.sleep(3)


if __name__ == '__main__':
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print(f"\n{Fore.RED}[RUNNER] Shutting down...{Style.RESET_ALL}")
        for i in range(3, 0, -1):
            print(f"{Fore.CYAN}[RUNNER] Closing in {i}...{Style.RESET_ALL}")
            time.sleep(0.5)
        print(f"{Fore.GREEN}[RUNNER] Goodbye! Bot stopped cleanly.{Style.RESET_ALL}")
        sys.exit(0)

    # 6h elapsed or exception → full process restart
    print(f"{Fore.YELLOW}[RUNNER] Restarting Python process...{Style.RESET_ALL}")
    time.sleep(1)
    os.execv(sys.executable, [sys.executable] + sys.argv)
